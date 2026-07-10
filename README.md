# Second Brain Notion

Codex에서 명시적으로 요청한 작업 기억을 Notion에 저장하고 다시 찾아 쓰기 위한 Codex plugin입니다.

이 plugin은 Codex apps connector가 아니라 standalone Notion MCP 서버를 사용합니다. 자동 세션 시작 조회나 자동 세션 종료 저장은 MVP 범위에 포함하지 않습니다. 사용자가 `$second-brain`을 명시적으로 호출할 때만 저장하거나 조회합니다.

## Getting Started

아래 절차는 다른 사용자가 이 GitHub repo를 받아 자기 Codex와 자기 Notion workspace에 연결하는 기준입니다.

### 1. 사전 준비

필요한 것:

- Codex CLI
- Codex plugin 기능을 사용할 수 있는 환경
- Notion 계정과 workspace
- Notion MCP OAuth 인증 가능 상태
- `git`
- `python3`

### 2. Repo 클론

현재 repo는 Codex plugin source입니다. 우선 로컬 plugin source 위치로 clone합니다.

```bash
mkdir -p ~/plugins
git clone https://github.com/dennis0405/mcp-notion-second-brain.git ~/plugins/second-brain-notion
cd ~/plugins/second-brain-notion
```

이미 다른 위치에 clone했다면 `~/plugins/second-brain-notion`을 그 위치로 향하는 symlink로 만들어도 됩니다.

```bash
mkdir -p ~/plugins
ln -s /path/to/mcp-notion-second-brain ~/plugins/second-brain-notion
```

### 3. Personal marketplace 등록

`codex plugin add`는 plugin repo URL을 직접 설치하는 방식이 아니라, configured marketplace에 등록된 plugin을 설치하는 방식입니다. 그래서 이 repo를 personal marketplace에 등록해야 합니다.

`~/.agents/plugins/marketplace.json`이 없다면 아래처럼 생성합니다.

```bash
mkdir -p ~/.agents/plugins
```

```json
{
  "name": "personal",
  "interface": {
    "displayName": "Personal"
  },
  "plugins": [
    {
      "name": "second-brain-notion",
      "source": {
        "source": "local",
        "path": "./plugins/second-brain-notion"
      },
      "policy": {
        "installation": "AVAILABLE",
        "authentication": "ON_INSTALL"
      },
      "category": "Productivity"
    }
  ]
}
```

이미 `~/.agents/plugins/marketplace.json`이 있다면 파일 전체를 덮어쓰지 말고 `plugins` 배열에 `second-brain-notion` 항목만 추가합니다.

### 4. Codex plugin 설치

```bash
codex plugin add second-brain-notion@personal
codex plugin list
```

설치 결과에서 `second-brain-notion@personal`이 `installed, enabled`로 보여야 합니다.

plugin 설치 후에는 새 Codex session을 열어야 `$second-brain` skill이 잡힙니다.

### 5. Notion MCP 등록과 로그인

이 plugin은 Notion MCP 서버를 사용합니다. 환경에 이미 `notion` MCP가 등록되어 있으면 로그인만 하면 됩니다.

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

Notion OAuth가 만료되었거나 권한이 꼬였으면 다시 `codex mcp login notion`을 실행합니다.

### 6. Notion root page 준비

자기 Notion workspace에 private root page를 하나 만들거나 기존 page를 선택합니다.

예시 URL 형식:

```text
https://app.notion.com/p/<your-root-page-id>
```

다른 사람의 Notion page URL, database ID, data source URL을 재사용하거나 commit하지 마세요. 모든 Notion ID는 사용자별 local 설정이어야 합니다.

### 7. Notion database 생성

root page 아래에 두 database를 만듭니다.

- `Codex Memory`
- `Codex Project Index`

schema 원본은 `config/notion-database-schemas.sql`입니다.

기본 순서:

1. `Codex Project Index` database 생성
2. `Codex Memory` database 생성
3. 두 database의 data source ID 확인
4. `Codex Project Index`에 memory relation 추가

relation은 두 data source ID를 알게 된 뒤 추가합니다.

```sql
ADD COLUMN "Memories" RELATION('MEMORY_DATA_SOURCE_ID', DUAL 'Project')
```

이 relation으로 `Codex Project Index.Memories`와 `Codex Memory.Project`가 연결됩니다.

### 8. 로컬 설정 작성

각자의 Notion ID를 local config에 저장합니다.

```bash
cp config/second-brain.example.json config/second-brain.local.json
```

`config/second-brain.local.json`에 아래 값을 채웁니다.

- `notion_root_page_url`
- `root_page_id`
- `memory_database_id`
- `memory_data_source_url`
- `project_database_id`
- `project_data_source_url`

`config/second-brain.local.json`은 git ignore 대상입니다. 이 파일에는 workspace-specific Notion ID가 들어가므로 commit하지 않습니다.

주의: plugin을 설치한 뒤 `config/second-brain.local.json`을 수정했다면 Codex가 이미 만든 plugin cache에는 수정 전 파일이 남아 있을 수 있습니다. 이 경우 plugin을 다시 설치하거나 cache를 갱신한 뒤 새 Codex session을 여세요.

```bash
codex plugin add second-brain-notion@personal
```

### 9. 로컬 검증

memory payload 생성이 되는지 확인합니다.

```bash
python3 scripts/capture_memory.py prepare --record-json tests/fixtures/sample_memory_record.json
```

project payload 생성이 되는지 확인합니다.

```bash
python3 scripts/project_index.py prepare --project-json project.json
```

`project.json`은 직접 만든 project 후보 JSON 파일입니다. 예시는 아래와 같습니다.

```json
{
  "project_name": "my project",
  "primary_language": "Python",
  "default_tags": ["my-project", "notion", "codex"]
}
```

### 10. 사용

새 Codex session에서 `$second-brain`을 명시적으로 호출합니다.

예시:

```text
$second-brain 이 결정 내용을 memory로 저장해줘.
```

```text
$second-brain my project 프로젝트에 현재 설정 과정을 저장해줘.
```

```text
$second-brain 예전에 저장한 auth 관련 내용 찾아봐.
```

## 현재 범위

구현된 것:

- `$second-brain` skill instructions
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

## Notion MCP 인증

이 plugin은 standalone Notion MCP 서버를 사용합니다.

```bash
codex mcp login notion
```

등록 상태 확인:

```bash
codex mcp list
```

Notion MCP 인증이나 권한 문제로 저장에 실패하면 local fallback copy를 만들지 않고 실패를 보고합니다.

## 로컬 상태

이 MVP는 local cache나 outbox를 사용하지 않습니다. Notion이 유일한 persistence layer입니다.

## Memory Record 준비

```bash
python3 scripts/capture_memory.py prepare --record-json tests/fixtures/sample_memory_record.json
```

성공하면 반환된 `notion.properties`와 `notion.content`를 Notion MCP create/update page tool에 사용합니다.

일반적인 사용자 요청 기반 저장은 `source_kind = manual`을 사용합니다. 명시적인 외부 가져오기는 `source_kind = imported`를 사용합니다.

raw transcript reference는 MVP에서 의도적으로 거부합니다. `transcript_path`, session JSONL path, raw transcript URL 같은 원본 transcript 포인터를 저장하지 말고, transcript에서 얻은 유용한 사실만 일반 memory section에 요약해서 저장합니다.

project-aware capture를 하려면 먼저 project를 resolve하거나 생성합니다.

```bash
python3 scripts/project_index.py prepare --project-json project.json
```

그다음 memory record에 `project_page_url`을 넣습니다. memory payload에는 `Project` relation이 포함됩니다.

## 운영 원칙

- 사용자가 명시적으로 요청할 때만 저장하거나 조회합니다.
- 자동 session 시작 조회를 하지 않습니다.
- 자동 session 종료 저장을 하지 않습니다.
- 다른 사용자의 Notion page/database/data source ID를 public repo에 넣지 않습니다.
- `config/second-brain.local.json`은 local-only 파일로 유지합니다.
- Notion을 사용할 수 없으면 저장 실패를 보고하고 local fallback을 만들지 않습니다.
