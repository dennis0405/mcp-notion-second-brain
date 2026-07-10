from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any


MEMORY_TYPES = {
    "session-summary",
    "decision",
    "bugfix",
    "how-to",
    "architecture",
    "research",
    "gotcha",
    "setup",
    "test-result",
    "dependency",
    "prompt-pattern",
}

STATUSES = {"active", "needs-review", "stale", "archived"}
CONFIDENCES = {"high", "medium", "low"}
STORAGE_MODES = {"stored-as-provided", "needs-review"}
SOURCE_KINDS = {"manual", "imported", "session-start", "stop-hook"}
MVP_WRITE_SOURCE_KINDS = {"manual", "imported"}

REQUIRED_FIELDS = {
    "title",
    "memory_type",
    "repo",
    "source_kind",
    "source_date",
    "status",
    "confidence",
    "storage_mode",
    "duplicate_key",
    "body_markdown",
}


@dataclass(frozen=True)
class ValidationResult:
    ok: bool
    errors: list[str]


def now_iso() -> str:
    return datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")


def ensure_list(value: Any) -> list[str]:
    if value is None:
        return []
    if isinstance(value, list):
        return [str(item).strip() for item in value if str(item).strip()]
    if isinstance(value, str):
        return [item.strip() for item in value.splitlines() if item.strip()]
    return [str(value).strip()]


def normalize_record(record: dict[str, Any]) -> dict[str, Any]:
    normalized = dict(record)
    normalized.setdefault("source_kind", "manual")
    normalized.setdefault("source_date", now_iso())
    normalized.setdefault("status", "active")
    normalized.setdefault("confidence", "medium")
    normalized.setdefault("storage_mode", "stored-as-provided")
    normalized.setdefault("pinned", False)
    normalized.setdefault("project_name", None)
    normalized.setdefault("project_page_url", None)
    normalized["tags"] = ensure_list(normalized.get("tags"))
    normalized["related_files"] = ensure_list(normalized.get("related_files"))
    normalized["related_refs"] = ensure_list(normalized.get("related_refs"))
    normalized["retrieval_hints"] = ensure_list(normalized.get("retrieval_hints"))
    return normalized


def validate_record(record: dict[str, Any], *, mvp_write: bool = True) -> ValidationResult:
    errors: list[str] = []

    missing = sorted(field for field in REQUIRED_FIELDS if not record.get(field))
    for field in missing:
        errors.append(f"missing required field: {field}")

    memory_type = record.get("memory_type")
    if memory_type and memory_type not in MEMORY_TYPES:
        errors.append(f"invalid memory_type: {memory_type}")

    status = record.get("status")
    if status and status not in STATUSES:
        errors.append(f"invalid status: {status}")

    confidence = record.get("confidence")
    if confidence and confidence not in CONFIDENCES:
        errors.append(f"invalid confidence: {confidence}")

    storage_mode = record.get("storage_mode")
    if storage_mode and storage_mode not in STORAGE_MODES:
        errors.append(f"invalid storage_mode: {storage_mode}")

    source_kind = record.get("source_kind")
    if source_kind and source_kind not in SOURCE_KINDS:
        errors.append(f"invalid source_kind: {source_kind}")
    if mvp_write and source_kind and source_kind not in MVP_WRITE_SOURCE_KINDS:
        errors.append(f"source_kind is not enabled for MVP write: {source_kind}")

    body = str(record.get("body_markdown", ""))
    if not body.strip():
        errors.append("body_markdown must not be empty")

    return ValidationResult(ok=not errors, errors=errors)
