---
name: test-evidence-review
description: Review supplied CI or local test logs, distinguish passing and failing tests from unrun suites and infrastructure blockers, and compare baseline with candidate evidence for a software change.
license: MIT
---

# Test evidence review

Use this skill to determine what tests demonstrably ran, what remains unverified, and whether failure evidence predates a change.

## Workflow

1. Capture the exact command, revision, environment, exit code and log. An exit code is not a test count. Record unknown fields plainly and do not imply missing logs were inspected.
2. Prefer terminal test summaries over progress markers or incidental words like "passed". Keep separate suites separate. A green workflow does not prove every expected suite ran; skipped tests and filtered tests are not passing tests.
3. When baseline and candidate logs describe comparable commands and environments, compare observed outcomes. Identify matching failure names and messages before calling a failure pre-existing. Matching counts alone are insufficient.
4. Classify failures: asserted behavior, compilation/build, dependencies/environment, timeout, or insufficient evidence. If a command failed before test execution, state that the suite was not verified.
5. Recommend the smallest targeted rerun that can resolve uncertainty; never report planned runs as executed. Do not hide failures or alter a gate merely to make a report green.

## Optional parser

Run [scripts/review_logs.py](scripts/review_logs.py) against saved local logs when pytest, Rust libtest or Python unittest output is available:

```sh
python3 scripts/review_logs.py --baseline baseline.log --candidate candidate.log --baseline-exit 1 --candidate-exit 0
```

The helper extracts recognized terminal summary lines, tracks multiple Rust suites, and refuses to infer passes from no summary or an all-skipped/empty suite. It does not execute commands or diagnose root cause. When the source format is unsupported or a log is ambiguous, inspect it directly and preserve uncertainty. Input logs may contain sensitive paths or secrets; do not publish raw logs automatically.

## Report format

- Baseline and candidate: command, revision, environment, exact counts and exit.
- Failures: names/messages if available, pre-existing only when linked by evidence.
- Blocking conditions and omitted tests.
- Verdict: verified passing / failing / not verified, scoped to the observed command.
- Targeted next test or escalation.

Example: A baseline and candidate each show 1 failure, but no failure identity is known. Report both failing; do not assert the failure is pre-existing until comparable identities are established.
