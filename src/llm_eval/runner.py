from __future__ import annotations

import anthropic
from anthropic.types import TextBlock

from .judge import LLMJudge
from .models import EvalCase, EvalResult, EvalScore, EvalSuiteResult
from .scorers import Scorer


class EvalRunner:
    """Run a list of eval cases against a model and score them with an LLM judge or scorer."""

    def __init__(
        self,
        model: str = "claude-sonnet-4-6",
        judge: LLMJudge | None = None,
        client: anthropic.Anthropic | None = None,
        scorer: Scorer | None = None,
    ) -> None:
        self.model = model
        self._client = client or anthropic.Anthropic()
        self._judge = judge or LLMJudge(client=self._client)
        self._scorer = scorer

    def run(self, suite_id: str, cases: list[EvalCase]) -> EvalSuiteResult:
        results: list[EvalResult] = []
        for case in cases:
            actual, tokens_in, tokens_out = self._call_model(case.input)
            if self._scorer is not None:
                result = self._scorer.score(case, actual)
            else:
                result = self._judge.judge(case, actual)
            results.append(
                result.model_copy(update={"tokens_in": tokens_in, "tokens_out": tokens_out})
            )
        return EvalSuiteResult(suite_id=suite_id, model=self.model, results=results)

    def _call_model(self, prompt: str) -> tuple[str, int, int]:
        message = self._client.messages.create(
            model=self.model,
            max_tokens=1024,
            messages=[{"role": "user", "content": prompt}],
        )
        text = next((b.text for b in message.content if isinstance(b, TextBlock)), "")
        return text, message.usage.input_tokens, message.usage.output_tokens

    def run_exact_match(self, suite_id: str, cases: list[EvalCase]) -> EvalSuiteResult:
        """Score each case by exact string match against `case.expected` (no LLM judge call)."""
        results: list[EvalResult] = []
        for case in cases:
            actual, tokens_in, tokens_out = self._call_model(case.input)
            score = (
                EvalScore.PASS
                if case.expected is not None and actual.strip() == case.expected.strip()
                else EvalScore.FAIL
            )
            results.append(EvalResult(
                case_id=case.id,
                score=score,
                actual=actual,
                tokens_in=tokens_in,
                tokens_out=tokens_out,
            ))
        return EvalSuiteResult(suite_id=suite_id, model=self.model, results=results)
