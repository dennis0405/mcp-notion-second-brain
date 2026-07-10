-- Create these under your own private Notion root page.
-- Example root page URL: https://app.notion.com/p/<your-root-page-id>

CREATE TABLE "Codex Project Index" (
  "Project Name" TITLE,
  "Repo" RICH_TEXT,
  "Repo URL" URL,
  "Local CWD Pattern" RICH_TEXT,
  "Primary Language" SELECT('TypeScript':blue, 'Python':green, 'Go':yellow, 'Kotlin':purple, 'Java':orange, 'Other':gray),
  "Frameworks" MULTI_SELECT('Next.js':default, 'React':blue, 'FastAPI':green, 'Express':yellow, 'Android':purple, 'Other':gray),
  "Important Commands" RICH_TEXT,
  "Default Tags" RICH_TEXT,
  "Status" SELECT('active':green, 'stale':yellow, 'archived':gray),
  "Last Retrieved At" DATE,
  "Last Updated At" DATE
);

CREATE TABLE "Codex Memory" (
  "Title" TITLE,
  "Memory Type" SELECT('session-summary':blue, 'decision':purple, 'bugfix':red, 'how-to':green, 'architecture':yellow, 'research':gray, 'gotcha':orange, 'setup':blue, 'test-result':green, 'dependency':pink, 'prompt-pattern':purple),
  "Repo" RICH_TEXT,
  "Repo URL" URL,
  "Branch" RICH_TEXT,
  "CWD" RICH_TEXT,
  "Session ID" RICH_TEXT,
  "Source Kind" SELECT('manual':green, 'session-start':gray, 'imported':blue, 'stop-hook':orange),
  "Source Date" DATE,
  "Last Verified At" DATE,
  "Tags" RICH_TEXT,
  "Status" SELECT('active':green, 'needs-review':yellow, 'stale':orange, 'archived':gray),
  "Confidence" SELECT('high':green, 'medium':yellow, 'low':red),
  "Pinned" CHECKBOX,
  "Related Files" RICH_TEXT,
  "Related PRs / Issues" RICH_TEXT,
  "Retrieval Hints" RICH_TEXT,
  "Storage Mode" SELECT('stored-as-provided':green, 'needs-review':yellow),
  "Duplicate Key" RICH_TEXT,
  "Content Hash" RICH_TEXT
);

-- After both databases exist, add the project-memory relation to Codex Project Index:
-- ADD COLUMN "Memories" RELATION('MEMORY_DATA_SOURCE_ID', DUAL 'Project');
