from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path
from typing import Any

try:
    from .config_paths import default_config_path, write_config
except ImportError:  # pragma: no cover - direct script execution
    from config_paths import default_config_path, write_config


PLUGIN_ROOT = Path(__file__).resolve().parents[1]
SCHEMA_PATH = PLUGIN_ROOT / "config" / "notion-database-schemas.sql"
HEX_32_RE = re.compile(r"([0-9a-fA-F]{32})")
HEX_UUID_RE = re.compile(
    r"([0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12})"
)


def extract_notion_page_id(url_or_id: str) -> str:
    value = url_or_id.strip()
    if not value:
        raise ValueError("empty Notion page URL or ID")
    uuid_match = HEX_UUID_RE.search(value)
    if uuid_match:
        return uuid_match.group(1).replace("-", "").lower()
    compact_matches = HEX_32_RE.findall(value.replace("-", ""))
    if compact_matches:
        return compact_matches[-1].lower()
    raise ValueError(f"could not extract a Notion page ID from: {url_or_id}")


def load_schema_statements(path: Path = SCHEMA_PATH) -> dict[str, str]:
    sql = path.read_text(encoding="utf-8")
    statements = [statement.strip() for statement in sql.split(";") if statement.strip()]
    create_statements: dict[str, str] = {}
    for statement in statements:
        if statement.startswith("--"):
            statement = "\n".join(
                line for line in statement.splitlines() if not line.strip().startswith("--")
            ).strip()
        match = re.match(r'CREATE\s+TABLE\s+"([^"]+)"\s*\(', statement, re.IGNORECASE)
        if match:
            create_statements[match.group(1)] = statement
    required = {"Codex Project Index", "Codex Memory"}
    missing = sorted(required.difference(create_statements))
    if missing:
        raise ValueError(f"missing schema statements: {', '.join(missing)}")
    return create_statements


def build_config(
    *,
    root_page_url: str,
    memory_database_id: str,
    memory_data_source_url: str,
    project_database_id: str,
    project_data_source_url: str,
    root_page_id: str | None = None,
    max_manual_retrieval_results: int = 5,
) -> dict[str, Any]:
    return {
        "notion_root_page_url": root_page_url,
        "root_page_id": root_page_id or extract_notion_page_id(root_page_url),
        "memory_database_id": memory_database_id,
        "memory_data_source_url": memory_data_source_url,
        "project_database_id": project_database_id,
        "project_data_source_url": project_data_source_url,
        "max_manual_retrieval_results": max_manual_retrieval_results,
    }


def prepare_setup(root_page_url: str, *, config_path: str | None = None) -> dict[str, Any]:
    schemas = load_schema_statements()
    memory_schema = schemas["Codex Memory"]
    project_schema = schemas["Codex Project Index"]
    root_page_id = extract_notion_page_id(root_page_url)
    target_config_path = str(Path(config_path).expanduser() if config_path else default_config_path())
    return {
        "status": "prepared",
        "root_page_url": root_page_url,
        "root_page_id": root_page_id,
        "config_path": target_config_path,
        "notion_mcp_steps": [
            "fetch self to verify Notion MCP auth",
            "fetch root_page_id to verify page access",
            "create Codex Project Index database under root_page_id",
            "create Codex Memory database under root_page_id",
            "fetch both databases or data sources to collect IDs",
            "add Codex Project Index.Memories relation to Codex Memory",
            "write local user config after permission",
        ],
        "schemas": {
            "project_index": project_schema,
            "memory": memory_schema,
        },
        "relation_statement_template": (
            'ADD COLUMN "Memories" RELATION(\'<MEMORY_DATA_SOURCE_ID>\', DUAL \'Project\')'
        ),
    }


def doctor() -> dict[str, Any]:
    result: dict[str, Any] = {
        "status": "ok",
        "checks": [],
    }
    try:
        completed = subprocess.run(
            ["codex", "mcp", "get", "notion"],
            check=False,
            text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
    except FileNotFoundError:
        return {
            "status": "blocked",
            "checks": [
                {
                    "name": "codex-cli",
                    "ok": False,
                    "message": "codex command was not found on PATH",
                }
            ],
        }

    output = "\n".join(part for part in [completed.stdout, completed.stderr] if part).strip()
    notion_ok = completed.returncode == 0 and "https://mcp.notion.com/mcp" in output
    result["checks"].append(
        {
            "name": "notion-mcp-registration",
            "ok": notion_ok,
            "message": output,
        }
    )
    if not notion_ok:
        result["status"] = "blocked"
        result["next_step"] = (
            "Run: codex mcp add notion --url https://mcp.notion.com/mcp "
            "--oauth-resource https://mcp.notion.com"
        )
    else:
        result["next_step"] = "Use Notion MCP fetch self/root page to verify OAuth and page access."
    return result


def _print_json(data: dict[str, Any]) -> None:
    print(json.dumps(data, ensure_ascii=False, indent=2))


def _confirm_write(path: Path) -> bool:
    if not sys.stdin.isatty():
        return False
    answer = input(f"Write second-brain config to {path}? [y/N] ").strip().lower()
    return answer in {"y", "yes"}


def main() -> int:
    parser = argparse.ArgumentParser(description="Prepare and write Second Brain Notion setup config.")
    subparsers = parser.add_subparsers(dest="command", required=True)

    subparsers.add_parser("doctor", help="Check local Codex MCP registration for Notion.")
    subparsers.add_parser("config-path", help="Print the active config path.")

    prepare = subparsers.add_parser("prepare", help="Prepare Notion MCP setup steps for a root page.")
    prepare.add_argument("--root-page-url", required=True)
    prepare.add_argument("--config-path", default=None)

    write = subparsers.add_parser("write-config", help="Write user-specific Notion setup config.")
    write.add_argument("--root-page-url", required=True)
    write.add_argument("--root-page-id", default=None)
    write.add_argument("--memory-database-id", required=True)
    write.add_argument("--memory-data-source-url", required=True)
    write.add_argument("--project-database-id", required=True)
    write.add_argument("--project-data-source-url", required=True)
    write.add_argument("--max-manual-retrieval-results", type=int, default=5)
    write.add_argument("--config-path", default=None)
    write.add_argument("--force", action="store_true")
    write.add_argument("--yes", action="store_true", help="Confirm writing without an interactive prompt.")

    args = parser.parse_args()

    if args.command == "doctor":
        result = doctor()
        _print_json(result)
        return 0 if result["status"] == "ok" else 1

    if args.command == "config-path":
        print(default_config_path())
        return 0

    if args.command == "prepare":
        _print_json(prepare_setup(args.root_page_url, config_path=args.config_path))
        return 0

    if args.command == "write-config":
        config_path = Path(args.config_path).expanduser() if args.config_path else default_config_path()
        if not args.yes and not _confirm_write(config_path):
            _print_json(
                {
                    "status": "blocked",
                    "errors": [f"write not confirmed for {config_path}"],
                    "config_path": str(config_path),
                }
            )
            return 1
        config = build_config(
            root_page_url=args.root_page_url,
            root_page_id=args.root_page_id,
            memory_database_id=args.memory_database_id,
            memory_data_source_url=args.memory_data_source_url,
            project_database_id=args.project_database_id,
            project_data_source_url=args.project_data_source_url,
            max_manual_retrieval_results=args.max_manual_retrieval_results,
        )
        try:
            written = write_config(config, path=config_path, overwrite=args.force)
        except FileExistsError as exc:
            _print_json(
                {
                    "status": "blocked",
                    "errors": [str(exc)],
                    "config_path": str(config_path),
                }
            )
            return 1
        _print_json({"status": "written", "config_path": str(written), "config": config})
        return 0

    return 2


if __name__ == "__main__":
    raise SystemExit(main())
