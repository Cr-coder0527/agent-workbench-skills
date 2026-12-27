#!/usr/bin/env python3
"""Conservatively extract counts from local test output; never run commands."""
import argparse
import json
import re
from pathlib import Path

COUNTS = ("passed", "failed", "errors", "skipped", "ignored",
          "filtered_out", "xfailed", "xpassed", "deselected")
ANSI = re.compile(r"\x1b\[[0-?]*[ -/]*[@-~]")
RUST = re.compile(r"^test result: (ok|FAILED)\. (\d+) passed; (\d+) failed; "
                  r"(\d+) ignored; \d+ measured; (\d+) filtered out;")
PYTEST = re.compile(r"^(?:=+\s+)?(.+?)\s+in\s+\d+(?:\.\d+)?s(?:\s+=+)?$")
PYTEST_PART = re.compile(r"(\d+) (passed|failed|errors?|skipped|xfailed|xpassed|deselected|warnings?)")
UNITTEST_RUN = re.compile(r"^Ran (\d+) tests? in \d+(?:\.\d+)?s$")
UNITTEST_END = re.compile(r"^(OK|FAILED)(?: \(([^)]*)\))?$")


def empty_counts():
    return dict.fromkeys(COUNTS, 0)


def analyze(log, exit_code=None):
    counts = empty_counts()
    summaries = []
    pending_run = None
    remarks = []
    for raw in log.splitlines():
        line = ANSI.sub("", raw).strip()
        rust = RUST.match(line)
        if rust:
            state, passed, failed, ignored, filtered = rust.groups()
            record = empty_counts()
            record.update(passed=int(passed), failed=int(failed),
                          ignored=int(ignored), filtered_out=int(filtered))
            if (state == "ok") != (record["failed"] == 0):
                remarks.append("Rust status disagrees with its counts")
            summaries.append(("rust", record))
            continue
        run = UNITTEST_RUN.fullmatch(line)
        if run:
            if pending_run is not None:
                remarks.append("unittest run missing terminal status")
            pending_run = int(run.group(1))
            continue
        end = UNITTEST_END.fullmatch(line)
        if pending_run is not None and end:
            state, details = end.groups()
            record = empty_counts()
            aliases = {"failures": "failed", "errors": "errors",
                       "skipped": "skipped", "expected failures": "xfailed",
                       "unexpected successes": "xpassed"}
            valid = True
            if details:
                for part in details.split(", "):
                    match = re.fullmatch(r"([a-z ]+)=(\d+)", part)
                    if not match or match.group(1) not in aliases:
                        valid = False
                        break
                    record[aliases[match.group(1)]] = int(match.group(2))
            remaining = pending_run - sum(record.values())
            if valid and remaining >= 0:
                record["passed"] = remaining
                if (state == "OK") != (record["failed"] + record["errors"] + record["xpassed"] == 0):
                    remarks.append("unittest status disagrees with its counts")
                summaries.append(("unittest", record))
            else:
                remarks.append("unittest counts invalid or unsupported")
            pending_run = None
            continue
        pytest = PYTEST.fullmatch(line)
        if pytest:
            body = pytest.group(1)
            record = empty_counts()
            valid = True
            recognized = False
            for part in body.split(", "):
                match = PYTEST_PART.fullmatch(part)
                if not match:
                    valid = False
                    break
                amount, kind = match.groups()
                if kind.startswith("warning"):
                    continue
                recognized = True
                record["errors" if kind == "error" else kind] = int(amount)
            if valid and recognized:
                summaries.append(("pytest", record))
    if pending_run is not None:
        remarks.append("unittest run missing terminal status")
    formats = sorted({fmt for fmt, _ in summaries})
    for _, record in summaries:
        for key in COUNTS:
            counts[key] += record[key]
    if len(formats) > 1:
        remarks.append("mixed summary formats; possible duplicate counts")
    if formats and formats != ["rust"] and len(summaries) > 1:
        remarks.append("multiple non-Rust summaries; possible duplicate counts")
    if not summaries:
        remarks.append("no recognized terminal test summary")
    if exit_code is None:
        remarks.append("process exit code unavailable")
    if counts["failed"] or counts["errors"] or counts["xpassed"]:
        verdict = "failing"
    elif exit_code is not None and exit_code != 0:
        verdict = "not_verified"
        remarks.append("nonzero exit with no recognized test failure")
    elif remarks or not counts["passed"]:
        verdict = "not_verified"
        if not counts["passed"]:
            remarks.append("no passing tests observed")
    else:
        verdict = "passing"
    return {"verdict": verdict, "formats": formats, "summary_count": len(summaries),
            "counts": counts, "exit_code": exit_code, "remarks": remarks}


def compare(baseline, candidate):
    # Failure identities and environment comparability require human review.
    return {"baseline": baseline, "candidate": candidate,
            "count_deltas": {key: candidate["counts"][key] - baseline["counts"][key]
                             for key in COUNTS}
                            if baseline["summary_count"] and candidate["summary_count"]
                            and baseline["formats"] == candidate["formats"]
                            and not any("duplicate counts" in item
                                        for item in baseline["remarks"] + candidate["remarks"])
                            else None,
            "comparison_limit": "Counts do not establish matching failures or environment comparability."}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--baseline", type=Path)
    parser.add_argument("--candidate", type=Path, required=True)
    parser.add_argument("--baseline-exit", type=int)
    parser.add_argument("--candidate-exit", type=int)
    args = parser.parse_args()
    if args.baseline is None and args.baseline_exit is not None:
        parser.error("--baseline-exit requires --baseline")
    try:
        candidate = analyze(args.candidate.read_text(encoding="utf-8"), args.candidate_exit)
        result = candidate
        if args.baseline is not None:
            result = compare(analyze(args.baseline.read_text(encoding="utf-8"), args.baseline_exit),
                             candidate)
    except (OSError, UnicodeError) as exc:
        parser.error(f"could not read log: {exc}")
    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
