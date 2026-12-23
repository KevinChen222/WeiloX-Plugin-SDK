"""Summarize a local v1 host report. No device access or log uploads."""
import argparse
import json
from pathlib import Path
import re
import sys

STATUSES = ("passed", "failed", "blocked", "skipped", "cancelled", "unverified")
IDS = ("requestId", "runId", "pluginId")
METRICS = ("durationMs", "httpRequestCount", "retryCount", "entityCount", "httpStatus",
           "logWindowStartMs", "logWindowEndMs")
IDENTIFIER = re.compile(r"[a-zA-Z0-9_.-]{1,128}")


def parse(text):
    # adb shell content call returns an Android Bundle, exec-out read may be plain JSON.
    text = text.lstrip("\ufeff \r\n")
    if text.startswith("{"):
        data = json.loads(text)
    else:
        marker = re.search(r"[\[{,]\s*json=", text)
        if not marker:
            raise ValueError("Missing json field")
        data, _ = json.JSONDecoder().raw_decode(text[marker.end():].lstrip())
    if not isinstance(data, dict) or data.get("ok", True) is not True:
        raise ValueError("Tool failed")
    return data.get("report", data)


def safe_fields(record, names):
    result = {}
    for key in names:
        value = record.get(key)
        if isinstance(value, str) and IDENTIFIER.fullmatch(value):
            result[key] = value
    for key in METRICS:
        value = record.get(key)
        if type(value) is int and value >= 0:
            result[key] = value
    return result


def summarize(report, plan=None, request=None):
    if not isinstance(report, dict) or report.get("protocolVersion", 1) != 1:
        raise ValueError("Unsupported report")
    clean = safe_fields(report, (*IDS, "pluginVersion", "hostVersion", "contentSha256", "status"))
    if not all(k in clean for k in (*IDS, "status")):
        raise ValueError("No usable run identity")
    if request is not None and clean["requestId"] != request:
        raise ValueError("Unexpected request")
    if type(report.get("startedAtEpochMs")) is not int:
        raise ValueError("Missing start time")
    clean["startedAtEpochMs"] = report["startedAtEpochMs"]
    clean["protocolVersion"] = 1
    manifest = Path(__file__).resolve().parents[2] / "sdk-manifest.json"
    if manifest.exists():
        meta = json.loads(manifest.read_text(encoding="utf8"))
        clean["sdkVersion"] = meta.get("sdkVersion", meta.get("version"))
    clean["reportTool"] = 1
    counts = dict.fromkeys(STATUSES, 0)
    rows, seen = [], set()
    for step in report.get("steps", []):
        if any(step.get(k) != report[k] for k in IDS):
            raise ValueError("Mixed run")
        row = safe_fields(step, ("stepId", "caseId", "layer", "status", "failedStage",
                                 "rootCauseCategory", "hookName"))
        if "stepId" not in row or row["stepId"] in seen or "caseId" not in row:
            raise ValueError("Missing or duplicate step")
        seen.add(row["stepId"])
        if row.get("status") not in counts or row.get("layer") not in ("contract", "runtime", "integration"):
            row["status"] = "unverified"
        if isinstance(step.get("cacheHit"), bool):
            row["cacheHit"] = step["cacheHit"]
        # Never reprint arbitrary plugin text, opaque references, URLs or query values.
        for key in ("expected", "actual"):
            if re.fullmatch(r"true|false|\d{1,9}|passed|failed", str(step.get(key))):
                row[key] = step[key]
        checks = []
        for check in step.get("contractChecks", []):
            checks.append({**safe_fields(check, ("checkId",)), "passed": check.get("passed") is True})
        if checks:
            row["checks"] = checks
            if row["status"] == "passed" and not all(c["passed"] for c in checks):
                row["status"] = "unverified"
        counts[row["status"]] += 1
        rows.append(row)
    total = report.get("totalSteps", len(rows))
    if type(total) is not int or total < len(rows):
        raise ValueError("Inconsistent total")
    counts["unverified"] += max(1, total) - len(rows)
    inconsistent = any(report.get(key + "Steps", n) != n for key, n in counts.items())
    if plan is not None:
        expected = [(step["stepId"], step["caseId"]) for step in plan["steps"]]
        observed = [(row["stepId"], row["caseId"]) for row in rows]
        if plan["pluginId"] != clean["pluginId"] or expected != observed:
            raise ValueError("Plan mismatch")
        for step, row in zip(plan["steps"], rows):
            # Keep only numeric evidence for the public template assertions.
            for assertion in step.get("assertions", []):
                value = assertion["expected"]
                if (assertion["field"] == "entityCount" and re.fullmatch(r"\d{1,9}", value)
                        and assertion.get("operator", "eq") in ("eq", "gte", "lte", "neq")):
                    row.setdefault("entityCountAssertions", []).append({
                        "operator": assertion.get("operator", "eq"), "expected": int(value)
                    })
    clean["completePass"] = bool(total and counts["passed"] == total and clean["status"] == "succeeded"
                                 and not report.get("circuitBroken") and not inconsistent)
    clean["steps"], clean["counts"] = rows, counts
    return clean


def markdown(data):
    yield f"# {data['pluginId']} · {data['requestId']} · {data['runId']}"
    yield "All passed" if data["completePass"] else "Incomplete or failed"
    yield " · ".join(f"{k} {v}" for k, v in data["counts"].items())
    yield "| Step | Case | Layer | Status | ms | HTTP count | Cause |"
    yield "|---|---|---|---|---|---|---|"
    for row in data["steps"]:
        yield "| " + " | ".join(str(row.get(k, "—")) for k in
                               ("stepId", "caseId", "layer", "status", "durationMs",
                                "httpRequestCount", "rootCauseCategory")) + " |"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("output", type=Path, help="new directory outside published files")
    parser.add_argument("--step", help="limit console output to a single step")
    parser.add_argument("--plan", type=Path, help="require this plugin and ordered steps")
    parser.add_argument("--request", help="require this original request ID")
    args = parser.parse_args()
    try:
        plan = json.loads(args.plan.read_text(encoding="utf-8-sig")) if args.plan else None
        data = summarize(parse(args.input.read_text(encoding="utf-8-sig")), plan, args.request)
        args.output.mkdir(parents=True, exist_ok=False, mode=0o700)
        (args.output / "report.json").write_text(json.dumps(data, indent=2) + "\n", encoding="utf8")
        lines = list(markdown(data))
        (args.output / "report.md").write_text("\n".join(lines) + "\n", encoding="utf8")
        print(lines[1], lines[2])
        if args.step:
            print(next((line for line in lines if line.startswith(f"| {args.step} |")), "Unknown step"))
        return 0 if data["completePass"] else 1
    except (OSError, ValueError, TypeError, KeyError, AttributeError):
        print("Unverified. Check v1 JSON, original request/result and a new output directory.", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
