# Second Brain Notion

This is a Codex plugin marketplace repository for storing explicitly requested
work memories in Notion and retrieving them for later use.

This repository follows the Codex marketplace layout.
Users can register the GitHub repository as a marketplace and then install the plugin.

```text
.
├── .agents/plugins/marketplace.json
└── plugins/second-brain-notion/
    ├── .codex-plugin/plugin.json
    ├── .mcp.json
    ├── config/
    ├── scripts/
    ├── skills/
    └── tests/
```

## Getting Started

### 1. Prerequisites

Requirements:

- Codex CLI
- An environment with Codex plugin support
- A Notion account and workspace
- The ability to authenticate with Notion MCP via OAuth
- `python3`

### 2. Register the Marketplace

Register the GitHub repository as a Codex plugin marketplace.

```bash
codex plugin marketplace add dennis0405/mcp-notion-second-brain --ref main
```

Check the registered marketplace list.

```bash
codex plugin marketplace list
```

### 3. Install the Plugin

The marketplace name for this repository is `second-brain`, and the plugin name is `second-brain-notion`.

```bash
codex plugin add second-brain-notion@second-brain
codex plugin list
```

The installation result should show `second-brain-notion@second-brain` as `installed, enabled`.

After installing the plugin, open a new Codex session so that the `$second-brain` skill is available.

### 4. Sign In to Notion MCP

If Notion MCP is already registered, you only need to sign in.

```bash
codex mcp login notion
codex mcp list
```

If the `notion` MCP is not registered, register it first.

```bash
codex mcp add notion --url https://mcp.notion.com/mcp --oauth-resource https://mcp.notion.com
codex mcp login notion
codex mcp list
```

If OAuth has expired or permissions are misconfigured, run `codex mcp login notion` again.

### 5. Prepare a Notion Root Page

Create a private root page in your Notion workspace or select an existing page.

Example URL format:

```text
https://app.notion.com/p/<your-root-page-id>
```

Do not reuse or commit another user's Notion page URL, database ID, or data source URL.

### 6. Run the Setup Workflow

In a new Codex session, invoke `$second-brain setup` and provide the root page URL.

```text
$second-brain setup https://app.notion.com/p/<your-root-page-id>
```

The setup workflow performs the following steps:

1. Checks whether the local Notion MCP is registered using `codex mcp get notion`
2. Verifies workspace authentication and root page access through Notion MCP
3. Creates the `Codex Project Index` database under the root page
4. Creates the `Codex Memory` database under the root page
5. Configures the relation between `Codex Project Index.Memories` and `Codex Memory.Project`
6. Creates `~/.config/second-brain-notion/config.json` after receiving user permission
7. Verifies the created databases and relation by fetching them

Default config location:

```text
~/.config/second-brain-notion/config.json
```

If needed, you can override the config path with the `SECOND_BRAIN_CONFIG` environment variable.

### 7. Usage

Save a memory:

```text
$second-brain Save this decision as a memory.
```

Save a memory linked to a project:

```text
$second-brain Save the current setup process under the {my_project} project.
```

Retrieve memories:

```text
$second-brain Find the authentication-related information saved previously.
```

## Current Scope

Implemented:

- Codex marketplace layout
- `$second-brain` skill instructions
- Notion setup workflow
- External user config: `~/.config/second-brain-notion/config.json`
- Memory taxonomy and capture policy
- Project Index helper
- Project-aware memory relation flow
- Storage policy that preserves the provided content as much as possible
- Schema validation
- Duplicate key generation
- Payload generation ready for Notion MCP create/update operations

Excluded from the MVP:

- Automatic `Stop` hook capture
- Automatic `SessionStart` retrieval
- Local cache or outbox fallback
- Direct access to Notion OAuth tokens from Python scripts

## Development Commands

Plugin root:

```text
plugins/second-brain-notion
```

Unit tests:

```bash
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s plugins/second-brain-notion/tests -t plugins/second-brain-notion
```

Plugin validation:

```bash
python3 /home/dennis0405/.codex/skills/.system/plugin-creator/scripts/validate_plugin.py plugins/second-brain-notion
```

Setup helper:

```bash
python3 plugins/second-brain-notion/scripts/setup_notion.py doctor
python3 plugins/second-brain-notion/scripts/setup_notion.py prepare --root-page-url https://app.notion.com/p/<your-root-page-id>
python3 plugins/second-brain-notion/scripts/setup_notion.py config-path
```

## Notion Schema

Schema source:

```text
plugins/second-brain-notion/config/notion-database-schemas.sql
```

Created databases:

- `Codex Memory`
- `Codex Project Index`

Relation:

```sql
ADD COLUMN "Memories" RELATION('<MEMORY_DATA_SOURCE_ID>', DUAL 'Project')
```

This relation connects `Codex Project Index.Memories` and `Codex Memory.Project`.

## Operating Principles

- Memories are saved or retrieved only when explicitly requested by the user.
- No automatic retrieval is performed at session start.
- No automatic saving is performed at session end.
- Do not include another user's Notion page, database, or data source IDs in the public repository.
- User-specific configuration is stored outside the plugin at `~/.config/second-brain-notion/config.json`.
- If Notion is unavailable, report the failed save and do not create a local fallback.
