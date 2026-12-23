"""Send one reviewed read/playback plan using native ADB. No retries or session changes."""
import argparse
import json
from pathlib import Path
import re
import shlex
import subprocess
import sys

READ = {"contract.manifest", "contract.hook.search", "runtime.hook.search",
        "runtime.hook.getAlbumInfo", "runtime.hook.getMediaSource", "runtime.lyrics.parse"}
PLAY = "runtime.playback.e2e"


def command(plan, serial, request, playback):
    if not serial or not re.fullmatch(r"[A-Za-z0-9._-]{1,64}", request):
        raise ValueError("Check serial and request ID")
    if not plan["steps"] or not plan.get("restorePlaybackContext", True):
        raise ValueError("Expected nonempty plan with playback restoration")
    for step in plan["steps"]:
        case = step["caseId"]
        if case not in READ and not (case == PLAY and playback):
            raise ValueError("Case outside the example read set or missing --allow-playback")
    payload = json.dumps(plan, ensure_ascii=True, separators=(",", ":"))
    # Android content parses unescaped colons as --extra separators.
    payload = payload.replace(":", r"\:")
    remote = shlex.join(["content", "call", "--uri", "content://com.amplayer.navidrome.debug",
                         "--method", "invoke", "--arg", "plugin.test.run",
                         "--extra", "requestId:s:" + request, "--extra", "planJson:s:" + payload])
    return ["adb", "-s", serial, "shell", remote]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("serial")
    parser.add_argument("request")
    parser.add_argument("plan", type=Path)
    parser.add_argument("output", type=Path, help="new private file, including Bundle wrapper")
    parser.add_argument("--allow-playback", action="store_true")
    args = parser.parse_args()
    plan = json.loads(args.plan.read_text(encoding="utf-8-sig"))
    cmd = command(plan, args.serial, args.request, args.allow_playback)
    with args.output.open("xb") as out:
        result = subprocess.run(cmd, stdout=out, check=False)
    print("Check report.py or query plugin.test.result with targetRequestId", args.request)
    return result.returncode


if __name__ == "__main__":
    sys.exit(main())
