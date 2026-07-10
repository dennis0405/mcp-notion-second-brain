# Memory Taxonomy

Use the narrowest useful type.

| Type | Use When |
|---|---|
| `session-summary` | A whole work session needs a short reusable summary. |
| `decision` | A design choice and rationale should be remembered. |
| `bugfix` | A bug cause, failed approach, and final fix are reusable. |
| `how-to` | The content is a repeatable procedure. |
| `architecture` | The content explains boundaries, modules, data flow, or ownership. |
| `research` | The content summarizes investigation or comparison. |
| `gotcha` | The content is a trap future Codex sessions should avoid. |
| `setup` | The content explains environment/bootstrap/config setup. |
| `test-result` | The content records a meaningful test pattern or failure mode. |
| `dependency` | The content records library, API, SDK, or version-specific behavior. |
| `prompt-pattern` | The content is a reusable prompt/workflow for Codex. |

Prefer `gotcha`, `bugfix`, and `decision` over generic `session-summary` when the memory is specific.

