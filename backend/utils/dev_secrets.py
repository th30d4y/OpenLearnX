"""Shared, secure handling of development fallback secrets.

Development secrets are persisted in files under the system temp directory
at predictable paths. To avoid other local users picking up (or pre-placing)
those files, an existing file is only reused when it is a regular file owned
by the current user and not group/world accessible.
"""

import os
import stat
import tempfile

_DEV_SECRET_FILE_MODE = stat.S_IRUSR | stat.S_IWUSR
_DEV_SECRET_FORBIDDEN_MODE_BITS = stat.S_IRWXG | stat.S_IRWXO


def get_dev_secret_file_path(name: str) -> str:
    """Return the predictable path of the dev secret file for ``name``."""
    return os.path.join(tempfile.gettempdir(), f'.openlearnx_dev_{name}')


def _is_secure_secret_file(path: str) -> bool:
    """Return True if ``path`` is a regular file owned by the current user
    with no group/world access."""
    try:
        st = os.lstat(path)
    except OSError:
        return False
    if not stat.S_ISREG(st.st_mode):
        return False
    if st.st_uid != os.geteuid():
        return False
    if stat.S_IMODE(st.st_mode) & _DEV_SECRET_FORBIDDEN_MODE_BITS:
        return False
    return True


def read_dev_fallback_secret(name: str):
    """Return the persisted secret for ``name`` if the file is secure.

    Returns None when the file does not exist or is not owned by the current
    user / is group or world accessible.
    """
    path = get_dev_secret_file_path(name)
    if not _is_secure_secret_file(path):
        return None
    try:
        with open(path, 'r') as f:
            value = f.read().strip()
    except OSError:
        return None
    return value or None


def create_dev_fallback_secret_file(name: str, secret: str) -> bool:
    """Create the secret file with mode 0600, atomically (O_EXCL).

    Returns False if the file already exists (or cannot be created).
    """
    path = get_dev_secret_file_path(name)
    try:
        fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, _DEV_SECRET_FILE_MODE)
    except OSError:
        return False
    try:
        with os.fdopen(fd, 'w') as f:
            f.write(secret)
    except Exception:
        return False
    return True


def get_dev_fallback_secret(name: str) -> str:
    """Return the persistent dev secret for ``name``, creating it if needed.

    An existing file is only used when it is owned by the current user and
    has no group/world access. Otherwise a fresh secret is generated.
    """
    secret = read_dev_fallback_secret(name)
    if secret is None:
        secret = os.urandom(32).hex()
        try:
            if not create_dev_fallback_secret_file(name, secret):
                # A file exists at the predictable path but was not usable
                # (wrong owner/mode); the secret is returned ephemeral.
                pass
        except Exception:
            pass
    return secret
