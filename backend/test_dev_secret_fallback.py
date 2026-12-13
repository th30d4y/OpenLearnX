"""Tests for GH #1050: development fallback secrets must be owned by the
current user and must not be group/world accessible."""
import os
import stat
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import utils.dev_secrets as dev


class DevFallbackSecretTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self._patcher = mock.patch('tempfile.gettempdir', return_value=self.tmp)
        self._patcher.start()
        self.addCleanup(self._patcher.stop)
        self.name = 'test_secret'

    def secret_path(self, name=None):
        return dev.get_dev_secret_file_path(name or self.name)

    def test_creates_secure_file_and_reuses_it(self):
        s1 = dev.get_dev_fallback_secret(self.name)
        self.assertRegex(s1, r'^[0-9a-f]{64}$')
        path = self.secret_path()
        self.assertTrue(os.path.isfile(path))
        st = os.stat(path)
        self.assertEqual(stat.S_IMODE(st.st_mode), 0o600)
        with open(path) as f:
            self.assertEqual(f.read().strip(), s1)
        # Second call must reuse the persisted secret.
        s2 = dev.get_dev_fallback_secret(self.name)
        self.assertEqual(s1, s2)

    def test_rejects_world_readable_existing_file(self):
        path = self.secret_path()
        with open(path, 'w') as f:
            f.write('attacker-chosen-secret')
        os.chmod(path, 0o644)
        s = dev.get_dev_fallback_secret(self.name)
        self.assertNotEqual(s, 'attacker-chosen-secret')
        self.assertRegex(s, r'^[0-9a-f]{64}$')

    def test_rejects_wrong_owner(self):
        path = self.secret_path()
        with open(path, 'w') as f:
            f.write('attacker-chosen-secret')
        os.chmod(path, 0o600)
        with mock.patch('os.geteuid', return_value=1234):
            s = dev.get_dev_fallback_secret(self.name)
        self.assertNotEqual(s, 'attacker-chosen-secret')
        with open(path) as f:
            self.assertEqual(f.read().strip(), 'attacker-chosen-secret')

    def test_rejects_symlink(self):
        target = os.path.join(self.tmp, 'target')
        with open(target, 'w') as f:
            f.write('symlink-secret')
        os.symlink(target, self.secret_path())
        s = dev.get_dev_fallback_secret(self.name)
        self.assertNotEqual(s, 'symlink-secret')

    def test_single_implementation_in_main_and_auth(self):
        root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        with open(os.path.join(root, 'backend', 'main.py')) as f:
            main_src = f.read()
        with open(os.path.join(root, 'backend', 'routes', 'auth.py')) as f:
            auth_src = f.read()
        self.assertIn('from utils.dev_secrets import', main_src)
        # auth.py must not establish its own key: it signs/verifies with the
        # JWT_SECRET_KEY that main.py put in the Flask app config.
        self.assertIn('current_app.config["JWT_SECRET_KEY"]', auth_src)
        self.assertNotIn("os.getenv('JWT_SECRET_KEY') or os.getenv('JWT_SECRET')", auth_src)
        # The duplicated file-handling logic must be gone.
        self.assertNotIn('O_CREAT | os.O_TRUNC', auth_src)
        self.assertNotIn("os.O_WRONLY | os.O_CREAT | os.O_TRUNC", auth_src)


if __name__ == '__main__':
    unittest.main()
