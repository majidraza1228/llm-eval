from __future__ import annotations

import argparse
import importlib.util
import sys
import types
from pathlib import Path

from .models import EvalCase, EvalSuiteResult
from .runner import EvalRunner
from .scorers import BLEUScorer, ExactMatchScorer, ROUGELScorer, Scorer

_SCORERS: dict[str, Scorer] = {
    "exact": ExactMatchScorer(),
    "bleu": BLEUScorer(),
    "rouge": ROUGELScorer(),
}


def _load_suite(path: Path) -> tuple[str, list[EvalCase]]:
    spec = importlib.util.spec_from_file_location("_suite", path)
    if spec is None or spec.loader is None:
        raise SystemExit(f"cannot load suite: {path}")
    module = types.ModuleType("_suite")
    spec.loader.exec_module(module)
    cases = getattr(module, "cases", None)
    if not isinstance(cases, list):
        raise SystemExit(f"suite must define 'cases: list[EvalCase]': {path}")
    suite_id: str = getattr(module, "suite_id", path.stem)
    return suite_id, cases


def _print_results(suite: EvalSuiteResult) -> None:
    print(f"Suite:  {suite.suite_id}")
    print(f"Run:    {suite.run_id}")
    print(f"Model:  {suite.model}")
    print()
    for r in suite.results:
        mark = "✓" if r.score == "pass" else "✗"
        note = f"  — {r.reasoning}" if r.reasoning else ""
        print(f"  {mark}  {r.case_id}  {r.score.upper()}  {r.actual!r}{note}")
    print()
    passed = sum(1 for r in suite.results if r.score == "pass")
    print(f"Pass rate: {passed}/{suite.total} ({suite.pass_rate:.1%})")


def run_cmd(args: argparse.Namespace) -> int:
    suite_path = Path(args.suite)
    if not suite_path.exists():
        print(f"error: suite file not found: {suite_path}", file=sys.stderr)
        return 1

    suite_id, cases = _load_suite(suite_path)
    scorer: Scorer | None = _SCORERS.get(args.scorer) if args.scorer else None
    runner = EvalRunner(model=args.model, scorer=scorer)
    suite = runner.run(suite_id, cases)

    if args.out:
        out_path = Path(args.out)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        with out_path.open("a") as f:
            f.write(suite.model_dump_json() + "\n")
        print(f"Results written to {out_path}")

    if args.json:
        print(suite.model_dump_json(indent=2))
    else:
        _print_results(suite)

    return 0 if suite.pass_rate >= args.threshold else 1


def main() -> None:
    parser = argparse.ArgumentParser(prog="llm-eval", description="Run LLM eval suites")
    sub = parser.add_subparsers(dest="command")

    run = sub.add_parser("run", help="Run an eval suite")
    run.add_argument("--suite", required=True, help="Path to a Python suite file")
    run.add_argument(
        "--scorer",
        choices=list(_SCORERS),
        default=None,
        help="Deterministic scorer (default: LLM judge)",
    )
    run.add_argument("--model", default="claude-sonnet-4-6", help="Product model to evaluate")
    run.add_argument("--out", default=None, help="Append results to this JSONL file")
    run.add_argument("--json", action="store_true", help="Print results as JSON")
    run.add_argument(
        "--threshold",
        type=float,
        default=0.0,
        help="Minimum pass rate to exit 0 (default: 0.0)",
    )

    args = parser.parse_args()
    if args.command == "run":
        sys.exit(run_cmd(args))
    else:
        parser.print_help()
        sys.exit(1)
