"""Recreate the allowlisted contract snapshot from a local Git object, never the work tree."""
import argparse
import hashlib
import json
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
GUIDES = ('PLUGIN_DEVELOPMENT_GUIDE.md', 'PLUGIN_DEVELOPMENT_GUIDE.en.md',
          'PLUGIN_DEVELOPMENT_ADVANCED.md', 'PLUGIN_DEVELOPMENT_ADVANCED.en.md',
          'ADB_AUTOMATION_GUIDE.md', 'ADB_AUTOMATION_ARCHITECTURE.md',
          'ADB_AUTOMATION_ADAPTATION.md', 'PLUGIN_TESTING_GUIDE.md',
          'PLUGIN_TESTING_REFERENCE.md')
MAPPING = {f'docs/{name}': f'docs/upstream/{name}' for name in GUIDES}
MAPPING.update({'docs/plugin-sdk/weilox-plugin.d.ts': 'types/weilox-plugin.d.ts',
                'docs/plugin-sdk/plugin.manifest.schema.json': 'schemas/plugin.manifest.schema.json',
                'docs/plugin-sdk/demo-plugin.js': 'examples/upstream/demo-plugin.js'})
DEMO = 'docs/plugin-sdk/demo-plugin-pkg/'
NAVIDROME = 'plugins/navidrome/'
WATCH = ['core/plugin-runtime/src/main', 'core/plugin-runtime/build.gradle.kts',
         'core/automation/src/main', 'core/source/src/main', 'gradle/libs.versions.toml',
         'app/src/main/kotlin/com/amplayer/navidrome/automation']
MANIFEST = ROOT / 'sdk-manifest.json'


def digest(content):
    return hashlib.sha256(content).hexdigest()


def destination(source):
    if source.startswith(DEMO) and re.fullmatch(r'[a-zA-Z0-9_./-]+\.(json|js|png)', source):
        if not any(part.startswith('.') for part in source.split('/')):
            return 'examples/upstream/demo-plugin-pkg/' + source[len(DEMO):]
    if source.startswith(NAVIDROME) and re.fullmatch(r'[a-zA-Z0-9_./-]+\.(json|js|png)', source):
        if not any(part.startswith('.') for part in source.split('/')):
            return 'examples/upstream/navidrome/' + source[len(NAVIDROME):]
    return MAPPING[source]


def adapt(source, data, sha):
    if source.endswith('.md'):
        data = data.replace(b'](./plugin-sdk/demo-', b'](../../examples/upstream/demo-')
        data = data.replace(b'](./plugin-sdk/plugin.manifest', b'](../../schemas/plugin.manifest')
        data = data.replace(b'](./plugin-sdk/weilox-plugin', b'](../../types/weilox-plugin')
        return re.sub(rb'\]\(\.\./(?!\.\./)',
                      f'](https://github.com/KevinChen222/WeiloX/blob/{sha}/'.encode(), data)
    if source.endswith('demo-plugin.js'):
        return data.replace(b"import('./weilox-plugin')", b"import('../../types/weilox-plugin')")
    if source == DEMO + 'src/index.js':
        return data.replace(b"import('../../weilox-plugin')", b"import('../../../../types/weilox-plugin')")
    if source == DEMO + 'plugin.json':
        return data.replace(b'"../plugin.manifest.schema.json"', b'"../../../schemas/plugin.manifest.schema.json"')
    if source == NAVIDROME + 'src/index.js':
        return data.replace(b"import('../../../docs/plugin-sdk/weilox-plugin')", b"import('../../../../types/weilox-plugin')")
    if source == NAVIDROME + 'plugin.json':
        return data.replace(b'"../../docs/plugin-sdk/plugin.manifest.schema.json"', b'"../../../schemas/plugin.manifest.schema.json"')
    return data


def snapshot(host, sha, version):
    if not re.fullmatch('[a-f0-9]{40}', sha):
        raise ValueError('Provide a full upstream SHA')

    def git(*args):
        return subprocess.check_output(['git', '-C', host, *args])

    def read(name):
        return git('show', f'{sha}:{name}')

    host_version = re.search(rb'versionName\s*=\s*"([^"]+)"', read('app/build.gradle.kts'))[1].decode()
    watched = digest(git('ls-tree', '-r', sha, '--', *WATCH))
    sources = (list(MAPPING)
               + git('ls-tree', '-r', '--name-only', sha, '--', DEMO).decode().splitlines()
               + git('ls-tree', '-r', '--name-only', sha, '--', NAVIDROME).decode().splitlines())
    generated, files = {}, {}
    for source in sorted(sources):
        dest = destination(source)
        raw = read(source)
        generated[dest] = adapt(source, raw, sha)
        files[dest] = dict(source=source, upstreamSha256=digest(raw), sha256=digest(generated[dest]))
    manifest = dict(sdkVersion=version, upstream='KevinChen222/WeiloX', upstreamCommit=sha,
                    hostVersion=host_version, automationProtocol=1, testSchema=1, pluginSchema=1,
                    java=17, python='3.10+', runtimeInventory='tools/runtime/runtime.json',
                    runtimeTreeSha256=watched, files=files)
    return generated, manifest


def check(root, manifest):
    for dest, record in manifest['files'].items():
        if destination(record['source']) != dest or digest((root / dest).read_bytes()) != record['sha256']:
            raise ValueError(f'Contract drift: {dest}')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('host', nargs='?')
    parser.add_argument('--commit')
    parser.add_argument('--if-changed', action='store_true')
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
    old = json.loads(MANIFEST.read_text())
    check(ROOT, old)
    if not args.host:
        return
    generated, manifest = snapshot(args.host, args.commit or old['upstreamCommit'], old['sdkVersion'])
    if not args.write:
        if old != manifest:
            raise SystemExit('Host differs from pinned snapshot')
        return
    same_sources = ({k: v['upstreamSha256'] for k, v in old['files'].items()} ==
                    {k: v['upstreamSha256'] for k, v in manifest['files'].items()})
    if args.if_changed and same_sources and all(old.get(k) == manifest[k] for k in
                                                 ('hostVersion', 'runtimeTreeSha256')):
        return
    for dest in generated:
        path = ROOT / dest
        if path.exists() and dest not in old['files']:
            raise SystemExit(f'Would overwrite an unmanaged file: {dest}')
        if path.resolve() != path:
            raise SystemExit('Symlinks are forbidden in generated paths')
    for dest in old['files'].keys() - generated.keys():
        (ROOT / dest).unlink()
    for dest, content in generated.items():
        path = ROOT / dest
        path.parent.mkdir(exist_ok=True, parents=True)
        path.write_bytes(content)
    MANIFEST.write_text(json.dumps(manifest, indent=2) + '\n')
    check(ROOT, manifest)


if __name__ == '__main__':
    main()
