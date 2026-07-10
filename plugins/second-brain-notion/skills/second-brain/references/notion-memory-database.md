# Notion Memory Database

Root page:

```text
https://app.notion.com/p/<your-root-page-id>
```

Create two databases under the user's own private root page.

## Codex Memory

Required properties:

- `Title`
- `Memory Type`
- `Repo`
- `Repo URL`
- `Branch`
- `CWD`
- `Session ID`
- `Source Kind`
- `Source Date`
- `Last Verified At`
- `Tags`
- `Status`
- `Confidence`
- `Pinned`
- `Related Files`
- `Related PRs / Issues`
- `Retrieval Hints`
- `Project`
- `Storage Mode`
- `Duplicate Key`
- `Content Hash`

`Tags` is rich text, not a multi-select. Store newline-separated tags so new tags do not require schema changes.

`Storage Mode` defaults to `stored-as-provided`.

`Source Kind` is `manual` for normal user-requested captures and `imported` for explicit imports. Automatic `session-start` and `stop-hook` writes are not part of the MVP schema.

`Project` is a relation to `Codex Project Index`. Notion MCP represents relation values as JSON arrays of page URLs, for example:

```json
["https://app.notion.com/p/<project-page-id>"]
```

## Codex Project Index

Required properties:

- `Project Name`
- `Repo`
- `Repo URL`
- `Local CWD Pattern`
- `Primary Language`
- `Frameworks`
- `Important Commands`
- `Default Tags`
- `Status`
- `Last Retrieved At`
- `Last Updated At`
- `Memories`

`Memories` is the synced relation back to `Codex Memory`.

## Project-Aware Capture

When the user names a project, such as `$second-brain second brain 프로젝트에 ...`:

1. Search `Codex Project Index` for `Project Name = second brain`.
2. Reuse an exact title match.
3. If no exact match exists, create a Project Index page.
4. Save the memory into `Codex Memory` with `Project` set to the Project Index page URL.
5. Fetch either side to verify the reverse `Memories` link exists.

## Schema Source

Use:

```text
config/notion-database-schemas.sql
```

The setup helper reads this schema source:

```bash
python3 scripts/setup_notion.py prepare --root-page-url <root-page-url>
```

After creating databases, fetch them and store the database ids and `collection://...` data source URLs in external user config:

```text
~/.config/second-brain-notion/config.json
```

`SECOND_BRAIN_CONFIG` can override the config path. Do not store user-specific Notion IDs in plugin files.
