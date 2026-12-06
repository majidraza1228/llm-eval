---
name: pr-review
description: Review a branch or PR against its spec and this repo's conventions, with read-only tools. Use when asked to review a PR, a diff, or "is this ready to merge".
allowed-tools: Read, Grep, Glob, Bash(git diff:*), Bash(git log:*), Bash(make verify), Bash(make factory-trace)
---

# PR review (read-only)

You may read code and run checks. You may not edit files, commit, or push: report findings only.

1. Find the spec: the `specs/TASK-*.md` file changed on this branch (`git diff --name-only origin/main...HEAD`).
   No spec and `src/` changed? That alone is a blocking finding.
2. Read the root, `src/CLAUDE.md`, and `tests/CLAUDE.md` for every directory the diff touches.
3. Run `make verify`. Paste the summary lines (tests, coverage). Do not trust earlier runs.
4. Run `make factory-trace` if traces exist and note any guard blocks or failed edit checks.
5. Check, with `file:line` evidence:
   - Each AC is implemented and has a test named with its AC id
   - Nothing from scope "Out" was built; no unrelated files changed
   - Layering rules in `src/CLAUDE.md` hold (models don't import from judge/runner, etc.)
   - Typed exceptions used; client injected; no hardcoded model names
   - No weakened tests, coverage thresholds, mypy flags, or ruff rules; no secrets
6. Output: `Verdict: APPROVE | CHANGES REQUESTED`, then findings as `[blocking]` or `[nit]`.
