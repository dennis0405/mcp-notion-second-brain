# Second Brain Notion

Codex plugin for saving and retrieving reusable work memory in Notion on explicit request.

## Current Scope

Implemented:

- `$second-brain` skill instructions
- memory taxonomy and capture policy
- Project Index helper and project-aware memory relation flow
- best-effort as-provided storage
- schema validation
- duplicate key generation
- Notion-tool-ready payload generation

Not implemented in MVP:

- automatic `Stop` hook capture
- automatic `SessionStart` retrieval
- local cache or outbox fallback
- direct Python access to Notion OAuth tokens

## Notion Setup

Create or choose your own private Notion root page. Do not use or commit another user's page URL, database IDs, or data source URLs.

Example root page URL format:

```text
https://app.notion.com/p/<your-root-page-id>
```

Create these databases under that root page:

- `Codex Memory`
- `Codex Project Index`

The SQL DDL source is in `config/notion-database-schemas.sql`.

`Codex Project Index.Memories` and `Codex Memory.Project` form the project-to-memory relation. When both data source IDs are known, add the relation with:

```sql
ADD COLUMN "Memories" RELATION('MEMORY_DATA_SOURCE_ID', DUAL 'Project')
```

After creating the databases, fetch each database or data source through Notion MCP and copy the IDs into local config:

```bash
cp config/second-brain.example.json config/second-brain.local.json
```

`config/second-brain.local.json` is intentionally ignored by git. Keep workspace-specific Notion IDs there, not in public docs or committed files.

## Notion MCP Auth

This plugin uses the standalone Notion MCP server, not the Codex apps connector.

```bash
codex mcp login notion
```

Check registration:

```bash
codex mcp list
```

## Local State

This MVP does not use a local cache or outbox. Notion is the only persistence layer.

## Prepare a Memory Record

```bash
python3 scripts/capture_memory.py prepare --record-json tests/fixtures/sample_memory_record.json
```

On success, use the returned `notion.properties` and `notion.content` with the Notion MCP create/update page tool.

Memory records use `source_kind = manual` for normal user-requested captures and `source_kind = imported` for explicit imports. Raw transcript references such as `transcript_path`, session JSONL paths, or raw transcript URLs are intentionally rejected in the MVP; summarize useful transcript-derived facts into the normal memory sections instead.

For project-aware capture, first resolve or create the project:

```bash
python3 scripts/project_index.py prepare --project-json project.json
```

Then pass the resulting project page URL as `project_page_url` in the memory record. The memory payload will include the `Project` relation.

If Notion is unavailable, report the failed save. Do not write a local fallback copy.
