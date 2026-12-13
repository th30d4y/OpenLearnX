"""Tests for GH #1050: development fallback secrets must be owned by the
current user and must not be group/world accessible, and rejected files must
not yield a different ephemeral key per call."""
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

    def fallback_path(self, name=None):
        return os.path.join(
            dev.get_dev_fallback_secret_dir_path(),
            f'.openlearnx_dev_{name or self.name}',
        )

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

    def test_reuses_valid_0600_existing_file(self):
        path = self.secret_path()
        with open(path, 'w') as f:
            f.write('valid-existing-secret')
        os.chmod(path, 0o600)
        s1 = dev.get_dev_fallback_secret(self.name)
        self.assertEqual(s1, 'valid-existing-secret')
        self.assertEqual(dev.get_dev_fallback_secret(self.name), s1)

    def test_rejects_world_readable_existing_file(self):
        path = self.secret_path()
        with open(path, 'w') as f:
            f.write('attacker-chosen-secret')
        os.chmod(path, 0o644)
        s1 = dev.get_dev_fallback_secret(self.name)
        self.assertNotEqual(s1, 'attacker-chosen-secret')
        self.assertRegex(s1, r'^[0-9a-f]{64}$')
        # Every caller must get the same key (persisted in the secure
        # fallback location), not a fresh ephemeral key per call.
        s2 = dev.get_dev_fallback_secret(self.name)
        self.assertEqual(s1, s2)
        self.assertTrue(os.path.isfile(self.fallback_path()))
        st = os.stat(self.fallback_path())
        self.assertEqual(stat.S_IMODE(st.st_mode), 0o600)
        with open(path) as f:
            self.assertEqual(f.read().strip(), 'attacker-chosen-secret')

    def test_rejects_wrong_owner(self):
        path = self.secret_path()
        with open(path, 'w') as f:
            f.write('attacker-chosen-secret')
        os.chmod(path, 0o600)
        real_is_secure = dev._is_secure_secret_file

        def fake_is_secure(p):
            # Simulate the predictable file belonging to another user while
            # leaving the (genuinely ours) fallback checks untouched.
            if os.path.abspath(p) == os.path.abspath(path):
                return False
            return real_is_secure(p)

        with mock.patch.object(dev, '_is_secure_secret_file', fake_is_secure):
            s1 = dev.get_dev_fallback_secret(self.name)
        self.assertNotEqual(s1, 'attacker-chosen-secret')
        self.assertRegex(s1, r'^[0-9a-f]{64}$')
        self.assertEqual(dev.get_dev_fallback_secret(self.name), s1)
        with open(path) as f:
            self.assertEqual(f.read().strip(), 'attacker-chosen-secret')

    def test_rejects_symlink(self):
        target = os.path.join(self.tmp, 'target')
        with open(target, 'w') as f:
            f.write('symlink-secret')
        os.symlink(target, self.secret_path())
        s1 = dev.get_dev_fallback_secret(self.name)
        self.assertNotEqual(s1, 'symlink-secret')
        self.assertRegex(s1, r'^[0-9a-f]{64}$')
        self.assertEqual(dev.get_dev_fallback_secret(self.name), s1)
        with open(target) as f:
            self.assertEqual(f.read().strip(), 'symlink-secret')

    def test_raises_actionable_error_when_no_shared_secret_can_be_established(self):
        # Rejected predictable file ...
        path = self.secret_path()
        with open(path, 'w') as f:
            f.write('attacker-chosen-secret')
        os.chmod(path, 0o644)
        # ... and the fallback directory is blocked by a regular file.
        with open(dev.get_dev_fallback_secret_dir_path(), 'w') as f:
            f.write('not-a-directory')
        with self.assertRaises(dev.DevSecretPersistenceError) as ctx:
            dev.get_dev_fallback_secret(self.name)
        message = str(ctx.exception)
        self.assertIn(path, message)
        self.assertIn('0600', message)
        # A second call must fail the same way rather than returning a
        # different ephemeral key.
        with self.assertRaises(dev.DevSecretPersistenceError):
            dev.get_dev_fallback_secret(self.name)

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
