"""Small local handoff records. No network, shell execution or device access."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
LIMIT = 3072


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def check(obj, spec, key="task"):
    # Only the schema keywords used by task.schema.json.
    if spec["type"] == "object":
        if not isinstance(obj, dict) or set(obj) != set(spec["properties"]):
            raise ValueError(f"Unexpected or missing fields in {key}")
        for name, child in spec["properties"].items():
            check(obj[name], child, name)
    elif spec["type"] == "string":
        if not isinstance(obj, str) or len(obj.strip()) < spec.get("minLength", 0):
            raise ValueError(f"Missing text for {key}")
        if len(obj) > spec["maxLength"] or not re.fullmatch(spec.get("pattern", ".*"), obj):
            raise ValueError(f"Invalid or too long: {key}")
        if "enum" in spec and obj not in spec["enum"]:
            raise ValueError(f"Invalid {key}, choose from {spec['enum']}")
        if re.search(r"(?i)bearer\s|(?:token|cookie|password|authorization|api[_-]?key)\s*[:=]|https?://|-----BEGIN ", obj):
            raise ValueError(f"Remove private information from {key}")
    else:
        raise ValueError("Unsupported schema type")


def encoded(record):
    check(record, read_json(ROOT / "schemas/task.schema.json"))
    if record["pending"]["state"] != "none" and not all(v.strip() for v in record["pending"].values()):
        raise ValueError("Record operation, requestId and read-only lookup")
    if record["pending"]["state"] == "none" and any(v for k, v in record["pending"].items() if k != "state"):
        raise ValueError("Unexpected operation with state none")
    data = (json.dumps(record, ensure_ascii=False, indent=2) + "\n").encode()
    if len(data) > LIMIT:
        raise ValueError(f"Summarize to at most {LIMIT} bytes")
    return data


def load(path):
    if path.stat().st_size > LIMIT:
        raise ValueError("Oversize task")
    record = read_json(path)
    encoded(record)
    return record


def replace(path, data):
    tmp = None
    try:
        with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as f:
            tmp = Path(f.name)
            f.write(data)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, path)
    finally:
        if tmp:
            tmp.unlink(missing_ok=True)


def digest(record):
    return hashlib.sha256(encoded(record)).hexdigest()[:16]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--id", default="task", help="Local slot name")
    commands = parser.add_subparsers(dest="cmd", required=True)
    init = commands.add_parser("init")
    for field in ("goal", "accept", "scope", "next"):
        init.add_argument("--" + field, required=True)
    for field in ("plugin", "limits"):
        init.add_argument("--" + field, default="")
    commands.add_parser("resume")
    commands.add_parser("restore", help="Recover last backup after manual reconciliation")
    edit = commands.add_parser("set")
    edit.add_argument("pairs", nargs="+", metavar="field=value")
    edit.add_argument("--rev", required=True, help="Revision printed by resume")
    edit.add_argument("--resolved", help="Confirmed request ID to clear")
    topic = commands.add_parser("topic")
    topic.add_argument("name", nargs="?")
    topic.add_argument("--lang", choices=["zh-CN", "en"], default="en")
    args = parser.parse_args()
    if args.cmd == "topic":
        index = read_json(ROOT / "docs/index.json")
        if not args.name:
            print(" ".join(index))
            return
        item = index.get(args.name)
        if item is None:
            raise ValueError("Unknown topic")
        if "hook" in item:
            types = (ROOT / "types/weilox-plugin.d.ts").read_text(encoding="utf-8")
            signature = re.search(r"^  " + re.escape(item["hook"]) + r"\?\([^;]{1,640};", types, re.M)
            if not signature:
                raise ValueError("Hook changed. Check types/weilox-plugin.d.ts")
            item["signature"] = " ".join(signature[0].split())
        print(json.dumps({**{k: v for k, v in item.items() if k not in ("en", "zh-CN")},
                          **item[args.lang]}, ensure_ascii=False, indent=2))
        return

    if not re.fullmatch("[a-z][a-z0-9-]{0,39}", args.id):
        raise ValueError("Use a short lowercase slot name")
    home = Path(".weilox")
    path = home / (args.id + ".json")
    backup = path.with_suffix(".bak")
    lock = path.with_suffix(".lock")
    if any(p.is_symlink() for p in (home, path, backup)):
        raise ValueError("Refusing symlink")
    if args.cmd == "resume":
        if lock.exists():
            raise ValueError("Local update interrupted or active. Reconcile before removing lock")
        try:
            record = load(path)
        except (ValueError, OSError):
            if backup.exists():
                print("STOP. Backup may predate a write. Reconcile before restore.", file=sys.stderr)
                print(encoded(load(backup)).decode(), end="")
                return 3
            raise
    else:
        home.mkdir(mode=0o700, exist_ok=True)
        lock.mkdir()
        try:
            empty = dict(operation="", requestId="", state="none", lookup="")
            if args.cmd == "init":
                if backup.exists() or path.exists():
                    raise ValueError("Task exists. Resume it first")
                plan = Path("plan.json")
                plugin = args.plugin
                if not plugin and plan.is_file() and not plan.is_symlink() and plan.stat().st_size <= 65536:
                    try:
                        info = read_json(plan)
                        if isinstance(info, dict) and re.fullmatch(r"[a-zA-Z0-9._-]{2,64}", str(info.get("pluginId", ""))):
                            plugin = str(info["pluginId"])
                    except (ValueError, OSError):
                        pass
                record = dict(goal=args.goal, accept=args.accept, scope=args.scope, limits=args.limits,
                              plugin=plugin, sdk=SDK, host=HOST, changes="", sha256="",
                              stage="start", evidence="", failed="", skipped="", report="", decisions="",
                              pending=empty, next=args.next, topic="start", blocked="")
            elif args.cmd == "restore":
                if path.exists():
                    try:
                        load(path)
                    except ValueError:
                        pass
                    else:
                        raise ValueError("Current task is valid. Resume it")
                record = load(backup)
                record["stage"] = "reconcile"
            else:
                old = load(path)
                if digest(old) != args.rev:
                    raise ValueError("Task changed. Resume and reconcile")
                record = dict(old, pending=old["pending"].copy())
                for pair in args.pairs:
                    key, sep, value = pair.partition("=")
                    if not sep:
                        raise ValueError("Expected field=value")
                    if key == "pending":
                        raise ValueError("Set pending fields individually")
                    if key.startswith("pending."):
                        record["pending"][key[8:]] = value
                    else:
                        record[key] = value
                if args.resolved:
                    if args.resolved != old["pending"]["requestId"]:
                        raise ValueError("Mismatched request ID")
                    record["pending"] = empty
                elif old["pending"]["state"] != "none":
                    for key in ("operation", "requestId", "lookup"):
                        if old["pending"][key] != record["pending"][key]:
                            raise ValueError("Reconcile pending operation first")
            data = encoded(record)
            if args.cmd == "set":
                replace(backup, encoded(old))
            replace(path, data)
        finally:
            lock.rmdir()
    print(f"{path} rev={digest(record)}")
    if record["stage"] == "reconcile" or record["pending"]["state"] != "none":
        print("READ ONLY. Reconcile before any write. Do not replay.")
    if record["sdk"] != SDK or record["host"] != HOST:
        print("Baseline differs. Recheck affected evidence.")
    if args.cmd == "resume":
        print(encoded(record).decode(), end="")


manifest = read_json(ROOT / "sdk-manifest.json")
SDK = manifest["sdkVersion"]
HOST = manifest["hostVersion"]
if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError) as error:
        sys.exit(str(error))
