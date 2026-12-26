from unittest.mock import MagicMock

from llm_eval.models import EvalCase, EvalScore
from llm_eval.runner import EvalRunner

from .conftest import make_judge_response, make_model_response


def test_runner_exact_match_pass(runner: EvalRunner, mock_client: MagicMock) -> None:
    mock_client.messages.create.return_value = make_model_response("4")
    cases = [EvalCase(id="c1", input="2+2?", expected="4")]
    suite = runner.run_exact_match("test-suite", cases)
    assert suite.results[0].score == EvalScore.PASS
    assert suite.pass_rate == 1.0
    assert suite.results[0].tokens_in == 50
    assert suite.results[0].tokens_out == 10


def test_runner_exact_match_fail(runner: EvalRunner, mock_client: MagicMock) -> None:
    mock_client.messages.create.return_value = make_model_response("5")
    cases = [EvalCase(id="c1", input="2+2?", expected="4")]
    suite = runner.run_exact_match("test-suite", cases)
    assert suite.results[0].score == EvalScore.FAIL


def test_runner_with_scorer_skips_judge(
    runner_with_scorer: EvalRunner, mock_client: MagicMock
) -> None:
    # AC5: scorer path calls model once only — no judge call
    mock_client.messages.create.return_value = make_model_response("4")
    cases = [EvalCase(id="c1", input="2+2?", expected="4")]
    suite = runner_with_scorer.run("test-suite", cases)
    assert suite.results[0].score == EvalScore.PASS
    assert mock_client.messages.create.call_count == 1  # model only, no judge


def test_runner_llm_judge(runner: EvalRunner, mock_client: MagicMock) -> None:
    mock_client.messages.create.side_effect = [
        make_model_response("Paris"),
        make_judge_response("PASS", "correct"),
    ]
    cases = [EvalCase(id="c1", input="Capital of France?", expected="Paris")]
    suite = runner.run("geo-suite", cases)
    assert suite.results[0].score == EvalScore.PASS
    assert mock_client.messages.create.call_count == 2
    assert suite.results[0].tokens_in == 50
    assert suite.results[0].tokens_out == 10
    assert suite.results[0].judge_tokens_in == 100
    assert suite.results[0].judge_tokens_out == 20
