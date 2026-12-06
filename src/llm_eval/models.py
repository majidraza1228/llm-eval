from __future__ import annotations

from enum import StrEnum
from typing import Any

from pydantic import BaseModel, Field


class EvalScore(StrEnum):
    PASS = "pass"
    FAIL = "fail"
    SKIP = "skip"


class EvalCase(BaseModel):
    id: str
    input: str
    expected: str | None = None
    metadata: dict[str, Any] = Field(default_factory=dict)


class EvalResult(BaseModel):
    case_id: str
    score: EvalScore
    actual: str
    reasoning: str | None = None
    latency_ms: int | None = None


class EvalSuiteResult(BaseModel):
    suite_id: str
    model: str
    results: list[EvalResult]

    @property
    def pass_rate(self) -> float:
        if not self.results:
            return 0.0
        passed = sum(1 for r in self.results if r.score == EvalScore.PASS)
        return passed / len(self.results)

    @property
    def total(self) -> int:
        return len(self.results)
