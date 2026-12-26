from __future__ import annotations

import uuid
from datetime import UTC, datetime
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
    tokens_in: int | None = None
    tokens_out: int | None = None
    judge_tokens_in: int | None = None
    judge_tokens_out: int | None = None


class EvalSuiteResult(BaseModel):
    suite_id: str
    model: str
    results: list[EvalResult]
    run_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    timestamp: datetime = Field(default_factory=lambda: datetime.now(UTC))

    @property
    def pass_rate(self) -> float:
        if not self.results:
            return 0.0
        passed = sum(1 for r in self.results if r.score == EvalScore.PASS)
        return passed / len(self.results)

    @property
    def total(self) -> int:
        return len(self.results)
