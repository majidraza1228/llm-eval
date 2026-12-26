from unittest.mock import MagicMock

import pytest

from llm_eval.exceptions import JudgeError
from llm_eval.judge import LLMJudge
from llm_eval.models import EvalCase, EvalScore

from .conftest import _make_text_message, make_judge_response


def test_judge_pass_verdict(judge: LLMJudge, mock_client: MagicMock) -> None:
    mock_client.messages.create.return_value = make_judge_response("PASS", "correct answer")
    case = EvalCase(id="c1", input="2+2?", expected="4")
    result = judge.judge(case, "4")
    assert result.score == EvalScore.PASS
    assert result.case_id == "c1"
    assert result.reasoning == "correct answer"
    assert result.judge_tokens_in == 100
    assert result.judge_tokens_out == 20


def test_judge_fail_verdict(judge: LLMJudge, mock_client: MagicMock) -> None:
    mock_client.messages.create.return_value = make_judge_response("FAIL", "wrong")
    case = EvalCase(id="c2", input="2+2?", expected="4")
    result = judge.judge(case, "5")
    assert result.score == EvalScore.FAIL


def test_judge_no_tool_block_raises(judge: LLMJudge, mock_client: MagicMock) -> None:
    mock_client.messages.create.return_value = _make_text_message("some text")
    case = EvalCase(id="c3", input="2+2?")
    with pytest.raises(JudgeError, match="no tool_use block"):
        judge.judge(case, "4")


def test_judge_invalid_verdict_raises(judge: LLMJudge, mock_client: MagicMock) -> None:
    mock_client.messages.create.return_value = make_judge_response("MAYBE")
    case = EvalCase(id="c4", input="2+2?")
    with pytest.raises(JudgeError):
        judge.judge(case, "4")
