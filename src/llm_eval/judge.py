from __future__ import annotations

import time

import anthropic
from anthropic.types import TextBlock

from .exceptions import JudgeError
from .models import EvalCase, EvalResult, EvalScore

_JUDGE_PROMPT = """\
You are a strict evaluator. Given the task input, expected answer (if provided), \
and the actual answer, decide whether the actual answer is correct.

Task input:
{input}

Expected answer:
{expected}

Actual answer:
{actual}

Reply with exactly one line in this format:
VERDICT: PASS|FAIL
REASONING: <one sentence>
"""


class LLMJudge:
    def __init__(
        self,
        model: str = "claude-haiku-4-5-20251001",
        client: anthropic.Anthropic | None = None,
    ) -> None:
        self.model = model
        self._client = client or anthropic.Anthropic()

    def judge(self, case: EvalCase, actual: str) -> EvalResult:
        prompt = _JUDGE_PROMPT.format(
            input=case.input,
            expected=case.expected or "(none provided)",
            actual=actual,
        )
        t0 = time.monotonic_ns()
        message = self._client.messages.create(
            model=self.model,
            max_tokens=256,
            messages=[{"role": "user", "content": prompt}],
        )
        latency_ms = (time.monotonic_ns() - t0) // 1_000_000
        raw = next((b.text for b in message.content if isinstance(b, TextBlock)), "")
        score, reasoning = self._parse(raw, case.id)
        return EvalResult(
            case_id=case.id,
            score=score,
            actual=actual,
            reasoning=reasoning,
            latency_ms=latency_ms,
        )

    def _parse(self, raw: str, case_id: str) -> tuple[EvalScore, str]:
        score = EvalScore.FAIL
        reasoning = ""
        for line in raw.splitlines():
            if line.startswith("VERDICT:"):
                verdict = line.split(":", 1)[1].strip().upper()
                if verdict == "PASS":
                    score = EvalScore.PASS
                elif verdict == "FAIL":
                    score = EvalScore.FAIL
                else:
                    raise JudgeError(f"case {case_id}: unrecognised verdict {verdict!r}")
            elif line.startswith("REASONING:"):
                reasoning = line.split(":", 1)[1].strip()
        return score, reasoning
