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
