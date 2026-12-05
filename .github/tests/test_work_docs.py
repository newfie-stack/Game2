"""Work-document privacy check blocks job files, contacts and credentials."""

import importlib.util
import tempfile
import unittest
from pathlib import Path

SPEC = importlib.util.spec_from_file_location(
    "check_work_docs", Path(__file__).resolve().parents[1] / "scripts" / "check_work_docs.py")
mod = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(mod)


class Privacy(unittest.TestCase):
    def scan(self, text, terms=()):
        with tempfile.TemporaryDirectory() as t:
            root = Path(t)
            (root / "doc.md").write_text(text, encoding="utf-8")
            return mod.check_privacy(root, list(terms))

    def test_real_coordinate_phone_and_email_flagged(self):
        self.assertTrue(self.scan("pin at 5792413.87 N, 460051.07 E"))
        self.assertTrue(self.scan("Office: (555) 010-0199"))
        self.assertTrue(self.scan("contact someone@company.ca"))

    def test_synthetic_values_pass(self):
        self.assertEqual(self.scan("control 500000.00, 6000000.00"), [])
        self.assertEqual(self.scan("author synthetic-account@example.invalid"), [])

    def test_secret_patterns_flagged(self):
        self.assertTrue(self.scan("-----BEGIN OPENSSH PRIVATE KEY-----"))


class ForbiddenFiles(unittest.TestCase):
    def test_job_file_types_flagged_and_allowlist_honoured(self):
        with tempfile.TemporaryDirectory() as t:
            root = Path(t)
            (root / "plan.dxf").write_text("0\n", encoding="utf-8")
            self.assertTrue(mod.check_forbidden_files(root, set()))
            self.assertEqual(mod.check_forbidden_files(root, {"plan.dxf"}), [])


class WholeRepository(unittest.TestCase):
    def test_repository_is_clean(self):
        self.assertEqual(mod.run_checks(mod.ROOT, []), [])


if __name__ == "__main__":
    unittest.main()
