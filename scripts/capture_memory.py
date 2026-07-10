from __future__ import annotations

import argparse
import json
import sys
from typing import Any

try:
    from .duplicate_detection import compute_content_hash, compute_duplicate_key
    from .git_context import collect_git_context
    from .memory_schema import normalize_record, validate_record
    from .render_notion_page import notion_properties, render_body
except ImportError:  # pragma: no cover - direct script execution
    from duplicate_detection import compute_content_hash, compute_duplicate_key
    from git_context import collect_git_context
    from memory_schema import normalize_record, validate_record
    from render_notion_page import notion_properties, render_body


def _load_json(path: str | None) -> dict[str, Any]:
    if path and path != "-":
        with open(path, "r", encoding="utf-8") as handle:
            return json.load(handle)
    return json.load(sys.stdin)


def prepare_record(candidate: dict[str, Any], *, cwd: str | None = None) -> dict[str, Any]:
    git_context = collect_git_context(cwd)
    record = normalize_record(candidate)
    record.setdefault("repo", git_context.get("repo"))
    record.setdefault("repo_url", git_context.get("repo_url"))
    record.setdefault("branch", git_context.get("branch"))
    record.setdefault("cwd", git_context.get("cwd"))
    if not record.get("related_files"):
        record["related_files"] = git_context.get("changed_files", [])

    if not record.get("body_markdown"):
        record["body_markdown"] = render_body(record)
    else:
        record["body_markdown"] = str(record["body_markdown"])

    record["duplicate_key"] = record.get("duplicate_key") or compute_duplicate_key(record)
    record["content_hash"] = compute_content_hash(record["body_markdown"])
    validation = validate_record(record, mvp_write=True)

    return {
        "status": "prepared" if validation.ok else "blocked",
        "record": record,
        "errors": validation.errors,
        "storage_mode": record.get("storage_mode"),
        "notion": {
            "properties": notion_properties(record) if validation.ok else {},
            "content": record["body_markdown"] if validation.ok else "",
        },
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Prepare second-brain memory records for Notion MCP writes.")
    subparsers = parser.add_subparsers(dest="command", required=True)

    prepare = subparsers.add_parser("prepare")
    prepare.add_argument("--record-json", default="-")
    prepare.add_argument("--cwd", default=None)

    args = parser.parse_args()

    if args.command == "prepare":
        result = prepare_record(_load_json(args.record_json), cwd=args.cwd)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0 if result["status"] == "prepared" else 1

    return 2


if __name__ == "__main__":
    raise SystemExit(main())
