from datetime import datetime

from llm_eval.models import EvalCase, EvalResult, EvalScore, EvalSuiteResult


def test_pass_rate_empty_suite() -> None:
    suite = EvalSuiteResult(suite_id="s1", model="test", results=[])
    assert suite.pass_rate == 0.0


def test_pass_rate_all_pass() -> None:
    results = [
        EvalResult(case_id="c1", score=EvalScore.PASS, actual="ok"),
        EvalResult(case_id="c2", score=EvalScore.PASS, actual="ok"),
    ]
    suite = EvalSuiteResult(suite_id="s1", model="test", results=results)
    assert suite.pass_rate == 1.0


def test_pass_rate_mixed() -> None:
    results = [
        EvalResult(case_id="c1", score=EvalScore.PASS, actual="ok"),
        EvalResult(case_id="c2", score=EvalScore.FAIL, actual="wrong"),
    ]
    suite = EvalSuiteResult(suite_id="s1", model="test", results=results)
    assert suite.pass_rate == 0.5


def test_eval_case_defaults() -> None:
    case = EvalCase(id="c1", input="hello")
    assert case.expected is None
    assert case.metadata == {}


def test_suite_result_has_run_id() -> None:
    suite = EvalSuiteResult(suite_id="s1", model="test", results=[])
    assert isinstance(suite.run_id, str)
    assert len(suite.run_id) == 36  # UUID4 format


def test_suite_result_run_ids_are_unique() -> None:
    suite1 = EvalSuiteResult(suite_id="s1", model="test", results=[])
    suite2 = EvalSuiteResult(suite_id="s2", model="test", results=[])
    assert suite1.run_id != suite2.run_id


def test_suite_result_has_timestamp() -> None:
    suite = EvalSuiteResult(suite_id="s1", model="test", results=[])
    assert isinstance(suite.timestamp, datetime)
