"""Single source of truth for the version the backend reports.

Keep in sync with ``frontend/package.json`` (npm package and Docker image tag
come from the same release tag). ``backend/test_version_consistency.py``
fails if they drift apart.
"""

__version__ = "3.0.2"
