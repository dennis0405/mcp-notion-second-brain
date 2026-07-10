# Second Brain Notion

Codex에서 명시적으로 요청한 작업 기억을 Notion에 저장하고 다시 찾아 쓰기 위한 Codex plugin marketplace repo입니다.

이 repo는 Codex marketplace layout을 따릅니다. 사용자는 `~/.agents/plugins/marketplace.json`을 직접 수정하지 않고 GitHub repo를 marketplace로 등록한 뒤 plugin을 설치할 수 있습니다.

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

### 1. 사전 준비

필요한 것:

- Codex CLI
- Codex plugin 기능을 사용할 수 있는 환경
- Notion 계정과 workspace
- Notion MCP OAuth 인증 가능 상태
- `python3`

### 2. Marketplace 등록

GitHub repo를 Codex plugin marketplace로 등록합니다.

```bash
codex plugin marketplace add dennis0405/mcp-notion-second-brain --ref main
```

등록된 marketplace 목록을 확인합니다.

```bash
codex plugin marketplace list
```

### 3. Plugin 설치

이 repo의 marketplace 이름은 `second-brain`이고 plugin 이름은 `second-brain-notion`입니다.

```bash
codex plugin add second-brain-notion@second-brain
codex plugin list
```

설치 결과에서 `second-brain-notion@second-brain`이 `installed, enabled`로 보여야 합니다.

plugin 설치 후에는 새 Codex session을 열어야 `$second-brain` skill이 잡힙니다.

### 4. Notion MCP 로그인

Notion MCP가 이미 등록되어 있다면 로그인만 하면 됩니다.

```bash
codex mcp login notion
codex mcp list
```

`notion` MCP가 없다면 먼저 등록합니다.

```bash
codex mcp add notion --url https://mcp.notion.com/mcp --oauth-resource https://mcp.notion.com
codex mcp login notion
codex mcp list
```

OAuth가 만료되었거나 권한이 꼬였으면 다시 `codex mcp login notion`을 실행합니다.

### 5. Notion root page 준비

자기 Notion workspace에 private root page를 하나 만들거나 기존 page를 선택합니다.

예시 URL 형식:

```text
https://app.notion.com/p/<your-root-page-id>
```

다른 사람의 Notion page URL, database ID, data source URL을 재사용하거나 commit하지 마세요.

### 6. Setup workflow 실행

새 Codex session에서 `$second-brain setup`을 호출하고 root page URL을 제공합니다.

```text
$second-brain setup https://app.notion.com/p/<your-root-page-id>
```

setup workflow가 수행하는 일:

1. `codex mcp get notion`으로 local Notion MCP 등록 여부 확인
2. Notion MCP로 workspace auth와 root page 접근 가능 여부 확인
3. root page 아래에 `Codex Project Index` database 생성
4. root page 아래에 `Codex Memory` database 생성
5. `Codex Project Index.Memories`와 `Codex Memory.Project` relation 설정
6. 사용자 허락 후 `~/.config/second-brain-notion/config.json` 생성
7. 생성된 database와 relation fetch로 검증

기본 config 위치:

```text
~/.config/second-brain-notion/config.json
```

필요하면 `SECOND_BRAIN_CONFIG` 환경 변수로 config 경로를 override할 수 있습니다.

### 7. 사용

저장:

```text
$second-brain 이 결정 내용을 memory로 저장해줘.
```

프로젝트에 연결해서 저장:

```text
$second-brain my project 프로젝트에 현재 설정 과정을 저장해줘.
```

조회:

```text
$second-brain 예전에 저장한 auth 관련 내용 찾아봐.
```

## 현재 범위

구현된 것:

- Codex marketplace layout
- `$second-brain` skill instructions
- Notion setup workflow
- external user config: `~/.config/second-brain-notion/config.json`
- memory taxonomy와 capture policy
- Project Index helper
- project-aware memory relation flow
- 입력된 내용을 최대한 보존하는 storage policy
- schema validation
- duplicate key generation
- Notion MCP create/update에 바로 넣을 수 있는 payload generation

MVP에서 제외한 것:

- 자동 `Stop` hook capture
- 자동 `SessionStart` retrieval
- local cache 또는 outbox fallback
- Python script에서 Notion OAuth token에 직접 접근하는 방식

## 개발용 명령

plugin root:

```text
plugins/second-brain-notion
```

unit tests:

```bash
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s plugins/second-brain-notion/tests -t plugins/second-brain-notion
```

plugin validation:

```bash
python3 /home/dennis0405/.codex/skills/.system/plugin-creator/scripts/validate_plugin.py plugins/second-brain-notion
```

setup helper:

```bash
python3 plugins/second-brain-notion/scripts/setup_notion.py doctor
python3 plugins/second-brain-notion/scripts/setup_notion.py prepare --root-page-url https://app.notion.com/p/<your-root-page-id>
python3 plugins/second-brain-notion/scripts/setup_notion.py config-path
```

## Notion schema

schema 원본:

```text
plugins/second-brain-notion/config/notion-database-schemas.sql
```

생성되는 database:

- `Codex Memory`
- `Codex Project Index`

relation:

```sql
ADD COLUMN "Memories" RELATION('<MEMORY_DATA_SOURCE_ID>', DUAL 'Project')
```

이 relation으로 `Codex Project Index.Memories`와 `Codex Memory.Project`가 연결됩니다.

## 운영 원칙

- 사용자가 명시적으로 요청할 때만 저장하거나 조회합니다.
- 자동 session 시작 조회를 하지 않습니다.
- 자동 session 종료 저장을 하지 않습니다.
- 다른 사용자의 Notion page/database/data source ID를 public repo에 넣지 않습니다.
- 사용자별 설정은 plugin 밖의 `~/.config/second-brain-notion/config.json`에 저장합니다.
- Notion을 사용할 수 없으면 저장 실패를 보고하고 local fallback을 만들지 않습니다.
