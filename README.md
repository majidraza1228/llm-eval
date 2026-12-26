# llm-eval

Python library for running LLM evaluations. Supports LLM-as-judge, deterministic scorers (exact match, BLEU, ROUGE-L), token tracking, and a CLI for running eval suites from CI.

Part of a two-repo eval framework:
- **llm-eval** (this repo) — execution layer: runs evals, scores outputs, logs results
- **[eval-framework](https://github.com/majidraza1228/eval-framework)** — guidance layer: Claude Code skills for designing eval pipelines

## Install

```bash
pip install git+https://github.com/majidraza1228/llm-eval.git
```

Requires Python 3.12+ and an `ANTHROPIC_API_KEY` environment variable.

## Quick start

```python
from llm_eval import EvalRunner, EvalCase

runner = EvalRunner()  # defaults: claude-sonnet-4-6 product, claude-haiku judge
cases = [
    EvalCase(id="q1", input="What is the capital of France?", expected="Paris"),
    EvalCase(id="q2", input="Summarise this in one sentence: ...", expected=None),
]
suite = runner.run("geography", cases)
print(f"Pass rate: {suite.pass_rate:.0%}  run_id: {suite.run_id}")
```

## Scorers

Three deterministic scorers ship out of the box. Use them when the correctness criterion is objective — no LLM judge needed.

```python
from llm_eval import EvalRunner, ExactMatchScorer, BLEUScorer, ROUGELScorer

# Exact match (case-insensitive strip)
runner = EvalRunner(scorer=ExactMatchScorer())

# BLEU >= 0.5 → PASS
runner = EvalRunner(scorer=BLEUScorer(threshold=0.5))

# ROUGE-L F1 >= 0.5 → PASS
runner = EvalRunner(scorer=ROUGELScorer(threshold=0.5))
```

When `scorer` is set, `run()` calls it instead of the LLM judge — no extra API calls.

## LLM judge

The default judge uses Claude tool use to return structured verdicts. The judge model is pinned separately from the product model.

```python
from llm_eval import EvalRunner, LLMJudge

judge = LLMJudge(model="claude-haiku-4-5-20251001")
runner = EvalRunner(model="claude-sonnet-4-6", judge=judge)
suite = runner.run("my-suite", cases)

# Per-case token counts
for r in suite.results:
    print(r.tokens_in, r.tokens_out, r.judge_tokens_in, r.judge_tokens_out)
```

## Observability

Every run gets a `run_id` (UUID4) and `timestamp` automatically. Log to JSONL for drift tracking:

```python
from pathlib import Path

log = Path(".evals/runs.jsonl")
log.parent.mkdir(exist_ok=True)
with log.open("a") as f:
    f.write(suite.model_dump_json() + "\n")
```

Compare runs by `run_id`. Fail CI if `pass_rate` drops below a threshold.

## CLI

```bash
# Run a suite file, exit non-zero if pass rate < 80%
llm-eval run --suite evals/my_suite.py --threshold 0.8

# Use a deterministic scorer (no LLM judge calls)
llm-eval run --suite evals/my_suite.py --scorer exact

# Save results to JSONL
llm-eval run --suite evals/my_suite.py --out .evals/runs.jsonl

# Print JSON instead of a table
llm-eval run --suite evals/my_suite.py --json
```

A suite file just needs a `cases` list:

```python
# evals/my_suite.py
from llm_eval import EvalCase

suite_id = "math-qa"   # optional; defaults to filename
cases = [
    EvalCase(id="q1", input="What is 2 + 2?", expected="4"),
    EvalCase(id="q2", input="What is 10 / 2?", expected="5"),
]
```

## Data model

```
EvalCase         — one test input (id, input, expected, metadata)
EvalResult       — one scored output (score, actual, reasoning, latency_ms,
                   tokens_in, tokens_out, judge_tokens_in, judge_tokens_out)
EvalSuiteResult  — a full run (suite_id, model, results, run_id, timestamp,
                   pass_rate, total)
```

## Development

```bash
make install    # create venv + install deps
make verify     # secrets scan + lint + typecheck + tests with coverage
make test       # pytest only
make typecheck  # mypy --strict
```

## Backlog

| Task | Status |
|------|--------|
| TASK-001: ExactMatchScorer, BLEUScorer, ROUGELScorer | Done |
| TASK-002: Async batch evaluation | Backlog |
| TASK-003: SQLite persistence | Backlog |
| TASK-004: CLI entrypoint | Done |
