# Manual Retrieval Policy

Second-brain retrieval is explicit-only. Do not retrieve or inject memory at `SessionStart`.

Use this policy only when the user asks to retrieve, search, recall, or reference second-brain memory.

Limits:

- at most 5 memories
- 3-4 bullets per memory
- stale and archived memories excluded
- low-confidence memories penalized
- pinned active memories prioritized

Ranking:

```text
project relation match      +50
repo match                 +40
cwd/module path match       +25
related file path match     +25
tag/hint match              +15
pinned                      +30
memory type priority        +10
branch match                +5
stale or archived           -100
low confidence              -15
```

Preferred source:

1. Notion MCP `Codex Memory` database

When the user provides a project name, first resolve the project in `Codex Project Index`, then retrieve memories related through `Codex Memory.Project` / `Codex Project Index.Memories`. If the project relation cannot be queried directly, search `Codex Memory` with the project name, tags, repo, and retrieval hints, then prefer results whose `Project` relation points at the resolved project page.

If Notion MCP is unavailable, report that retrieval cannot be completed. There is no local cache fallback. Never use second-brain context silently.
