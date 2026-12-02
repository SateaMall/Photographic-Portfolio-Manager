# Agent Catalog

The repo-specific agents live in `.opencode/agents/`. They are OpenCode subagents: each file sets the
agent's scope and which commands it may run without asking.

## Available Agents

- `front-end.md` - writes and updates frontend code under `frontend/` only. When a request needs a
  backend change, it explains the change instead of making it. May run `npm run lint` and
  `npm run build` without asking.
- `test-agent.md` - writes and updates tests only, without changing production code. May run
  `./mvnw test`, `./mvnw -Dtest=... test` and the same `mvn` commands without asking.

Both agents ask before editing files or running any other command, and cannot fetch web pages.

## Suggested Usage

- Give each agent a narrow task and the acceptance criteria.
- Keep tasks within the agent's scope: frontend-only for `front-end`, tests-only for `test-agent`.
- Require the validation commands allowed in each file unless the task is documentation-only.
- When a task crosses that scope, finish the in-scope part and describe the rest for the next agent.

## Common Rules

- Read `AGENTS.md` first.
- Do not expose secrets from `.env.server`, `.env.local`, `.env` (repository root), or active service environment files.
- Prefer focused changes over cleanup-only edits.
- Preserve the existing architecture unless the task explicitly requests refactoring.
