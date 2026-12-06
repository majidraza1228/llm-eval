# LLM Eval: project context

Loaded into every Claude Code session in this repo. Nested `CLAUDE.md` files in `src/`, `tests/`
and `specs/` add rules for those directories. Keep all of them short, factual and current.

## What this is
A Python framework for running LLM evaluations with an LLM-as-judge capability, built and
maintained through a spec-driven "Software Factory". The framework is deliberately focused so the
factory mechanics are easy to see.

## Commands
- `make verify`: secret scan + lint + typecheck + tests with coverage gates. **Must pass before any PR.**
- `make test`: run pytest
- `make lint`: ruff lint check
- `make typecheck`: mypy type check
- `node scripts/factory/worktree.mjs new TASK-NNN`: isolated git worktree + branch for a ticket
- `make factory-trace`: summary of the last session's hook trace (blocks, edits, verify runs)

## Layout
- `src/llm_eval/`: core eval code (`models.py`, `judge.py`, `runner.py`); see `src/CLAUDE.md`
- `tests/`: pytest tests through the Python API; see `tests/CLAUDE.md`
- `specs/`: one spec per ticket; see `specs/CLAUDE.md`
- `.claude/agents/`: stage sub-agents. `.claude/skills/`: reusable procedures. `.claude/hooks/`: gates
- `scripts/factory/`: worktrees, parallel runs, secret scan, trace report. `.githooks/`: git gates
- `.factory/` (git-ignored): traces and verify logs for human inspection

## Conventions
- Python 3.12+, strict mypy, Pydantic v2 for all data models
- Inject the `Anthropic` client; never construct it inside the library code
- Never hardcode model names; pass them as constructor parameters
- Raise typed exceptions from `src/llm_eval/exceptions.py`; callers decide how to handle them
- No `print()` in `src/`. Use `logging` if observability is needed
- Commit subjects start with `TASK-NNN:` (or `factory:`, `chore:`, `docs:`, `fix:`)

## The pipeline: Plan -> Design -> Build -> Test -> PR
| Stage | Who | Output |
| --- | --- | --- |
| Spec | human or `/new-spec` (write-spec skill) | `specs/TASK-NNN-*.md`, status `ready` |
| Plan + Design | `planner` agent | Design + Implementation plan sections, status `planned` |
| Test (red) | `test-writer` agent | failing AC-named tests, status `in_progress` |
| Build (green) | `builder` agent | smallest `src/` change, `make verify` green, status `in_review` |
| Review | `reviewer` agent (or `/review-pr`) | verdict in Review notes |
| PR | `/ship-ticket` orchestrator | PR with verdict, trace summary, verify log |

No spec, no code. Run one ticket with `/ship-ticket specs/<file>.md`; run several with
`/parallel-tickets TASK-002 TASK-003` (one worktree each, never on `main`).

## Guardrails (enforced by hooks; do not try to bypass)
- Protected: `.env*`, lockfile, `.git/`, `.githooks/`, `.claude/hooks/`, `.claude/settings.json`,
  CI workflows, `scripts/factory/`, and quality configs (`pyproject.toml`)
- No secrets in code or commands; read them from env vars and document in `.env.example`
- Never skip tests, weaken thresholds, use `--no-verify`, force push, push to `main`, or `rm -rf`
