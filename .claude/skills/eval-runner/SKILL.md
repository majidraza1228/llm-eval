---
name: eval-runner
description: Run an eval suite safely: load cases from a JSON/YAML file, call the model, score with the LLM judge, and write results. Use for any ticket that adds or changes how eval suites are executed or scored.
allowed-tools: Read, Grep, Glob, Edit, Write, Bash(make verify), Bash(pytest -q:*), Bash(git diff:*)
---

# Eval runner

The framework currently evaluates cases one at a time (`EvalRunner.run`). For any ticket that
changes how suites are executed (batching, async, scoring modes, output formats), follow this
procedure.

Rules:
- Suite definitions live in `evals/` as JSON or YAML files; never hardcode cases in `src/`.
- The `EvalRunner` and `LLMJudge` interfaces stay the contract. Any new execution strategy must
  produce the same `EvalSuiteResult` shape.
- Always inject the `Anthropic` client; never construct it inside `src/`.
- If adding a new scorer (not LLM-as-judge), add it in `src/llm_eval/scorers.py` and register it
  in `runner.py`. Do not modify `judge.py`.

Steps:
1. Read the spec's Design section; confirm which methods and result shapes change.
2. Update or add scorer/runner code in `src/llm_eval/`.
3. Add tests that mock `Anthropic` client calls and verify the `EvalSuiteResult` shape.
4. Run `make verify`. Report: files changed, test names added, pass rate on the sample suite.
