"""Verify the dated reading copies without changing calculation snapshots."""

import hashlib
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
COPIES = ROOT / 'supplements'


class CurrentReadingCopies(unittest.TestCase):
    def test_exports_match_manifest(self):
        manifest = json.loads((COPIES / 'manifest.json').read_text())
        self.assertEqual(manifest['export_date'], '2026-11-24')
        self.assertEqual(len(manifest['files']), 3)
        self.assertEqual([r['tables'] for r in manifest['files']], [2, 11, 1])
        for item in manifest['files']:
            data = (COPIES / item['export']).read_bytes()
            self.assertEqual(hashlib.sha256(data).hexdigest(), item['export_sha256'])
            self.assertEqual(item['comments_and_revisions'], 0)
            self.assertNotIn('/Users/', data.decode())
            self.assertNotIn('docs.google.com', data.decode())

    def test_navigation_and_population_distinction(self):
        readme = (ROOT / 'README.md').read_text()
        self.assertIn('supplements/README.md', readme)
        self.assertIn('248 factors', readme)
        self.assertIn('244-factor reassessment', readme)
        historical = (ROOT / 'docs/rsv2_factor_inputs.md').read_text()
        self.assertIn('scripts/reproduce.py --historical --include-rsv1-human', historical)

    def test_current_checklist_has_no_obsolete_draft_status(self):
        checklist = (COPIES / 'grras_checklist.md').read_text()
        for phrase in ['abstract not yet drafted', 'Introduction not yet drafted',
                       'Discussion not yet drafted', 'Repository access for reviewers and readers must be confirmed']:
            self.assertNotIn(phrase, checklist)
        self.assertIn('The repository is publicly accessible', checklist)

    def test_current_supplements_keep_analysis_version_distinction(self):
        methods = (COPIES / 'supplementary_methods.md').read_text()
        results = (COPIES / 'supplementary_results.md').read_text()
        self.assertIn('248 independent factors', methods)
        self.assertIn('244 existing factor-reviewer units', methods)
        self.assertIn('0.315 (0.220 to 0.410)', results)
        self.assertIn('0.320 (0.224 to 0.417)', results)
        self.assertIn('revisions/20261107 in the reproducibility repository', results)
        self.assertFalse((ROOT / 'manuscript-supplements/20261118/Supplementary_Results.md').exists())


if __name__ == '__main__':
    unittest.main()
