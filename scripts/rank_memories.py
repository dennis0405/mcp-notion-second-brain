from __future__ import annotations

from pathlib import PurePosixPath
from typing import Any


TYPE_PRIORITY = {
    "gotcha": 10,
    "bugfix": 9,
    "decision": 8,
    "architecture": 7,
    "how-to": 7,
    "setup": 6,
    "dependency": 6,
    "test-result": 5,
    "session-summary": 4,
    "research": 3,
    "prompt-pattern": 3,
}


def _norm(value: Any) -> str:
    return str(value or "").lower().strip()


def _path_overlap(a: list[str], b: list[str]) -> bool:
    left = {_norm(PurePosixPath(item.replace("\\", "/")).as_posix()) for item in a}
    right = {_norm(PurePosixPath(item.replace("\\", "/")).as_posix()) for item in b}
    if not left or not right:
        return False
    for lval in left:
        for rval in right:
            if lval == rval or lval.endswith("/" + rval) or rval.endswith("/" + lval):
                return True
    return False


def score_memory(record: dict[str, Any], context: dict[str, Any]) -> int:
    status = _norm(record.get("status"))
    if status in {"stale", "archived"}:
        return -100

    score = 0
    repo = _norm(record.get("repo"))
    ctx_repo = _norm(context.get("repo"))
    repo_url = _norm(record.get("repo_url"))
    ctx_repo_url = _norm(context.get("repo_url"))
    project_name = _norm(record.get("project_name"))
    ctx_project_name = _norm(context.get("project_name"))
    project_url = _norm(record.get("project_page_url"))
    ctx_project_url = _norm(context.get("project_page_url"))

    has_project_match = False
    if project_name and ctx_project_name and project_name == ctx_project_name:
        score += 50
        has_project_match = True
    elif project_url and ctx_project_url and project_url == ctx_project_url:
        score += 50
        has_project_match = True

    has_repo_match = False
    if repo and ctx_repo and repo == ctx_repo:
        score += 40
        has_repo_match = True
    elif repo_url and ctx_repo_url and repo_url == ctx_repo_url:
        score += 40
        has_repo_match = True

    if not has_project_match and not has_repo_match:
        return -100

    cwd = _norm(record.get("cwd"))
    ctx_cwd = _norm(context.get("cwd"))
    if cwd and ctx_cwd and (ctx_cwd.startswith(cwd) or cwd.startswith(ctx_cwd)):
        score += 25

    if _path_overlap(record.get("related_files", []), context.get("changed_files", [])):
        score += 25

    hints = " ".join(record.get("retrieval_hints", []) + record.get("tags", [])).lower()
    prompt = _norm(context.get("prompt"))
    if prompt and any(token in prompt for token in hints.split() if len(token) >= 4):
        score += 15

    if record.get("pinned"):
        score += 30

    score += TYPE_PRIORITY.get(_norm(record.get("memory_type")), 0)

    if _norm(record.get("branch")) and _norm(record.get("branch")) == _norm(context.get("branch")):
        score += 5

    if _norm(record.get("confidence")) == "low":
        score -= 15

    return score


def rank_memories(records: list[dict[str, Any]], context: dict[str, Any], *, limit: int = 5) -> list[dict[str, Any]]:
    scored = []
    for record in records:
        score = score_memory(record, context)
        if score > 0:
            enriched = dict(record)
            enriched["_score"] = score
            scored.append(enriched)
    scored.sort(key=lambda item: item["_score"], reverse=True)
    return scored[:limit]
