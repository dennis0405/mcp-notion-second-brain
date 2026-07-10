# Storage Policy

Second-brain memory is private to the user's Notion workspace. Store user-approved memory content as provided.

## Preservation

- Do not redact or mask secrets, credentials, paths, logs, URLs, or exact errors from content the user explicitly asks to save.
- Preserve useful command output, exact errors, IDs, and setup details when they make future retrieval or debugging better.
- Prefer summarizing noisy output, but do not drop detail just because it looks sensitive.
- If a field is not mapped to a Notion property, keep it in the page body under additional data when possible.

## Raw Transcript References

- Do not store `transcript_path`, session JSONL paths, raw transcript URLs, or pointers to raw transcript artifacts.
- If useful information came from a transcript, summarize the reusable facts in the normal memory sections.
- If a user asks to preserve an exact raw transcript reference, report that raw transcript references are outside the MVP storage contract.

## Local Storage

- Do not create a local cache.
- Do not create a local outbox.
- If Notion is unavailable, report the failed save or retrieval instead of writing a fallback copy.

## Session Artifacts

Do not silently crawl local session artifacts or logs. If the user explicitly asks to save supplied session data, summarize reusable facts without adding raw transcript references.
