"""Offline SDK entry point. Device control stays with adb."""
import argparse
import hashlib
import json
import os
import platform
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RUNTIME = ROOT / 'tools/runtime'
MANIFEST = json.loads((ROOT / 'sdk-manifest.json').read_text(encoding='utf8'))
COMMANDS = {'verify': 'PluginScriptVerifierCli', 'contract': 'PluginContractTestCli',
            'pack': 'PluginZipPackerCli'}
TEMPLATES = ('minimal', 'standard', 'advanced', 'typescript', 'podcast', 'lx-enhancer')


class Failure(Exception):
    def __init__(self, code, hint, status=2):
        self.code, self.hint, self.status = code, hint, status


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def default_archive_name(plugin_id, version, suffix='.wlxplugin'):
    slug = re.sub(r'[^a-zA-Z0-9-]+', '-', str(plugin_id or '').strip()).strip('-').lower() or 'plugin'
    ver = str(version or '').strip().lstrip('vV')
    return f'{slug}-v{ver}{suffix}' if ver else f'{slug}{suffix}'


def create(args):
    pid = args.id
    if not re.fullmatch('[a-zA-Z0-9][a-zA-Z0-9._-]{1,63}', pid) or '..' in pid or pid.lower().startswith('wx_sdk_'):
        raise Failure('invalid_id', 'Choose a unique ID (2–64 ASCII letters, numbers, dot, dash, underscore)')
    pid = pid.lower()
    source = ROOT / 'templates' / args.template
    dest = args.path
    if dest.exists() or dest.is_symlink():
        raise Failure('exists', 'Choose a new project directory')
    dest.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=dest.parent) as tmp:
        project = Path(tmp) / 'project'
        shutil.copytree(source, project, ignore=shutil.ignore_patterns(
            '.weilox', '.git', 'node_modules', '.env*', '__pycache__', '*.wlxplugin', '*.zip'))
        if args.template == 'typescript':
            (project / 'types').mkdir(exist_ok=True)
            shutil.copyfile(ROOT / 'types/weilox-plugin.d.ts', project / 'types/weilox-plugin.d.ts')
        for file, field in [('plan.json', 'pluginId'), ('plugin/plugin.json', 'id')]:
            target = project / file
            data = json.loads(target.read_text(encoding='utf8'))
            data[field] = pid
            target.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf8')
        project.rename(dest)
    return dict(pluginId=pid, project=dest.name, source='plugin')


def java_command(stage_dir=None):
    if not (RUNTIME / 'runtime.json').is_file() or not shutil.which('java'):
        raise Failure('runtime_missing', 'Use the complete release ZIP and put Java 17 on PATH')
    meta = json.loads((RUNTIME / 'runtime.json').read_text())
    if any(meta[k] != MANIFEST[k] for k in ('sdkVersion', 'upstreamCommit')):
        raise Failure('runtime_mismatch', 'Restore the matching release runtime')
    os_id = {'Linux': 'linux', 'Windows': 'windows'}.get(platform.system())
    arch = {'amd64': 'x64', 'x86_64': 'x64', 'arm64': 'aarch64', 'aarch64': 'aarch64'}.get(platform.machine().lower())
    prefix = f'jni/{os_id}_{arch}/'
    native = next((p for p in meta['sha256'] if p.startswith(prefix)), None)
    if not native:
        raise Failure('platform', 'No QuickJS native for this platform. See compatibility.json')
    jars = ['weilox.jar', *meta['dependencies']]
    for f in [native, *jars]:
        if not (RUNTIME / f).is_file() or sha(RUNTIME / f) != meta['sha256'][f]:
            raise Failure('runtime_integrity', 'Restore from a checked archive: ' + f)
    lib = Path(native)
    lib_dir = str(lib.parent)
    if os.name == 'nt' and stage_dir is not None:
        staged_lib = stage_dir / lib.name
        shutil.copyfile(RUNTIME / native, staged_lib)
        lib_dir = java_path(stage_dir)
    return ['java', '-Xmx256m', '-Dfile.encoding=UTF-8', '-Duser.timezone=UTC',
            '-Dcom.dokar.quickjs.library.path=' + lib_dir,
            '-Dcom.dokar.quickjs.library.name=' + lib.name,
            '-cp', os.pathsep.join(jars)]


def java_path(path):
    text = str(path)
    if os.name == 'nt' and not text.isascii():
        import ctypes
        target = path if path.exists() else path.parent
        buf = ctypes.create_unicode_buffer(32768)
        length = ctypes.windll.kernel32.GetShortPathNameW(str(target), buf, len(buf))
        if 0 < length < len(buf):
            short = Path(buf.value)
            return str(short if target == path else short / path.name)
    return text


def invoke(java, command, source, lang, *extra):
    cli = 'com.amplayer.navidrome.core.pluginruntime.verifier.' + COMMANDS[command]
    args_out = [java_path(x) if isinstance(x, Path) else str(x) for x in extra]
    cmd = [*java, cli, java_path(source), *args_out, '--json', '--lang', lang,
           '--host-version', MANIFEST['hostVersion']]
    try:
        run = subprocess.run(cmd, cwd=RUNTIME, timeout=45, capture_output=True, encoding='utf8', errors='replace')
    except subprocess.TimeoutExpired:
        raise Failure('timeout', 'QuickJS did not finish in 45 s. Check top-level script work', 4)
    if 'UnsatisfiedLinkError' in run.stderr or 'NoClassDefFoundError' in run.stderr:
        raise Failure('runtime_link', 'Check the JVM architecture and release dependencies')
    try:
        report = json.loads(run.stdout)
    except json.JSONDecodeError:
        raise Failure('tool_failed', (run.stderr or 'No report from Java')[:420])
    for key in ('filePath', 'packedZipPath'):
        report.pop(key, None)
    if run.returncode and (report.get('passed') or report.get('status') == 'succeeded'):
        raise Failure('tool_exit', 'Tool failed after writing a report')
    return report


def staged(source, temp):
    if not source.is_dir():
        if not source.is_file() or source.suffix.lower() not in ('.zip', '.wlxplugin', '.js'):
            raise Failure('input', 'Choose a plugin directory, JS, ZIP or .wlxplugin', 1)
        if source.stat().st_size > (2097152 if source.suffix.lower() == '.js' else 4456448):
            raise Failure('size', 'Exceeds the device upload limit', 1)
        dest = temp / ('input' + source.suffix.lower())
        shutil.copyfile(source, dest)
        return dest
    dest = temp / 'input'
    dest.mkdir()
    total = 0
    for folder, dirs, files in os.walk(source, onerror=fail_read):
        dirs[:] = [d for d in dirs if d not in {'.git', '.weilox', 'node_modules', 'build',
                                                 '.gradle', '__pycache__', '.idea', '.vscode'}]
        for item in dirs + files:
            path = Path(folder) / item
            if path.is_symlink():
                raise Failure('symlink', 'Replace the symlink at ' + str(path.relative_to(source)), 1)
        for item in files:
            if item in ('.DS_Store', '.gitignore') or item.startswith('.env'):
                continue
            path = Path(folder) / item
            if not path.is_file() or re.search(r'(?i)(credentials|secrets?|cookies?|private[-_]key)\.|\.(pem|key|jks|p12)$', item):
                raise Failure('private_file', 'Review and remove ' + str(path.relative_to(source)), 1)
            total += path.stat().st_size
            if total > 4194304:
                raise Failure('size', 'Plugin exceeds 4 MiB', 1)
            out = dest / path.relative_to(source)
            out.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(path, out)
    return dest


def fail_read(error):
    raise error


def execute(args):
    if args.command == 'new':
        return create(args), 0
    if args.host_version != MANIFEST['hostVersion']:
        raise Failure('unsupported_host', 'Use an SDK built for this target', 3)
    with tempfile.TemporaryDirectory() as tmp:
        tmp_dir = Path(tmp).resolve()
        java = java_command(tmp_dir)
        path = staged(args.path, tmp_dir)
        if args.command == 'contract':
            report = invoke(java, 'contract', path, args.lang)
            return report, 0 if report.get('status') == 'succeeded' else 1
        report = invoke(java, 'verify', path, args.lang)
        if not report.get('passed') or not report.get('hostVersionCompatible', True):
            errors = ' '.join(report.get('errors', []))
            version = report.get('hostVersionCompatible') is False
            field = next((k for k in ['minHostVersion','allowedHosts','main','id','version','name','plugin.json']
                          if re.search(r'\b' + re.escape(k) + r'\b', errors, re.I)), None)
            report.update(code='host_version' if version else 'plugin_invalid', field=field,
                          hint='Check the entry, manifest and relative imports against the matching template')
            return report, 3 if version else 1
        if args.command == 'verify':
            return report, 0
        preview = report.get('preview') or {}
        plugin_id = preview.get('pluginId')
        version = preview.get('version')
        if (not plugin_id or not version) and (path / 'plugin.json').is_file():
            manifest_data = json.loads((path / 'plugin.json').read_text(encoding='utf8'))
            plugin_id = plugin_id or manifest_data.get('id')
            version = version or manifest_data.get('version')
        archive_name = default_archive_name(plugin_id or args.path.resolve().name, version)
        if args.output is None:
            output = args.path.resolve().with_name(archive_name)
        elif args.output.exists() and args.output.is_dir():
            output = args.output / archive_name
        else:
            output = args.output
        if (args.output is None or args.output.is_dir()) and output.exists():
            raise Failure('exists', 'Choose an explicit archive destination to replace an existing file')
        if not path.is_dir() or output.suffix.lower() not in ('.wlxplugin', '.zip'):
            raise Failure('pack_arguments', 'pack requires a plugin directory and a .wlxplugin or .zip destination')
        if output.resolve().is_relative_to(args.path.resolve()) or output.is_symlink():
            raise Failure('destination', 'Write outside the source tree to a regular file')
        output.parent.mkdir(parents=True, exist_ok=True)
        package = tmp_dir / 'plugin.zip'
        invoke(java, 'pack', path, args.lang, package)
        with zipfile.ZipFile(package) as z:
            names = {f.relative_to(path).as_posix() for f in path.rglob('*') if f.is_file()}
            if ('plugin.json' not in names or set(z.namelist()) != names or
                    any(z.read(f) != (path / f).read_bytes() for f in names)):
                raise Failure('archive_changed', 'Staged files differ from packed contents')
        final = invoke(java, 'verify', package, args.lang)
        if not final.get('passed') or final.get('preview') != report['preview']:
            raise Failure('recheck_failed', 'Re-opened archive differs from the validated source')
        report.update(archive=output.name, sha256=sha(package), archiveBytes=package.stat().st_size)
        with tempfile.TemporaryDirectory(dir=output.parent) as stage:
            staged_out = Path(stage) / 'plugin.zip'
            shutil.copyfile(package, staged_out)
            os.replace(staged_out, output)
        return report, 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='command', required=True)
    for name in ['new', *COMMANDS]:
        sub = commands.add_parser(name)
        if name == 'new':
            sub.add_argument('template', choices=TEMPLATES)
            sub.add_argument('--id', required=True)
        else:
            sub.add_argument('--lang', choices=['en','zh-CN'], default='en')
            sub.add_argument('--host-version', default=MANIFEST['hostVersion'])
        sub.add_argument('path', type=Path)
        if name == 'pack':
            sub.add_argument('output', type=Path, nargs='?',
                             help='default: <id>-v<version>.wlxplugin beside the source (or inside an output directory)')
        sub.add_argument('--json', action='store_true')
    args = parser.parse_args()
    try:
        report, status = execute(args)
    except Failure as exc:
        report, status = dict(code=exc.code, hint=exc.hint), exc.status
    except (ValueError, OSError, zipfile.BadZipFile) as exc:
        report, status = dict(code='io', hint=str(exc)[:300]), 2
    report.update(stage=args.command, input=args.path.name, exitCode=status,
                  sdkVersion=MANIFEST['sdkVersion'], upstreamCommit=MANIFEST['upstreamCommit'])
    report.setdefault('hostVersion', MANIFEST['hostVersion'])
    if args.json:
        print(json.dumps(report, ensure_ascii=True, indent=2))
    else:
        print(f"{args.command} {'FAIL' if status else 'OK'} · SDK {report['sdkVersion']} · host {report['hostVersion']}")
        for k in ['pluginId','project','source','archive','sha256','passedSteps','failedSteps','skippedSteps','code','hint']:
            if k in report:
                print(k, report[k])
        if 'preview' in report and report['preview']:
            print(report['preview']['pluginId'], report['preview']['version'])
        for key in ('errors', 'warnings'):
            for text in report.get(key, [])[:3]:
                print(str(text)[:300])
    return status


if __name__ == '__main__':
    sys.exit(main())
