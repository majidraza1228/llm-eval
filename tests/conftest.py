from typing import Any
from unittest.mock import MagicMock

import anthropic
import pytest

from llm_eval.judge import LLMJudge
from llm_eval.runner import EvalRunner
from llm_eval.scorers import ExactMatchScorer


def _make_text_message(
    text: str, tokens_in: int = 50, tokens_out: int = 10
) -> anthropic.types.Message:
    block = MagicMock(spec=anthropic.types.TextBlock)
    block.text = text

    usage = MagicMock(spec=anthropic.types.Usage)
    usage.input_tokens = tokens_in
    usage.output_tokens = tokens_out

    msg = MagicMock(spec=anthropic.types.Message)
    msg.content = [block]
    msg.usage = usage
    return msg


def _make_tool_use_message(
    tool_input: dict[str, Any],
    tokens_in: int = 100,
    tokens_out: int = 20,
) -> anthropic.types.Message:
    block = MagicMock(spec=anthropic.types.ToolUseBlock)
    block.input = tool_input

    usage = MagicMock(spec=anthropic.types.Usage)
    usage.input_tokens = tokens_in
    usage.output_tokens = tokens_out

    msg = MagicMock(spec=anthropic.types.Message)
    msg.content = [block]
    msg.usage = usage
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


@pytest.fixture()
def runner_with_scorer(mock_client: MagicMock) -> EvalRunner:
    return EvalRunner(client=mock_client, scorer=ExactMatchScorer())


def make_judge_response(verdict: str, reasoning: str = "looks good") -> anthropic.types.Message:
    return _make_tool_use_message({"verdict": verdict, "reasoning": reasoning})


def make_model_response(text: str) -> anthropic.types.Message:
    return _make_text_message(text)
