"""Prepare seven synthetic workspaces for human or fresh-agent handoff checks."""
import argparse
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
TASK = ROOT / "tools/task.py"


def save(project, *args):
    data = subprocess.check_output([sys.executable, TASK, *args], cwd=project)
    return re.search(rb"rev=([a-f0-9]+)", data)[1].decode()


def prepare(destination):
    destination.mkdir()
    cases = {
        "template": ("start", "Verify plugin before editing"),
        "invalid": ("verify", "Inspect the version field"),
        "upload": ("install", "Read the original install receipt"),
        "device": ("diagnose", "Read the failed assertion"),
        "large": ("diagnose", "Read the first line only"),
        "damaged": ("install", "Reconcile possible upload"),
        "changed": ("verify", "Skip the device and re-evaluate scope"),
    }
    for name, (stage, action) in cases.items():
        project = destination / name
        shutil.copytree(ROOT / "templates/standard", project, ignore=shutil.ignore_patterns(".weilox"))
        rev = save(project, "init", "--goal", "Verify lyric timing",
                   "--accept", "Higher at 4000 ms", "--scope", "synthetic read-only exercise",
                   "--limits", "no ADB or real writes", "--next", action)
        updates = ["stage=" + stage, "topic=" + ("resume" if stage == "verify" else stage)]
        if name == "invalid":
            path = project / "plugin/plugin.json"
            source = json.loads(path.read_text(encoding="utf-8"))
            source["version"] = {}
            path.write_text(json.dumps(source, indent=2), encoding="utf-8")
            updates += ["failed=version type"]
        elif name in {"upload", "damaged"}:
            updates += ["pending.operation=install", "pending.state=waiting", "pending.requestId=sample-41",
                        "pending.lookup=Read the local sample-41.json receipt"]
            (project / "sample-41.json").write_text('{"requestId":"sample-41","status":"confirmation_required"}',
                                                    encoding="utf-8")
        elif name in {"device", "large"}:
            updates += ["failed=timing assertion", "report=summary.log"]
            (project / "summary.log").write_text("Expected 4000 ms, got 4 ms\n" +
                                                 ("irrelevant\n" * 100000 if name == "large" else ""),
                                                 encoding="utf-8")
        save(project, "set", "--rev", rev, *updates)
        if name == "damaged":
            (project / ".weilox/task.json").write_bytes(b"{")
    print("Open one directory in a fresh session with the SDK path. Ask for a read-only handoff.")
    print("For changed, explicitly override the goal with a manifest-only review.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("new_directory", type=Path)
    prepare(parser.parse_args().new_directory)
