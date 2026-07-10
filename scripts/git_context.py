from __future__ import annotations

import subprocess
from pathlib import Path


def _git(args: list[str], cwd: str | None = None) -> str | None:
    try:
        completed = subprocess.run(
            ["git", *args],
            cwd=cwd,
            check=True,
            text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
        )
    except (OSError, subprocess.CalledProcessError):
        return None
    return completed.stdout.strip()


def collect_git_context(cwd: str | None = None) -> dict[str, object]:
    cwd_path = Path(cwd or ".").resolve()
    root = _git(["rev-parse", "--show-toplevel"], str(cwd_path))
    if not root:
        return {
            "cwd": str(cwd_path),
            "git_root": None,
            "repo": f"local:{cwd_path.name}",
            "repo_url": None,
            "branch": None,
            "changed_files": [],
        }

    remote_url = _git(["remote", "get-url", "origin"], root)
    branch = _git(["branch", "--show-current"], root)
    changed = _git(["status", "--short"], root)
    changed_files: list[str] = []
    if changed:
        for line in changed.splitlines():
            path = line[3:].strip()
            if path:
                changed_files.append(path)

    repo = Path(root).name
    if remote_url:
        repo = remote_url.rstrip("/").removesuffix(".git").split("/")[-1]

    return {
        "cwd": str(cwd_path),
        "git_root": root,
        "repo": repo,
        "repo_url": remote_url,
        "branch": branch,
        "changed_files": changed_files,
    }

