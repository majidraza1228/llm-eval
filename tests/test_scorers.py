import pytest

from llm_eval.exceptions import ScorerError
from llm_eval.models import EvalCase, EvalScore
from llm_eval.scorers import BLEUScorer, ExactMatchScorer, ROUGELScorer

# --- ExactMatchScorer ---

def test_exact_match_pass() -> None:  # AC1
    case = EvalCase(id="c1", input="q", expected="hello world")
    result = ExactMatchScorer().score(case, "hello world")
    assert result.score == EvalScore.PASS


def test_exact_match_fail() -> None:  # AC2
    case = EvalCase(id="c2", input="q", expected="hello world")
    result = ExactMatchScorer().score(case, "hello earth")
    assert result.score == EvalScore.FAIL


def test_exact_match_case_insensitive() -> None:
    case = EvalCase(id="c3", input="q", expected="Hello World")
    result = ExactMatchScorer().score(case, "hello world")
    assert result.score == EvalScore.PASS


def test_exact_match_strips_whitespace() -> None:
    case = EvalCase(id="c4", input="q", expected="  hello  ")
    result = ExactMatchScorer().score(case, "hello")
    assert result.score == EvalScore.PASS


def test_exact_match_no_expected_raises() -> None:  # AC6
    case = EvalCase(id="c5", input="q")
    with pytest.raises(ScorerError):
        ExactMatchScorer().score(case, "anything")


# --- BLEUScorer ---

def test_bleu_pass_identical() -> None:  # AC3 pass
    case = EvalCase(id="c6", input="q", expected="hello world foo bar")
    result = BLEUScorer().score(case, "hello world foo bar")
    assert result.score == EvalScore.PASS
    assert result.reasoning is not None
    assert "BLEU=" in result.reasoning


def test_bleu_fail_no_overlap() -> None:  # AC3 fail
    case = EvalCase(id="c7", input="q", expected="hello world")
    result = BLEUScorer().score(case, "completely different output here")
    assert result.score == EvalScore.FAIL
    assert result.reasoning is not None


def test_bleu_custom_threshold() -> None:
    case = EvalCase(id="c8", input="q", expected="hello world foo bar")
    result = BLEUScorer(threshold=0.0).score(case, "hello")
    assert result.score == EvalScore.PASS


def test_bleu_no_expected_raises() -> None:  # AC6
    case = EvalCase(id="c9", input="q")
    with pytest.raises(ScorerError):
        BLEUScorer().score(case, "anything")


# --- ROUGELScorer ---

def test_rouge_l_pass_identical() -> None:  # AC4 pass
    case = EvalCase(id="c10", input="q", expected="hello world")
    result = ROUGELScorer().score(case, "hello world")
    assert result.score == EvalScore.PASS
    assert result.reasoning is not None
    assert "ROUGE-L=" in result.reasoning


def test_rouge_l_fail_no_overlap() -> None:  # AC4 fail
    case = EvalCase(id="c11", input="q", expected="hello world")
    result = ROUGELScorer().score(case, "completely different output")
    assert result.score == EvalScore.FAIL


def test_rouge_l_custom_threshold() -> None:
    case = EvalCase(id="c12", input="q", expected="hello world")
    result = ROUGELScorer(threshold=0.0).score(case, "hello xyz")
    assert result.score == EvalScore.PASS


def test_rouge_l_no_expected_raises() -> None:  # AC6
    case = EvalCase(id="c13", input="q")
    with pytest.raises(ScorerError):
        ROUGELScorer().score(case, "anything")


def test_rouge_l_reasoning_contains_score() -> None:
    case = EvalCase(id="c14", input="q", expected="hello world")
    result = ROUGELScorer().score(case, "hello world")
    assert result.reasoning is not None
    assert float(result.reasoning.split("=")[1]) == pytest.approx(1.0)
