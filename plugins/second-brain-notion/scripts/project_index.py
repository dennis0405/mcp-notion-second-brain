from __future__ import annotations

import argparse
import json
import sys
from typing import Any

try:
    from .git_context import collect_git_context
    from .memory_schema import ensure_list, now_iso
except ImportError:  # pragma: no cover - direct script execution
    from git_context import collect_git_context
    from memory_schema import ensure_list, now_iso


PROJECT_STATUSES = {"active", "stale", "archived"}
LANGUAGES = {"TypeScript", "Python", "Go", "Kotlin", "Java", "Other"}


def _load_json(path: str | None) -> dict[str, Any]:
    if path and path != "-":
        with open(path, "r", encoding="utf-8") as handle:
            return json.load(handle)
    return json.load(sys.stdin)


def normalize_project(candidate: dict[str, Any], *, cwd: str | None = None) -> dict[str, Any]:
    git_context = collect_git_context(cwd)
    project = dict(candidate)
    project.setdefault("repo", git_context.get("repo"))
    project.setdefault("repo_url", git_context.get("repo_url"))
    project.setdefault("local_cwd_pattern", git_context.get("cwd"))
    project.setdefault("primary_language", "Other")
    project.setdefault("frameworks", [])
    project.setdefault("important_commands", [])
    project.setdefault("default_tags", [])
    project.setdefault("status", "active")
    project.setdefault("last_updated_at", now_iso())
    project["frameworks"] = ensure_list(project.get("frameworks"))
    project["important_commands"] = ensure_list(project.get("important_commands"))
    project["default_tags"] = ensure_list(project.get("default_tags"))
    return project


def validate_project(project: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    if not str(project.get("project_name", "")).strip():
        errors.append("missing required field: project_name")
    status = project.get("status")
    if status and status not in PROJECT_STATUSES:
        errors.append(f"invalid status: {status}")
    primary_language = project.get("primary_language")
    if primary_language and primary_language not in LANGUAGES:
        errors.append(f"invalid primary_language: {primary_language}")
    return errors


def notion_project_properties(project: dict[str, Any]) -> dict[str, str | int | None]:
    properties: dict[str, str | int | None] = {
        "Project Name": str(project["project_name"]),
        "Repo": str(project.get("repo") or ""),
        "Repo URL": project.get("repo_url") or None,
        "Local CWD Pattern": str(project.get("local_cwd_pattern") or ""),
        "Primary Language": str(project.get("primary_language") or "Other"),
        "Important Commands": "\n".join(project.get("important_commands", [])),
        "Default Tags": "\n".join(project.get("default_tags", [])),
        "Status": str(project.get("status") or "active"),
        "date:Last Updated At:start": str(project.get("last_updated_at") or now_iso()),
        "date:Last Updated At:is_datetime": 1,
    }
    if project.get("frameworks"):
        properties["Frameworks"] = "\n".join(project["frameworks"])
    return properties


def prepare_project(candidate: dict[str, Any], *, cwd: str | None = None) -> dict[str, Any]:
    project = normalize_project(candidate, cwd=cwd)
    errors = validate_project(project)
    return {
        "status": "prepared" if not errors else "blocked",
        "project": project,
        "errors": errors,
        "notion": {
            "properties": notion_project_properties(project) if not errors else {},
        },
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Prepare Project Index records for Notion MCP writes.")
    subparsers = parser.add_subparsers(dest="command", required=True)

    prepare = subparsers.add_parser("prepare")
    prepare.add_argument("--project-json", default="-")
    prepare.add_argument("--cwd", default=None)

    args = parser.parse_args()
    if args.command == "prepare":
        result = prepare_project(_load_json(args.project_json), cwd=args.cwd)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0 if result["status"] == "prepared" else 1

    return 2


if __name__ == "__main__":
    raise SystemExit(main())
