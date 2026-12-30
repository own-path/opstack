"""Installer tests use temporary destinations; no real user settings are touched."""
import hashlib
import importlib.util
import io
import json
import re
import shutil
import tempfile
import unittest
import os
from contextlib import redirect_stdout, redirect_stderr
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('opstack_install', ROOT / 'scripts/install.py')
installer = importlib.util.module_from_spec(spec)
spec.loader.exec_module(installer)


class InstallTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.base = Path(self.temp.name)
        self.target = self.base / 'target'

    def run_install(self, *args):
        with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
            return installer.main(['--target', str(self.target), *args])

    def test_dry_run_has_no_writes(self):
        self.assertEqual(self.run_install('--dry-run'), 0)
        self.assertFalse(self.target.exists())

    def test_each_client_installs_and_repeats_without_changes(self):
        for agent in installer.TARGETS:
            self.target = self.base / agent
            self.assertEqual(self.run_install('--agent', agent), 0)
            self.assertEqual(len(list(self.target.glob('*/SKILL.md'))), 160)
            before = installer.file_map(self.target)
            self.assertEqual(self.run_install('--agent', agent, '--check-stack'), 0)
            self.assertEqual(self.run_install('--agent', agent), 0)
            self.assertEqual(installer.file_map(self.target), before)
            for skill in self.target.glob('opstack-*/SKILL.md'):
                for link in re.findall(r'\]\(([^)#]+)(?:#[^)]*)?\)', skill.read_text()):
                    self.assertTrue((skill.parent / link).is_file(), link)

    def test_conflicts_prevent_all_copying(self):
        existing = self.target / 'opstack-review'
        existing.mkdir(parents=True)
        (existing / 'SKILL.md').write_text('my custom review')
        self.assertEqual(self.run_install(), 1)
        self.assertEqual(list(self.target.iterdir()), [existing])
        self.assertEqual((existing / 'SKILL.md').read_text(), 'my custom review')

    def test_existing_lock_prevents_copying(self):
        self.target.mkdir()
        lock = self.target / '.opstack-install.lock'
        lock.write_text('another installer')
        with self.assertRaisesRegex(ValueError, 'installation owns'):
            self.run_install()
        self.assertEqual(list(self.target.iterdir()), [lock])
        self.assertEqual(lock.read_text(), 'another installer')

    def test_rejects_repo_target(self):
        with self.assertRaisesRegex(ValueError, 'outside this repository'):
            installer.main(['--target', str(ROOT / 'bad'), '--dry-run'])

    def test_default_install_contains_the_actual_147_domain_skills(self):
        self.assertEqual(self.run_install('--require-library'), 0)
        self.assertEqual(self.run_install('--check-library'), 0)
        self.assertTrue((self.target / 'break-ui/SKILL.md').is_file())
        self.assertTrue((self.target / 'databricks-core/SKILL.md').is_file())
        self.assertTrue((self.target / 'content-distribution/SKILL.md').is_file())
        for ref in ('ranking-evidence.md', 'measurement.md'):
            relative = Path('content-distribution/references') / ref
            self.assertEqual((self.target / relative).read_bytes(), (ROOT / 'skills' / relative).read_bytes())
        self.assertTrue((self.target / 'opstack-mode/references/domain-routing.md').is_file())
        source = ROOT / 'skills/break-ui/SKILL.md'
        self.assertEqual((self.target / 'break-ui/SKILL.md').read_bytes(), source.read_bytes())

    def test_content_distribution_targeted_install_preserves_existing_skills(self):
        custom = self.target / 'custom' / 'SKILL.md'
        custom.parent.mkdir(parents=True)
        custom.write_text('keep me')
        self.assertEqual(self.run_install('--only', 'content-distribution'), 0)
        self.assertEqual(custom.read_text(), 'keep me')
        self.assertEqual(installer.file_map(self.target / 'content-distribution'),
                         installer.file_map(ROOT / 'skills/content-distribution'))
        self.assertEqual(len(list(self.target.glob('*/SKILL.md'))), 2)

    def test_content_distribution_is_routed_and_cataloged(self):
        catalog = json.loads((ROOT / 'skills/opstack-swarm/references/library-catalog.json').read_text())
        provenance = json.loads((ROOT / 'library/provenance.json').read_text())
        self.assertEqual(catalog['count'], len(catalog['skills']))
        self.assertEqual(provenance['domain_skills'], catalog['count'])
        entry = next(row for row in provenance['skills'] if row['name'] == 'content-distribution')
        skill = ROOT / entry['path'] / 'SKILL.md'
        self.assertEqual(installer.digest(skill), entry['original_skill_sha256'])
        for path, relative in [('library/README.md', '../skills/content-distribution/SKILL.md'),
                               ('skills/opstack-mode/references/domain-routing.md', '../../content-distribution/SKILL.md')]:
            document = ROOT / path
            self.assertIn(relative, document.read_text())
            self.assertEqual((document.parent / relative).resolve(), skill.resolve())

    def test_claude_uses_bundled_alternate_versions(self):
        self.assertEqual(self.run_install('--agent', 'claude'), 0)
        for name in ['pdf', 'skill-creator']:
            self.assertEqual((self.target / name / 'SKILL.md').read_bytes(),
                             (ROOT / 'variants/claude' / name / 'SKILL.md').read_bytes())

    def test_core_integrity_rejects_tampering(self):
        copy = self.base / 'collection'
        shutil.copytree(ROOT, copy, ignore=shutil.ignore_patterns('.git', '__pycache__'))
        (copy / 'skills/opstack-mode/SKILL.md').write_text('changed')
        original = installer.ROOT
        try:
            installer.ROOT = copy
            with self.assertRaisesRegex(ValueError, 'integrity check failed'):
                self.run_install()
        finally:
            installer.ROOT = original
        self.assertFalse(self.target.exists())

    @unittest.skipIf(os.name == 'nt', 'Creating symlinks may require Windows privileges')
    def test_symlink_core_skill_refused(self):
        copy = self.base / 'collection'
        shutil.copytree(ROOT, copy, ignore=shutil.ignore_patterns('.git', '__pycache__'))
        (copy / 'skills/unverified-link').symlink_to(ROOT / 'skills/opstack-mode', target_is_directory=True)
        original = installer.ROOT
        try:
            installer.ROOT = copy
            with self.assertRaisesRegex(ValueError, 'Symlink in core skills'):
                self.run_install()
        finally:
            installer.ROOT = original
        self.assertFalse(self.target.exists())

    def test_only_adds_swarm_without_overwriting_old_custom_skills(self):
        custom = self.target / 'opstack-mode'
        custom.mkdir(parents=True)
        (custom / 'SKILL.md').write_text('personal old mode')
        self.assertEqual(self.run_install('--only', 'opstack-swarm'), 0)
        self.assertTrue((self.target / 'opstack-swarm/SKILL.md').is_file())
        self.assertTrue((self.target / 'opstack-swarm/references/library-catalog.json').is_file())
        self.assertEqual((custom / 'SKILL.md').read_text(), 'personal old mode')
        self.assertEqual(len(list(self.target.glob('*/SKILL.md'))), 2)

    def test_unknown_selection_refuses_before_writes(self):
        with self.assertRaisesRegex(ValueError, 'Unknown selected skills'):
            self.run_install('--only', 'missing-skill')
        self.assertFalse(self.target.exists())

    def test_missing_full_library_refuses_before_writes(self):
        with self.assertRaisesRegex(ValueError, 'Selected setup omits'):
            self.run_install('--only', 'opstack-swarm', '--require-library')
        self.assertFalse(self.target.exists())
        self.assertEqual(self.run_install('--check-library'), 1)
        self.assertFalse(self.target.exists())

    def test_check_library_reports_all_catalog_skills_without_installing_core(self):
        catalog = json.loads((ROOT / 'skills/opstack-swarm/references/library-catalog.json').read_text())
        self.assertEqual(len(catalog['skills']), 147)
        for row in catalog['skills']:
            p = self.target / row['installed_name'] / 'SKILL.md'
            p.parent.mkdir(parents=True)
            p.write_text('---\nname: ' + row['installed_name'] + '\ndescription: fixture\n---\n')
        before = installer.file_map(self.target)
        self.assertEqual(self.run_install('--check-library'), 0)
        self.assertEqual(installer.file_map(self.target), before)
        self.assertFalse((self.target / 'opstack-mode').exists())
        self.assertEqual(self.run_install('--check-stack'), 1)
        self.assertEqual(installer.file_map(self.target), before)

    def test_stack_check_detects_missing_policy_without_repairing_it(self):
        self.assertEqual(self.run_install(), 0)
        policy = self.target / 'opstack-mode/references/pyramid.md'
        policy.unlink()
        self.assertEqual(self.run_install('--check-stack', '--only', 'opstack-build'), 1)
        self.assertFalse(policy.exists())

    def test_domain_availability_rejects_empty_or_wrong_entrypoint(self):
        entry = self.target / 'break-ui/SKILL.md'
        entry.parent.mkdir(parents=True)
        entry.write_text('placeholder')
        self.assertFalse(installer.domain_skill_available(self.target, 'break-ui'))
        entry.write_text('---\nname: wrong-name\ndescription: fixture\n---\n')
        self.assertFalse(installer.domain_skill_available(self.target, 'break-ui'))

    @unittest.skipIf(os.name == 'nt', 'Creating symlinks may require Windows privileges')
    def test_domain_availability_rejects_symlink_entrypoint(self):
        outside = self.base / 'outside.md'
        outside.write_text('---\nname: break-ui\ndescription: fixture\n---\n')
        entry = self.target / 'break-ui/SKILL.md'
        entry.parent.mkdir(parents=True)
        entry.symlink_to(outside)
        self.assertFalse(installer.domain_skill_available(self.target, 'break-ui'))

    def test_workflow_foundations_reference_bundled_selected_skills(self):
        catalog = json.loads((ROOT / 'skills/opstack-swarm/references/library-catalog.json').read_text())
        selected = {row['installed_name'] for row in catalog['skills']}
        mapping = json.loads((ROOT / 'library/workflow-foundations.json').read_text())
        self.assertEqual(len(mapping['workflows']), 13)
        for row in mapping['workflows']:
            self.assertTrue((ROOT / 'skills' / row['workflow'] / 'SKILL.md').is_file())
            self.assertTrue(row['based_on'])
            for name in row['based_on']:
                self.assertIn(name, selected)
                self.assertTrue((ROOT / 'skills' / name / 'SKILL.md').is_file())
        self.assertEqual(len(selected), 147)
        self.assertEqual(len(list((ROOT / 'skills').glob('*/SKILL.md'))), 160)

    def test_manifests_and_names(self):
        for client in ['cursor', 'claude', 'codex']:
            data = json.loads((ROOT / ('.' + client + '-plugin') / 'plugin.json').read_text())
            self.assertEqual(data['name'], 'opstack')
            self.assertTrue((ROOT / data['skills']).is_dir())
        for skill in (ROOT / 'skills').glob('*/SKILL.md'):
            self.assertTrue(installer.domain_skill_available(ROOT / 'skills', skill.parent.name), skill.parent.name)


if __name__ == '__main__':
    unittest.main()
