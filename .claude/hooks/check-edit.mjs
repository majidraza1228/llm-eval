#!/usr/bin/env node
// PostToolUse gate: after every edit to a Python file in src/ or tests/, run ruff and mypy.
// Failures are fed straight back to Claude, so it fixes them in the same turn.
import { spawnSync } from "node:child_process";
import { block, log, projectDir, readPayload, rel } from "./lib.mjs";

const payload = await readPayload();
const path = rel(payload.tool_input?.file_path ?? "");

if (!/^(src|tests)\/.*\.py$/.test(path)) process.exit(0);

const run = (cmd, args) =>
  spawnSync(cmd, args, { cwd: projectDir, encoding: "utf8", shell: process.platform === "win32" });

const problems = [];
const lint = run(".venv/bin/ruff", ["check", path]);
if (lint.status !== 0) problems.push(`ruff failed for ${path}:\n${lint.stdout}${lint.stderr}`);

const mypy = run(".venv/bin/mypy", ["src", "tests", "--no-error-summary"]);
if (mypy.status !== 0) problems.push(`mypy errors:\n${mypy.stdout}${mypy.stderr}`);

if (problems.length > 0) {
  block("check-edit", `Verification failed after editing ${path}. Fix before continuing.\n\n${problems.join("\n\n").slice(0, 6000)}`, { path });
}
log("check-edit", "pass", { path });
process.exit(0);
