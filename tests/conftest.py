from unittest.mock import MagicMock

import anthropic
import pytest

from llm_eval.judge import LLMJudge
from llm_eval.runner import EvalRunner


def _make_text_message(text: str) -> anthropic.types.Message:
    block = MagicMock(spec=anthropic.types.TextBlock)
    block.text = text
    msg = MagicMock(spec=anthropic.types.Message)
    msg.content = [block]
    return msg


@pytest.fixture()
def mock_client() -> MagicMock:
    client = MagicMock(spec=anthropic.Anthropic)
    client.messages = MagicMock()
    return client


@pytest.fixture()
def judge(mock_client: MagicMock) -> LLMJudge:
    return LLMJudge(client=mock_client)


@pytest.fixture()
def runner(mock_client: MagicMock) -> EvalRunner:
    return EvalRunner(client=mock_client)


def make_judge_response(verdict: str, reasoning: str = "looks good") -> anthropic.types.Message:
    return _make_text_message(f"VERDICT: {verdict}\nREASONING: {reasoning}")


def make_model_response(text: str) -> anthropic.types.Message:
    return _make_text_message(text)
