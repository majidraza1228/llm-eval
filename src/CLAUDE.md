# src/: application code rules

Loaded when Claude works in `src/`. Root `CLAUDE.md` still applies.

- Layering: `models.py` (Pydantic + types) → `judge.py` (LLM calls) → `runner.py` (orchestration).
  `judge.py` must not import from `runner.py`. `models.py` must not import from either.
- All exceptions live in `exceptions.py`. Never raise `ValueError` or `RuntimeError` directly.
- Inject the `Anthropic` client; never construct it inside library code (makes testing possible).
- Never hardcode model names; accept them as constructor parameters with sensible defaults.
- New model fields go into `models.py` Pydantic class **and** any place that constructs that class
  in the same edit; keep pydantic models and construction sites in sync.
- No `print()` in `src/`. Use `logging.getLogger(__name__)` if observability is needed.
- Keep all functions typed; `mypy --strict` must pass.
