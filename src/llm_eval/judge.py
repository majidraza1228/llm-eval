from __future__ import annotations

import time
from typing import Any

import anthropic
from anthropic.types import ToolUseBlock

from .exceptions import JudgeError
from .models import EvalCase, EvalResult, EvalScore

_VERDICT_TOOL: Any = {
    "name": "submit_verdict",
    "description": "Submit a binary evaluation verdict with one-sentence reasoning.",
    "input_schema": {
        "type": "object",
        "properties": {
            "verdict": {"type": "string", "enum": ["PASS", "FAIL"]},
            "reasoning": {
                "type": "string",
                "description": "One sentence explaining the verdict.",
            },
        },
        "required": ["verdict", "reasoning"],
    },
}

_JUDGE_PROMPT = """\
You are a strict evaluator. Given the task input, expected answer (if provided), \
and the actual answer, decide whether the actual answer is correct.

Task input:
{input}

Expected answer:
{expected}

Actual answer:
{actual}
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
            tools=[_VERDICT_TOOL],
            tool_choice={"type": "tool", "name": "submit_verdict"},
            messages=[{"role": "user", "content": prompt}],
        )
        latency_ms = (time.monotonic_ns() - t0) // 1_000_000

        tool_block = next(
            (b for b in message.content if isinstance(b, ToolUseBlock)),
            None,
        )
        if tool_block is None:
            raise JudgeError(f"case {case.id}: no tool_use block in judge response")

        inp = tool_block.input
        raw_verdict = str(inp.get("verdict", ""))
        reasoning = str(inp.get("reasoning", ""))

        if raw_verdict not in ("PASS", "FAIL"):
            raise JudgeError(f"case {case.id}: unrecognised verdict {raw_verdict!r}")

        return EvalResult(
            case_id=case.id,
            score=EvalScore.PASS if raw_verdict == "PASS" else EvalScore.FAIL,
            actual=actual,
            reasoning=reasoning,
            latency_ms=latency_ms,
            judge_tokens_in=message.usage.input_tokens,
            judge_tokens_out=message.usage.output_tokens,
        )
