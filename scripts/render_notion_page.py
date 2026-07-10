from __future__ import annotations

import json
from typing import Any


SECTION_KEYS = [
    ("TL;DR", "summary"),
    ("Context", "context"),
    ("What Was Learned", "what_was_learned"),
    ("Decisions", "decisions"),
    ("Commands and Results", "commands_and_results"),
    ("Gotchas", "gotchas"),
    ("Follow-ups", "followups"),
    ("Retrieval Hints", "retrieval_hints"),
]

METADATA_KEYS = {
    "title",
    "memory_type",
    "repo",
    "repo_url",
    "branch",
    "cwd",
    "session_id",
    "source_kind",
    "source_date",
    "status",
    "confidence",
    "storage_mode",
    "project_name",
    "project_page_url",
    "pinned",
    "duplicate_key",
    "content_hash",
    "body_markdown",
    "tags",
    "related_files",
    "related_refs",
}
SECTION_FIELD_KEYS = {key for _, key in SECTION_KEYS}


def _as_lines(value: Any) -> list[str]:
    if value is None:
        return []
    if isinstance(value, list):
        return [str(item).strip() for item in value if str(item).strip()]
    text = str(value).strip()
    if not text:
        return []
    return [line.strip() for line in text.splitlines() if line.strip()]


def _render_value(value: Any) -> str:
    lines = _as_lines(value)
    if not lines:
        return "_None._"
    if len(lines) == 1:
        return lines[0]
    return "\n".join(f"- {line}" for line in lines)


def render_body(record: dict[str, Any]) -> str:
    parts: list[str] = []
    for heading, key in SECTION_KEYS:
        value = record.get(key)
        if key == "retrieval_hints" and not value:
            value = record.get("retrieval_hints", [])
        parts.append(f"## {heading}\n\n{_render_value(value)}")
    additional = {
        key: value
        for key, value in record.items()
        if key not in METADATA_KEYS and key not in SECTION_FIELD_KEYS
    }
    if additional:
        serialized = json.dumps(additional, ensure_ascii=False, indent=2, sort_keys=True)
        parts.append(f"## Additional Data\n\n```json\n{serialized}\n```")
    return "\n\n".join(parts).strip() + "\n"


def notion_properties(record: dict[str, Any]) -> dict[str, str | int | None]:
    tags = "\n".join(record.get("tags", []))
    files = "\n".join(record.get("related_files", []))
    refs = "\n".join(record.get("related_refs", []))
    hints = "\n".join(record.get("retrieval_hints", []))
    props: dict[str, str | int | None] = {
        "Title": str(record["title"]),
        "Memory Type": str(record["memory_type"]),
        "Repo": str(record["repo"]),
        "Repo URL": record.get("repo_url") or None,
        "Branch": record.get("branch") or None,
        "CWD": record.get("cwd") or None,
        "Session ID": record.get("session_id") or None,
        "Source Kind": str(record["source_kind"]),
        "date:Source Date:start": str(record["source_date"]),
        "date:Source Date:is_datetime": 1,
        "Tags": tags,
        "Status": str(record["status"]),
        "Confidence": str(record["confidence"]),
        "Pinned": "__YES__" if record.get("pinned") else "__NO__",
        "Related Files": files,
        "Related PRs / Issues": refs,
        "Retrieval Hints": hints,
        "Storage Mode": str(record["storage_mode"]),
        "Duplicate Key": str(record["duplicate_key"]),
        "Content Hash": str(record.get("content_hash", "")),
    }
    project_page_url = record.get("project_page_url")
    if project_page_url:
        props["Project"] = json.dumps([str(project_page_url)], ensure_ascii=False)
    return props
