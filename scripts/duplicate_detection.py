from __future__ import annotations

import hashlib
import re
from typing import Any


def canonical_text(value: str) -> str:
    text = value.lower().strip()
    text = re.sub(r"[^\w\s./:-]+", " ", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def canonical_files(files: list[str]) -> list[str]:
    cleaned = []
    for file_path in files:
        path = file_path.strip().replace("\\", "/")
        path = re.sub(r"^\./", "", path)
        if path:
            cleaned.append(path)
    return sorted(set(cleaned))[:10]


def compute_duplicate_key(record: dict[str, Any]) -> str:
    project = canonical_text(str(record.get("project_name", "")))
    repo = canonical_text(str(record.get("repo", "")))
    memory_type = canonical_text(str(record.get("memory_type", "")))
    title = canonical_text(str(record.get("title", "")))
    files = "\n".join(canonical_files([str(item) for item in record.get("related_files", [])]))
    source = "\n".join([project, repo, memory_type, title, files])
    return "sha256:" + hashlib.sha256(source.encode("utf-8")).hexdigest()


def compute_content_hash(body_markdown: str) -> str:
    return "sha256:" + hashlib.sha256(body_markdown.encode("utf-8")).hexdigest()
