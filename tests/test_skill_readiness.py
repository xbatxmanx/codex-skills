import contextlib
import io
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import check_skill_readiness as readiness


class SkillReadinessTests(unittest.TestCase):
    def run_readiness(self, skill):
        with contextlib.redirect_stdout(io.StringIO()) as out:
            with contextlib.redirect_stderr(io.StringIO()) as err:
                rc = readiness.main([skill])
        return rc, out.getvalue(), err.getvalue()

    def test_inventory_covers_catalog(self):
        text = (readiness.ROOT / "docs/DEPENDENCIES.md").read_text(encoding="utf-8")
        entries = readiness.inventory(text)
        folders = {path.parent.name for path in readiness.ROOT.glob("skills/*/SKILL.md")}
        self.assertEqual(set(entries), folders)

    def test_no_listed_missing_paths_is_not_a_runtime_pass(self):
        rc, out, err = self.run_readiness("ai-shark-tank-council")
        self.assertEqual((rc, err), (0, ""))
        self.assertIn("not checked", out)

    def test_missing_dependencies_block_standalone_readiness(self):
        rc, out, err = self.run_readiness("assess-patch-risk")
        self.assertEqual((rc, err), (1, ""))
        self.assertIn("external or missing paths listed (2)", out)

    def test_unknown_skill_is_reported(self):
        rc, out, err = self.run_readiness("not-a-catalog-skill")
        self.assertEqual((rc, out), (2, ""))
        self.assertIn("Unknown skill", err)

    def test_duplicate_or_unrecognized_rows_are_rejected(self):
        cases = ("## skill\n## skill", "## skill\n| `file` | Unknown |")
        for value in cases:
            with self.subTest(value=value), self.assertRaises(ValueError):
                readiness.inventory(value)
