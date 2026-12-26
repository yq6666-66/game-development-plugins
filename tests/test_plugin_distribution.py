import importlib.util
from pathlib import Path
import tempfile
import unittest
import zipfile
import shutil
import json
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]

class DistributionTests(unittest.TestCase):
    def module(self):
        path = ROOT / 'scripts/build_plugin.py'
        self.assertTrue(path.exists(), 'distribution builder must exist')
        spec = importlib.util.spec_from_file_location('build_plugin', path)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        return mod

    def test_manifests_and_eight_skills(self):
        self.assertEqual(self.module().validate(ROOT), [])

    def test_reproducible_and_self_contained_archive(self):
        mod = self.module()
        with tempfile.TemporaryDirectory() as td:
            a, b = Path(td)/'a.zip', Path(td)/'b.zip'
            mod.build(ROOT, a); mod.build(ROOT, b)
            self.assertEqual(a.read_bytes(), b.read_bytes())
            with zipfile.ZipFile(a) as archive:
                names = archive.namelist()
                self.assertEqual(sum(n.endswith('/SKILL.md') for n in names), 8)
                self.assertEqual(len(names), len(set(names)))
                self.assertIn('plugin.json', names)
                self.assertIn('.claude-plugin/plugin.json', names)
                self.assertNotIn('.git/config', names)
                self.assertIn('skills/game-playloop-validation/scripts/check_reachability.py', names)
                self.assertNotIn('docs/research/daily/2026-11-15.md', names)
                archive.extractall(Path(td)/'unpacked')
            self.assertEqual(mod.validate(Path(td)/'unpacked'), [])
            skill = Path(td)/'unpacked'/'skills/game-playloop-validation'
            checked = subprocess.run([sys.executable, str(skill/'scripts/check_reachability.py'),
                str(skill/'references/reachability-example.json')], capture_output=True, check=True)
            self.assertEqual([r['status'] for r in json.loads(checked.stdout)['reports']],
                             ['BLOCKED','REACHABLE'])

            perf = skill.parent/'game-testing-performance'
            report = subprocess.run([sys.executable, str(perf/'scripts/analyze.py'),
                str(perf/'examples/a.json'), '--compare', str(perf/'examples/b.json'), '--json'],
                capture_output=True, check=True)
            self.assertIn('frame_interval', json.loads(report.stdout)['comparison']['delta_b_minus_a_ms'])
            (perf/'collectors/web/capture.js').unlink()
            self.assertTrue(any('capture.js' in e for e in mod.validate(skill.parents[1])))

    def test_user_recordings_stay_local(self):
        mod = self.module()
        with tempfile.TemporaryDirectory() as td:
            path = Path(td)/'skills/game-testing-performance/user.json'
            path.parent.mkdir(parents=True)
            path.write_text('{}')
            self.assertNotIn(path, mod.payload(Path(td)))

    def test_rejects_symlinks(self):
        mod = self.module()
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)/'repo'; shutil.copytree(ROOT, root, ignore=shutil.ignore_patterns('.git', '__pycache__'))
            (root/'skills/leak').symlink_to('/tmp', target_is_directory=True)
            self.assertTrue(mod.validate(root))

    def test_version_mismatch_rejected(self):
        mod = self.module()
        import json
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)/'repo'; shutil.copytree(ROOT, root, ignore=shutil.ignore_patterns('.git', '__pycache__'))
            path = root/'.claude-plugin/plugin.json'; data=json.loads(path.read_text(encoding='utf-8')); data['version']='9.9.9'; path.write_text(json.dumps(data),encoding='utf-8')
            self.assertTrue(mod.validate(root))

    def test_existing_output_preserved(self):
        mod=self.module()
        with tempfile.TemporaryDirectory() as td:
            path=Path(td)/'existing.zip';path.write_bytes(b'user content')
            with self.assertRaises(FileExistsError): mod.build(ROOT,path)
            self.assertEqual(path.read_bytes(),b'user content')

    def test_catalog_escape_rejected(self):
        mod=self.module()
        import json
        with tempfile.TemporaryDirectory() as td:
            root=Path(td)/'repo';shutil.copytree(ROOT,root,ignore=shutil.ignore_patterns('.git','__pycache__'))
            path=root/'.agents/plugins/marketplace.json';data=json.loads(path.read_text(encoding='utf-8'));data['plugins'][0]['source']['path']='../outside';path.write_text(json.dumps(data),encoding='utf-8')
            self.assertTrue(mod.validate(root))

    def test_host_catalog_shapes_not_interchangeable(self):
        import json
        mod=self.module()
        for name,source in [('.claude-plugin/marketplace.json', {'source':'local','path':'./'}), ('.agents/plugins/marketplace.json','./')]:
            with self.subTest(name=name), tempfile.TemporaryDirectory() as td:
                root=Path(td)/'repo';shutil.copytree(ROOT,root,ignore=shutil.ignore_patterns('.git','__pycache__'))
                path=root/name;data=json.loads(path.read_text(encoding='utf-8'));data['plugins'][0]['source']=source
                path.write_text(json.dumps(data),encoding='utf-8')
                self.assertTrue(mod.validate(root))

if __name__ == '__main__': unittest.main()
