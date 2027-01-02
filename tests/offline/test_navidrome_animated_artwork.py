import json
from pathlib import Path
import shutil
import subprocess
import unittest

SDK = Path(__file__).resolve().parents[2]
NAVIDROME = SDK / 'examples/upstream/navidrome'


class NavidromeAnimatedArtworkTest(unittest.TestCase):
    def test_manifest_and_locales_consistency(self):
        manifest = json.loads((NAVIDROME / 'plugin.json').read_text(encoding='utf8'))
        self.assertEqual(manifest['id'], 'weilox.navidrome')
        self.assertEqual(manifest['version'], '1.2.0')
        # Scheme B: keep strict endpoint-derived network isolation unchanged.
        self.assertEqual(manifest['networkPolicy'], {
            'allowedHosts': [],
            'allowPrivateNetwork': True,
            'deriveHostsFromEndpointVariables': True,
        })

        var_by_key = {item['key']: item for item in manifest['userVariables']}
        self.assertIn('animatedArtworkMode', var_by_key)
        self.assertEqual(var_by_key['animatedArtworkMode']['type'], 'select')
        self.assertEqual(
            [opt['value'] for opt in var_by_key['animatedArtworkMode']['options']],
            ['auto', 'custom_endpoint', 'off'],
        )
        self.assertIn('animatedArtworkPath', var_by_key)
        self.assertEqual(var_by_key['animatedArtworkPath']['type'], 'text')
        self.assertIn('animatedArtworkToken', var_by_key)
        self.assertEqual(var_by_key['animatedArtworkToken']['type'], 'password')
        self.assertTrue(var_by_key['animatedArtworkToken'].get('secret'))

        required_i18n = set()
        for key in ('animatedArtworkMode', 'animatedArtworkPath', 'animatedArtworkToken'):
            spec = var_by_key[key]
            for field in ('name', 'hint'):
                val = spec.get(field, '')
                if val.startswith('@i18n:'):
                    required_i18n.add(val[len('@i18n:'):])
            for opt in spec.get('options', []):
                label = opt.get('label', '')
                if label.startswith('@i18n:'):
                    required_i18n.add(label[len('@i18n:'):])

        for locale in ('zh-CN', 'en'):
            table = json.loads((NAVIDROME / 'locales' / f'{locale}.json').read_text(encoding='utf8'))
            missing = sorted(k for k in required_i18n if not table.get(k))
            self.assertEqual(missing, [], f'Missing {locale} i18n keys: {missing}')

        try:
            from jsonschema import validate
        except ImportError:
            return
        schema = json.loads((SDK / 'schemas/plugin.manifest.schema.json').read_text(encoding='utf8'))
        validate(manifest, schema)

    @unittest.skipUnless(shutil.which('node'), 'node is required to execute JS unit tests')
    def test_animated_artwork_behavior_suite(self):
        for js_file in sorted((NAVIDROME / 'src').glob('*.js')):
            chk = subprocess.run(['node', '--check', str(js_file)], capture_output=True, text=True)
            self.assertEqual(chk.returncode, 0, f'Syntax check failed for {js_file.name}: {chk.stderr}')

        script = Path(__file__).with_name('navidrome_animated_artwork.cjs')
        run = subprocess.run(['node', str(script)], capture_output=True, text=True)
        self.assertEqual(run.returncode, 0, f'STDOUT:\n{run.stdout}\nSTDERR:\n{run.stderr}')
        self.assertIn('all 6 test suites passed', run.stdout)


if __name__ == '__main__':
    unittest.main()
