import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import zipfile

SDK = Path(__file__).resolve().parents[2]


class Offline(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix='音乐 SDK ')
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.plugin = self.root / 'demo/plugin'

    def sdk(self, *args, code=0):
        p = subprocess.run([sys.executable, SDK / 'tools/sdk.py', *args, '--json'],
                           cwd=self.root, capture_output=True)
        self.assertEqual(p.returncode, code, (args, p.stdout[:650], p.stderr[:400]))
        return json.loads(p.stdout)

    def test_clean_room(self):
        self.sdk('new', 'standard', 'demo', '--id', 'demo.sdk')
        self.assertTrue((self.root / 'demo/AGENTS.md').exists())
        (self.plugin / '.weilox').mkdir()
        (self.plugin / '.weilox/task.json').write_text('private')
        (self.plugin / '.weilox/task.json.bak').write_text('backup')
        (self.plugin / '.env').write_text('private')
        package = self.root / 'output.wlxplugin'
        result = self.sdk('pack', self.plugin, package)
        self.assertEqual(result['sha256'], hashlib.sha256(package.read_bytes()).hexdigest())
        with zipfile.ZipFile(package) as z:
            self.assertIn('plugin.json', z.namelist())
            self.assertFalse(any(x.startswith('.') for x in z.namelist()))
        self.assertEqual(self.sdk('pack', self.plugin, 'output.zip')['sha256'], result['sha256'])
        self.assertEqual(self.sdk('verify', package)['preview']['pluginId'], 'demo.sdk')
        self.assertEqual(self.sdk('verify', 'output.zip')['preview'], result['preview'])
        self.assertEqual(self.sdk('contract', package)['failedSteps'], 0)

    def test_invalid(self):
        self.sdk('new', 'standard', 'demo', '--id', 'demo.sdk')
        file = self.plugin / 'plugin.json'
        manifest = json.loads(file.read_bytes())
        for k, value in [('name', None), ('id', {}), ('main', '../escape.js'), ('minHostVersion', '999.0.0')]:
            with self.subTest(key=k):
                obj = dict(manifest)
                if value is None:
                    del obj[k]
                else:
                    obj[k] = value
                file.write_text(json.dumps(obj))
                bad = k + '.zip'
                self.sdk('pack', self.plugin, bad, code=3 if k == 'minHostVersion' else 1)
                self.assertFalse((self.root / bad).exists())
        file.write_text(json.dumps(manifest))
        (self.plugin / 'index.js').write_text("module.exports = require('./missing')")
        self.sdk('verify', self.plugin, code=1)
        (self.root / 'broken.zip').write_bytes(b'PKbad')
        self.sdk('verify', 'broken.zip', code=1)
        self.sdk('verify', self.plugin, '--host-version', '1.2.3', code=3)

    def test_templates(self):
        for template in sorted((SDK / 'templates').iterdir()):
            if not template.is_dir():
                continue
            with self.subTest(template=template.name):
                name = template.name
                project = self.sdk('new', name, name, '--id', 'fixture_' + name.replace('-', '_'))
                plan = json.loads((self.root / name / 'plan.json').read_bytes())
                result = self.sdk('verify', Path(name) / project['source'])
                self.assertEqual(result['preview']['pluginId'], plan['pluginId'])
                packed = self.sdk('pack', Path(name) / 'plugin')
                manifest = json.loads((self.root / name / 'plugin/plugin.json').read_bytes())
                expected_archive = f"{manifest['id'].replace('_', '-')}-v{manifest['version']}.wlxplugin"
                self.assertEqual(packed['archive'], expected_archive)
                self.assertTrue((self.root / name / expected_archive).is_file())
                self.sdk('pack', Path(name) / 'plugin', code=2)

    def test_official(self):
        for name in ['demo-plugin-pkg', 'demo-plugin.js', 'navidrome']:
            self.sdk('verify', SDK / 'examples/upstream' / name)


if __name__ == '__main__':
    unittest.main()
