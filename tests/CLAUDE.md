# tests/: testing rules

Loaded when Claude works in `tests/`. Root `CLAUDE.md` still applies.

- Test through the Python API, not via HTTP. Use `unittest.mock.MagicMock` / `patch` to stub
  `Anthropic` client calls; never make real network calls in tests.
- Name acceptance tests with the spec's AC id: `def test_ac3_judge_scores_exact_match`.
  The reviewer and CI trace ACs by these names.
- Deterministic only: no `time.sleep`, no real network, no shared mutable state between tests.
  Each test constructs its own objects in `beforeEach`-style setup or directly.
- Assert exact shapes (`==` on fields), not just `in` or `is not None`.
- Never use `@pytest.mark.skip`, `@pytest.mark.xfail`, `@pytest.mark.skipif`, or `unittest.skip`;
  the guard hook blocks them.
- All test helpers / fixtures go in `conftest.py`. Shared mock builders live there too.
