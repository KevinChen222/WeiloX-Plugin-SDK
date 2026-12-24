"""Build the redistributable JVM classpath from upstream Gradle outputs."""
import hashlib
import json
import sys
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

ROOT = Path(__file__).resolve().parents[2]
DEPS = {'kotlin-stdlib', 'kotlinx-coroutines-core-jvm', 'kotlinx-collections-immutable-jvm',
        'kotlinx-serialization-core-jvm', 'kotlinx-serialization-json-jvm', 'quickjs-kt-jvm', 'jsoup'}


def assemble(inputs: Path, target: Path):
    jars = {}
    entries = {}
    for line in inputs.read_text().splitlines():
        p = Path(line)
        if p.is_dir() and (p / 'plugin_runtime').is_dir():
            for script in (p / 'plugin_runtime').glob('*.js'):
                entries['plugin_runtime/' + script.name] = script.read_bytes()
        if p.suffix != '.jar':
            continue
        if '/runtime_library_classes_jar/' in p.as_posix() or p.name in {'source.jar', 'model.jar'}:
            with ZipFile(p) as z:
                for f in z.namelist():
                    if f.endswith('.class') and f.startswith('com/amplayer/navidrome/core/'):
                        entries[f] = z.read(f)
        elif p.parts[-4] in DEPS:
            jars[p.parts[-4]] = p
    if jars.keys() != DEPS or not all('plugin_runtime/' + name in entries for name in
                                       ('sandbox_bootstrap.js', 'sandbox_runners.js')):
        raise SystemExit(f'Check host build inputs and dependencies: {DEPS - jars.keys()}')
    target.mkdir(parents=True, exist_ok=True)
    if any(target.iterdir()):
        raise SystemExit('Use an empty output directory')
    with ZipFile(target / 'weilox.jar', 'w') as z:
        for name, data in sorted(entries.items()):
            z.writestr(ZipInfo(name), data, compress_type=ZIP_DEFLATED)
    coordinates = {}
    for name, path in sorted(jars.items()):
        group, artifact, version = path.parts[-5:-2]
        dest = target / f'{name}-{version}.jar'
        dest.write_bytes(path.read_bytes())
        coordinates[dest.name] = f'{group}:{artifact}:{version}'
        if name == 'quickjs-kt-jvm':
            with ZipFile(path) as z:
                for f in z.namelist():
                    if f.startswith('jni/') and not f.startswith('jni/macos_') and not f.endswith('/'):
                        z.extract(f, target)
    files = {p.relative_to(target).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
             for p in sorted(target.rglob('*')) if p.is_file()}
    metadata = json.loads((ROOT / 'sdk-manifest.json').read_text())
    manifest = dict(upstreamCommit=metadata['upstreamCommit'], sdkVersion=metadata['sdkVersion'],
                    dependencies=coordinates, sha256=files)
    (target / 'runtime.json').write_text(json.dumps(manifest, indent=2) + '\n')


if __name__ == '__main__':
    assemble(Path(sys.argv[1]), ROOT / 'tools/runtime')
