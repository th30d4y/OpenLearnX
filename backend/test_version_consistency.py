"""The backend-reported version, npm package version and changelog must agree.
Runs without Docker:  python -m unittest test_version_consistency -v
"""
import json
import os
import re
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _read(*parts):
    with open(os.path.join(ROOT, *parts), encoding="utf-8") as f:
        return f.read()


class VersionConsistency(unittest.TestCase):
    def test_backend_matches_npm_package(self):
        import sys
        sys.path.insert(0, os.path.join(ROOT, "backend"))
        from app_version import __version__

        npm_version = json.loads(_read("frontend", "package.json"))["version"]
        self.assertEqual(__version__, npm_version)

    def test_version_is_semver(self):
        from app_version import __version__
        self.assertRegex(__version__, r"^\d+\.\d+\.\d+$")

    def test_changelog_has_current_version_first(self):
        from app_version import __version__
        first = re.search(r"^## \[(\d+\.\d+\.\d+)\]", _read("CHANGELOG.md"), re.M)
        self.assertIsNotNone(first)
        self.assertEqual(first.group(1), __version__)

    def test_release_notes_file_exists(self):
        from app_version import __version__
        self.assertTrue(os.path.isfile(os.path.join(ROOT, f"RELEASE_NOTES_v{__version__}.md")))


if __name__ == "__main__":
    unittest.main()
