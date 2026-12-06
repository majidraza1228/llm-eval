---
id: TASK-001
title: Add BLEU, ROUGE-L, and exact-match scorers
status: ready
owner: majidraza1228
---

# TASK-001: Add BLEU, ROUGE-L, and exact-match scorers

## Problem
The only scoring mode today is LLM-as-judge, which costs money and latency. For many evals
(translation quality, summarisation overlap, factual lookup) deterministic string-similarity
scorers are faster, cheaper, and more reproducible. Teams running large test suites cannot afford
to judge every case with an LLM.

## Scope
- In: `ExactMatchScorer`, `BLEUScorer`, `ROUGELScorer` as standalone classes; `EvalRunner` grows a
  `scorer` parameter so callers can swap the scoring strategy; each scorer returns an `EvalResult`.
- Out: semantic / embedding-based similarity, multi-reference BLEU (only single-reference),
  ROUGE-1/ROUGE-2 variants, any UI or CLI changes, persistence of results.

## Acceptance criteria
- [ ] AC1: Given `EvalCase(id="c1", input=…, expected="hello world")` and `actual="hello world"`,
  `ExactMatchScorer().score(case, actual).score` is `EvalScore.PASS`.
- [ ] AC2: Given `actual="hello earth"`, `ExactMatchScorer().score(case, actual).score` is
  `EvalScore.FAIL` (case-insensitive strip match; "hello world" ≠ "hello earth").
- [ ] AC3: `BLEUScorer().score(case, actual).score` is `EvalScore.PASS` when BLEU ≥ 0.5 and
  `EvalScore.FAIL` when BLEU < 0.5; `result.reasoning` contains the numeric score.
- [ ] AC4: `ROUGELScorer().score(case, actual).score` is `EvalScore.PASS` when ROUGE-L F1 ≥ 0.5
  and `EvalScore.FAIL` otherwise; `result.reasoning` contains the numeric score.
- [ ] AC5: `EvalRunner(scorer=ExactMatchScorer())` calls `scorer.score()` instead of `LLMJudge`;
  `mock_client.messages.create` is **not** called (no LLM traffic).
- [ ] AC6: Scorer classes raise `ScorerError` (not `ValueError`) when `case.expected` is `None`.
- [ ] AC7: Existing `EvalRunner.run()` (LLM judge) and `run_exact_match()` behaviour is unchanged
  (backward compatibility).

## API / interface changes
New in `src/llm_eval/scorers.py`:
```python
class Scorer(Protocol):
    def score(self, case: EvalCase, actual: str) -> EvalResult: ...

class ExactMatchScorer:
    def score(self, case: EvalCase, actual: str) -> EvalResult: ...

class BLEUScorer:
    threshold: float  # default 0.5
    def score(self, case: EvalCase, actual: str) -> EvalResult: ...

class ROUGELScorer:
    threshold: float  # default 0.5
    def score(self, case: EvalCase, actual: str) -> EvalResult: ...
```

`EvalRunner.__init__` gains `scorer: Scorer | None = None`; when set, `run()` calls `scorer.score()`
instead of `self._judge.judge()`.

New exception `ScorerError` added to `src/llm_eval/exceptions.py`.

No breaking changes: existing callers that don't pass `scorer` see identical behaviour.

## Non-functional
- No new runtime dependencies: implement BLEU and ROUGE-L from scratch using stdlib only
  (avoid `nltk`/`rouge_score` bloat for now). Single-reference, standard tokenisation.
- `mypy --strict` must pass on all new code.
- Coverage must stay ≥ 80% (currently 99%).

## Design
_Filled in by the `planner` agent._

## Implementation plan
_Filled in by the `planner` agent._

## Review notes
_Filled in by the `reviewer` agent._
