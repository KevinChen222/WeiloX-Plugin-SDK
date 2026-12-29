"""Synthetic protocol fixtures. Never connect to a device."""
import json
from pathlib import Path
import shlex
import sys
import unittest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools/device"))
import plan
import report


def example(status="passed"):
    ids = dict(pluginId="example", runId="ptf_1", requestId="r1")
    return dict(**ids, status="succeeded", startedAtEpochMs=100, totalSteps=1,
                steps=[dict(**ids, stepId="query1", caseId="runtime.hook.search",
                            layer="runtime", status=status, durationMs=20, entityCount=1,
                            actual="Cookie: SECRET", sanitizedParams={"token": "SECRET"},
                            emittedEntityRefs=["SECRET"], contractChecks=[dict(
                                checkId="count", passed=True, actual="SECRET")])])


class HostProtocol(unittest.TestCase):
    def test_redaction(self):
        raw = json.dumps(dict(ok=True, report=example(), markdownSummary="SECRET"))
        for text in (raw, "Result: Bundle[{ok=true, json=" + raw + ", statusCode=200}]"):
            result = report.summarize(report.parse(text))
            self.assertTrue(result["completePass"])
            self.assertNotIn("SECRET", json.dumps(result) + str(list(report.markdown(result))))

    def test_not_success(self):
        for status in ("failed", "blocked", "skipped", "cancelled", "future"):
            self.assertFalse(report.summarize(example(status))["completePass"])
        for patches in (dict(steps=[]), dict(totalSteps=3), dict(status="running"),
                        dict(failedSteps=1), dict(circuitBroken=True)):
            self.assertFalse(report.summarize(example() | patches)["completePass"])
        failed_check = example()
        failed_check["steps"][0]["contractChecks"][0]["passed"] = False
        self.assertFalse(report.summarize(failed_check)["completePass"])

    def test_lost_or_wrong_receipt(self):
        for raw in ("", "offline", '{"ok":false}', '{"status":"confirmation_required"}'):
            with self.assertRaises(ValueError):
                report.summarize(report.parse(raw))
        mixed = example()
        mixed["steps"][0]["requestId"] = "another"
        with self.assertRaises(ValueError):
            report.summarize(mixed)

    def test_compare_receipt(self):
        fixture = dict(pluginId="example", steps=[dict(stepId="query1", caseId="runtime.hook.search",
                       assertions=[dict(field="entityCount", operator="gte", expected="1")])])
        data = report.summarize(example(), fixture, "r1")
        self.assertEqual(data["steps"][0]["entityCountAssertions"][0]["expected"], 1)
        with self.assertRaises(ValueError):
            report.summarize(example(), fixture, "other")
        with self.assertRaises(ValueError):
            report.summarize(example(), fixture | dict(pluginId="other"))

    def test_cases(self):
        for fixture in ("smoke/plan", "regression/plan", "regression/playback"):
            data = json.loads((ROOT / f"tests/{fixture}.json").read_text(encoding="utf8"))
            self.assertEqual(data["schemaVersion"], 1)
            aliases = set()
            for step in data["steps"]:
                self.assertTrue(set(step.get("inputRefBindings", {}).values()) <= aliases)
                if "outputRefAlias" in step:
                    aliases.add(step["outputRefAlias"])
            playback = fixture.endswith("playback")
            if playback:
                with self.assertRaises(ValueError):
                    plan.command(data, "serial", "request", False)
            data["description"] = "a '; echo ignored; $(test) 中文"
            cmd = plan.command(data, "serial", "request", playback)
            self.assertEqual(cmd[:-1], ["adb", "-s", "serial", "shell"])
            payload = shlex.split(cmd[-1])[-1].split(":", 2)[2]
            self.assertIn(r"\:", payload)
            self.assertEqual(json.loads(payload.replace(r"\:", ":")), data)
            data["steps"][0]["caseId"] = "runtime.hook.deletePlaylist"
            with self.assertRaises(ValueError):
                plan.command(data, "serial", "request", True)

    def test_matrix(self):
        matrix = (ROOT / "docs/device/hooks.md").read_text(encoding="utf8")
        self.assertEqual(len({line.split("|")[1] for line in matrix.splitlines()
                              if line.startswith("| ") and not line.startswith("| Hook ")}), 66)
        sys.path.insert(0, str(ROOT / "tools"))
        import source_map
        mapped = source_map.inventory([ROOT / "examples/recipes/source.json"])
        self.assertEqual(len(mapped["hooks"]), 66)
        self.assertEqual(mapped["hooks"]["scrobble"]["flags"], "AWBS")
        self.assertIn("getPlaybackContinuation", mapped["hooks"])


if __name__ == "__main__":
    unittest.main()
