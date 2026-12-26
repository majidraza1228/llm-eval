import argparse
import textwrap
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

from llm_eval.cli import _load_suite, run_cmd
from llm_eval.models import EvalSuiteResult


def _write_suite(tmp_path: Path, content: str) -> Path:
    p = tmp_path / "suite.py"
    p.write_text(textwrap.dedent(content))
    return p


def _empty_suite(suite_id: str = "suite") -> EvalSuiteResult:
    return EvalSuiteResult(suite_id=suite_id, model="claude-sonnet-4-6", results=[])


def _args(
    suite: str,
    scorer: str | None = None,
    threshold: float = 0.0,
) -> argparse.Namespace:
    return argparse.Namespace(
        suite=suite, scorer=scorer, model="claude-sonnet-4-6",
        out=None, json=False, threshold=threshold,
    )


def test_load_suite_returns_cases(tmp_path: Path) -> None:
    path = _write_suite(
        tmp_path,
        """
        from llm_eval import EvalCase
        cases = [EvalCase(id="c1", input="q", expected="a")]
        """,
    )
    suite_id, cases = _load_suite(path)
    assert suite_id == "suite"
    assert len(cases) == 1
    assert cases[0].id == "c1"


def test_load_suite_uses_suite_id_var(tmp_path: Path) -> None:
    path = _write_suite(
        tmp_path,
        """
        from llm_eval import EvalCase
        suite_id = "my-suite"
        cases = [EvalCase(id="c1", input="q", expected="a")]
        """,
    )
    suite_id, _ = _load_suite(path)
    assert suite_id == "my-suite"


def test_load_suite_missing_cases_raises(tmp_path: Path) -> None:
    path = _write_suite(tmp_path, "x = 1")
    with pytest.raises(SystemExit):
        _load_suite(path)


def test_run_cmd_exit_zero_on_pass(tmp_path: Path) -> None:
    suite_path = _write_suite(
        tmp_path,
        """
        from llm_eval import EvalCase
        cases = [EvalCase(id="c1", input="q", expected="a")]
        """,
    )
    mock_runner = MagicMock()
    mock_runner.run.return_value = _empty_suite()

    with patch("llm_eval.cli.EvalRunner", return_value=mock_runner):
        code = run_cmd(_args(str(suite_path)))

    assert code == 0


def test_run_cmd_exit_one_below_threshold(tmp_path: Path) -> None:
    suite_path = _write_suite(
        tmp_path,
        """
        from llm_eval import EvalCase
        cases = [EvalCase(id="c1", input="q", expected="a")]
        """,
    )
    mock_runner = MagicMock()
    mock_runner.run.return_value = _empty_suite()  # 0% pass rate

    with patch("llm_eval.cli.EvalRunner", return_value=mock_runner):
        code = run_cmd(_args(str(suite_path), threshold=0.9))

    assert code == 1


def test_run_cmd_missing_suite_returns_one(tmp_path: Path) -> None:
    code = run_cmd(_args(str(tmp_path / "nonexistent.py")))
    assert code == 1
