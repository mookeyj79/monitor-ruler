"""Tests for install and uninstall, in a throwaway home folder (no display needed)."""

import os
import shutil
import subprocess
import sys
import tempfile
import unittest

SCRIPT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "monitor-ruler")


class Install(unittest.TestCase):
    def setUp(self):
        self.home = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.home)
        self.clone = os.path.join(self.home, "clone", "monitor-ruler")
        os.makedirs(os.path.dirname(self.clone))
        shutil.copy(SCRIPT, self.clone)
        self.dest = os.path.join(self.home, ".local", "bin", "monitor-ruler")
        self.entry = os.path.join(self.home, ".config", "autostart", "monitor-ruler-warp.desktop")

    def run_it(self, *args, script=None):
        env = {"HOME": self.home, "PATH": os.environ["PATH"]}
        return subprocess.run([sys.executable, script or self.clone, *args],
                              env=env, capture_output=True, text=True)

    def write(self, path, text):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w") as f:
            f.write(text)

    def test_works_after_the_clone_is_deleted(self):
        self.assertEqual(self.run_it("install").returncode, 0)
        shutil.rmtree(os.path.dirname(self.clone))
        self.assertFalse(os.path.islink(self.dest))
        self.assertTrue(os.access(self.dest, os.X_OK))
        self.assertEqual(self.run_it("help", script=self.dest).returncode, 0)

    def test_installing_again_updates_the_copy(self):
        self.run_it("install")
        with open(self.clone, "a") as f:
            f.write("# newer\n")
        self.assertIn("Updated", self.run_it("install").stdout)
        with open(self.dest) as f:
            self.assertTrue(f.read().endswith("# newer\n"))

    def test_replaces_the_link_older_versions_made(self):
        os.makedirs(os.path.dirname(self.dest))
        for target in (self.clone, os.path.join(self.home, "gone", "monitor-ruler")):
            os.symlink(target, self.dest)
            self.assertEqual(self.run_it("install").returncode, 0)
            self.assertFalse(os.path.islink(self.dest))
            os.remove(self.dest)
        self.assertTrue(os.path.exists(self.clone))

    def test_leaves_another_program_alone(self):
        self.write(self.dest, "#!/bin/sh\n")
        for command in ("install", "uninstall"):
            self.assertNotEqual(self.run_it(command).returncode, 0)
        with open(self.dest) as f:
            self.assertEqual(f.read(), "#!/bin/sh\n")

    def test_login_entry_moves_to_the_copy(self):
        self.write(self.entry, f'[Desktop Entry]\nExec="{self.clone}" warp\n')
        self.run_it("install")
        with open(self.entry) as f:
            self.assertIn(f'Exec="{self.dest}" warp\n', f.read())

    def test_install_adds_no_login_entry(self):
        self.run_it("install")
        self.assertFalse(os.path.exists(self.entry))

    def test_uninstall_keeps_the_measurement(self):
        config = os.path.join(self.home, ".config", "monitor-ruler", "config.json")
        self.write(config, "{}")
        self.write(self.entry, "")
        self.run_it("install")
        self.assertEqual(self.run_it("uninstall", script=self.dest).returncode, 0)
        self.assertFalse(os.path.exists(self.dest))
        self.assertFalse(os.path.exists(self.entry))
        self.assertTrue(os.path.exists(config))


if __name__ == "__main__":
    unittest.main()
