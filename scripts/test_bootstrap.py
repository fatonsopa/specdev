import importlib.util
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SOURCE = Path(__file__).resolve().parent / "bootstrap.py"


def load(root):
    spec = importlib.util.spec_from_file_location("bootstrap_under_test", SOURCE)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    module.ROOT = root
    module.LOCK = root / "scripts" / "requirements-lock.txt"
    module.VENV = root / ".venv"
    module.PYTHON = module.VENV / "bin" / "python"
    module.STAMP = module.VENV / ".specdev-lock-sha256"
    return module


class BootstrapTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        (self.root / "scripts").mkdir()
        (self.root / "scripts" / "requirements-lock.txt").write_text("pyyaml==6.0.3\n")
        self.module = load(self.root)

    def tearDown(self):
        self.tmp.cleanup()

    def make_python(self, venv):
        (venv / "bin").mkdir(parents=True)
        (venv / "bin" / "python").write_text("")

    def test_missing_environment_is_not_current(self):
        self.assertFalse(self.module.current())

    def test_matching_stamp_is_current(self):
        self.make_python(self.module.VENV)
        self.module.STAMP.write_text(self.module.lock_digest() + "\n")
        self.assertTrue(self.module.current())

    def test_changed_lock_is_not_current(self):
        self.make_python(self.module.VENV)
        self.module.STAMP.write_text(self.module.lock_digest() + "\n")
        self.module.LOCK.write_text("pyyaml==6.0.2\n")
        self.assertFalse(self.module.current())

    def test_unstamped_folder_is_rebuilt(self):
        self.make_python(self.module.VENV)
        self.assertFalse(self.module.current())

    def test_unstamped_installer_link_is_kept(self):
        shared = self.root / "shared-venv"
        self.make_python(shared)
        os.symlink(shared, self.module.VENV, target_is_directory=True)
        self.assertTrue(self.module.current())

    def test_current_environment_runs_the_script_without_rebuilding(self):
        self.make_python(self.module.VENV)
        self.module.STAMP.write_text(self.module.lock_digest() + "\n")
        calls = []
        self.module.build = lambda: calls.append("build")
        self.module.os.execv = lambda path, argv: calls.append(argv)
        self.module.main(["scripts/<name>.py", "--flag"])
        self.assertEqual(calls, [[str(self.module.PYTHON), "scripts/<name>.py", "--flag"]])


if __name__ == "__main__":
    unittest.main()
