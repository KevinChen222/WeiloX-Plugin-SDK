"""CI-only schema, identity, version and relative link checks."""
import json
import re
from pathlib import Path
from urllib.parse import unquote

from jsonschema import validate
from sync import ROOT, check


def read(path):
    return json.loads((ROOT / path).read_bytes())


def links(doc):
    body = re.sub(r'^```.*?^```', '', doc.read_text(encoding='utf8'), flags=re.M | re.S)
    body = re.sub(r"`[^`\n]*`", "", body)
    for path in re.findall(r'\[[^\]\n]+\]\(([^)\s]+)\)', body):
        if path.startswith(('#', 'https://', 'http://', 'mailto:')):
            continue
        dest = (doc.parent / unquote(path.split('#')[0])).resolve()
        if not dest.is_relative_to(ROOT) or not dest.exists():
            raise ValueError(f'{doc.name}: missing {path}')


def main():
    manifest = read('sdk-manifest.json')
    check(ROOT, manifest)
    compatibility = read('compatibility.json')
    for field in ['sdkVersion', 'hostVersion', 'upstreamCommit']:
        if manifest[field] != compatibility[field]:
            raise ValueError(f'Review compatibility and migration notes for {field}')
    for item in read('docs/index.json').values():
        if item['hostVersion'] != manifest['hostVersion']:
            raise ValueError('Check the topic index for this host version')
    for doc in ROOT.rglob('*.md'):
        if set(doc.parts) & {'.git', 'node_modules', '.weilox'}:
            continue
        links(doc)
    for spec in ROOT.glob('templates/*/plugin/plugin.json'):
        validate(read(spec), read('schemas/plugin.manifest.schema.json'))
        if read(spec)['id'] != read(spec.parents[1] / 'plan.json')['pluginId']:
            raise ValueError(f'Plan identity mismatch: {spec}')
    for spec in ROOT.glob('examples/upstream/*/plugin.json'):
        data = read(spec)
        validate(data, read('schemas/plugin.manifest.schema.json'))
        schema_ref = data.get('$schema')
        if schema_ref and not schema_ref.startswith(('http://', 'https://')):
            dest = (spec.parent / schema_ref).resolve()
            if not dest.is_relative_to(ROOT) or not dest.is_file():
                raise ValueError(f'{spec.relative_to(ROOT)}: broken $schema {schema_ref}')
    for pattern in ['templates/*/plan.json', 'tests/*/plan.json', 'tests/regression/playback.json']:
        for plan in ROOT.glob(pattern):
            validate(read(plan), read('schemas/test-plan.schema.json'))


if __name__ == '__main__':
    main()
