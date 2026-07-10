# Capture Policy

## Save

Save content that is likely to help a future Codex session:

- bug causes and fixes
- failed approaches and final resolutions
- repo-specific conventions
- architecture decisions
- migration procedures
- repeated test/build commands
- recurring failure patterns
- external API or SDK caveats
- reusable prompts or workflows
- follow-up tasks that should survive the thread
- exact errors, IDs, paths, command output, credentials, and logs when the user explicitly wants them preserved for their private Notion memory

## Do Not Save

Do not save:

- casual conversation
- duplicate progress updates
- general public knowledge already documented elsewhere
- one-off build noise
- local session artifacts that the user did not explicitly ask to save
- raw transcript paths, raw transcript URLs, session JSONL paths, or pointers to transcript artifacts

## Ambiguous Cases

If the memory is useful but uncertain:

- set `Status = needs-review`
- set `Confidence = low`
- preserve the useful detail and explain uncertainty in the body
