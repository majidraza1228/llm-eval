from __future__ import annotations

import math
from collections import Counter
from typing import Protocol

from .exceptions import ScorerError
from .models import EvalCase, EvalResult, EvalScore


class Scorer(Protocol):
    def score(self, case: EvalCase, actual: str) -> EvalResult: ...


class ExactMatchScorer:
    def score(self, case: EvalCase, actual: str) -> EvalResult:
        if case.expected is None:
            raise ScorerError(f"case {case.id}: expected is required for ExactMatchScorer")
        passed = actual.strip().lower() == case.expected.strip().lower()
        return EvalResult(
            case_id=case.id,
            score=EvalScore.PASS if passed else EvalScore.FAIL,
            actual=actual,
        )


class BLEUScorer:
    def __init__(self, threshold: float = 0.5) -> None:
        self.threshold = threshold

    def score(self, case: EvalCase, actual: str) -> EvalResult:
        if case.expected is None:
            raise ScorerError(f"case {case.id}: expected is required for BLEUScorer")
        bleu = _bleu(case.expected, actual)
        return EvalResult(
            case_id=case.id,
            score=EvalScore.PASS if bleu >= self.threshold else EvalScore.FAIL,
            actual=actual,
            reasoning=f"BLEU={bleu:.4f}",
        )


class ROUGELScorer:
    def __init__(self, threshold: float = 0.5) -> None:
        self.threshold = threshold

    def score(self, case: EvalCase, actual: str) -> EvalResult:
        if case.expected is None:
            raise ScorerError(f"case {case.id}: expected is required for ROUGELScorer")
        rouge_l = _rouge_l(case.expected, actual)
        return EvalResult(
            case_id=case.id,
            score=EvalScore.PASS if rouge_l >= self.threshold else EvalScore.FAIL,
            actual=actual,
            reasoning=f"ROUGE-L={rouge_l:.4f}",
        )


def _tokenize(text: str) -> list[str]:
    return text.lower().split()


def _ngrams(tokens: list[str], n: int) -> Counter[tuple[str, ...]]:
    return Counter(tuple(tokens[i : i + n]) for i in range(len(tokens) - n + 1))


def _bleu(reference: str, hypothesis: str) -> float:
    ref_tokens = _tokenize(reference)
    hyp_tokens = _tokenize(hypothesis)
    if not ref_tokens or not hyp_tokens:
        return 0.0
    if len(hyp_tokens) >= len(ref_tokens):
        bp = 1.0
    else:
        bp = math.exp(1 - len(ref_tokens) / len(hyp_tokens))
    max_n = min(4, len(ref_tokens), len(hyp_tokens))
    log_avg = 0.0
    for n in range(1, max_n + 1):
        ref_ng = _ngrams(ref_tokens, n)
        hyp_ng = _ngrams(hyp_tokens, n)
        clipped = sum(min(count, ref_ng[ng]) for ng, count in hyp_ng.items())
        total = sum(hyp_ng.values())
        if total == 0 or clipped == 0:
            return 0.0
        log_avg += math.log(clipped / total)
    return bp * math.exp(log_avg / max_n)


def _lcs_length(a: list[str], b: list[str]) -> int:
    m, n = len(a), len(b)
    dp = [[0] * (n + 1) for _ in range(m + 1)]
    for i in range(1, m + 1):
        for j in range(1, n + 1):
            if a[i - 1] == b[j - 1]:
                dp[i][j] = dp[i - 1][j - 1] + 1
            else:
                dp[i][j] = max(dp[i - 1][j], dp[i][j - 1])
    return dp[m][n]


def _rouge_l(reference: str, hypothesis: str) -> float:
    ref_tokens = _tokenize(reference)
    hyp_tokens = _tokenize(hypothesis)
    if not ref_tokens or not hyp_tokens:
        return 0.0
    lcs = _lcs_length(ref_tokens, hyp_tokens)
    precision = lcs / len(hyp_tokens)
    recall = lcs / len(ref_tokens)
    if precision + recall == 0.0:
        return 0.0
    return 2 * precision * recall / (precision + recall)
