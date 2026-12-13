"""Shared, secure handling of development fallback secrets.

Development secrets are persisted in files under the system temp directory
at predictable paths. To avoid other local users picking up (or pre-placing)
those files, an existing file is only reused when it is a regular file owned
by the current user and not group/world accessible.

When the predictable file exists but is rejected (wrong owner/mode, symlink,
empty, ...), exclusive creation there fails. Returning a freshly generated
ephemeral secret in that case would give every caller a *different* key --
e.g. ``main.py`` would store one JWT key in the app config while
``routes/auth.py`` signed tokens with another, and dashboard authentication
would reject them. So rejected-file cases fall back to a shared, per-user
private directory (mode 0700) under the temp directory, and if no shared
secret can be established there either, this module raises
:class:`DevSecretPersistenceError` with an actionable message instead of
returning independent keys.
"""

import os
import stat
import tempfile
import time

_DEV_SECRET_FILE_MODE = stat.S_IRUSR | stat.S_IWUSR
_DEV_SECRET_DIR_MODE = stat.S_IRWXU
_DEV_SECRET_FORBIDDEN_MODE_BITS = stat.S_IRWXG | stat.S_IRWXO
_IS_POSIX = os.name == 'posix'


def _get_current_uid():
    """Return the current user id, or None on platforms without one.

    ``os.geteuid``/``os.getuid`` are Unix-only; Windows has neither. There the
    temp directory is already per-user, so callers can omit the uid suffix.
    """
    for attr in ('geteuid', 'getuid'):
        getter = getattr(os, attr, None)
        if getter is not None:
            return getter()
    return None


def _is_owned_by_current_user(st) -> bool:
    """Return True if ``st`` belongs to the current user (always on Windows)."""
    uid = _get_current_uid()
    return uid is None or st.st_uid == uid


def _has_forbidden_mode_bits(st) -> bool:
    """Return True if ``st`` is group/world accessible.

    Windows has no POSIX ownership/permission bits to enforce here.
    """
    return _IS_POSIX and bool(stat.S_IMODE(st.st_mode) & _DEV_SECRET_FORBIDDEN_MODE_BITS)

# Secrets already established (read from a secure file or persisted by this
# process), keyed by (name, primary path, fallback path) so that every caller
# in this process -- main.py and routes/auth.py alike -- sees the same key.
_secret_cache = {}


class DevSecretPersistenceError(RuntimeError):
    """Raised when no shared, secure development secret can be established."""


def get_dev_secret_file_path(name: str) -> str:
    """Return the predictable path of the dev secret file for ``name``."""
    return os.path.join(tempfile.gettempdir(), f'.openlearnx_dev_{name}')


def get_dev_fallback_secret_dir_path() -> str:
    """Return the per-user private directory holding fallback secrets."""
    uid = _get_current_uid()
    suffix = f'_{uid}' if uid is not None else ''
    return os.path.join(tempfile.gettempdir(), f'.openlearnx_dev_secrets{suffix}')


def _get_fallback_secret_file_path(name: str) -> str:
    return os.path.join(get_dev_fallback_secret_dir_path(), f'.openlearnx_dev_{name}')


def _is_secure_secret_file(path: str) -> bool:
    """Return True if ``path`` is a regular file owned by the current user
    with no group/world access."""
    try:
        st = os.lstat(path)
    except OSError:
        return False
    if not stat.S_ISREG(st.st_mode):
        return False
    if not _is_owned_by_current_user(st):
        return False
    if _has_forbidden_mode_bits(st):
        return False
    return True


def _read_secret_from_path(path: str):
    """Read ``path`` only if the opened file itself is a secure secret file.

    Opening with ``O_NOFOLLOW`` and validating the descriptor with
    ``fstat()`` closes the race between a pathname check and the read, so a
    symlink swapped in at the final path component cannot redirect the read.
    Parent directories still need descriptor-anchored traversal.
    """
    flags = os.O_RDONLY | getattr(os, 'O_NOFOLLOW', 0)
    try:
        fd = os.open(path, flags)
    except OSError:
        return None
    with os.fdopen(fd, 'r') as f:
        try:
            st = os.fstat(f.fileno())
        except OSError:
            return None
        if not stat.S_ISREG(st.st_mode):
            return None
        if not _is_owned_by_current_user(st):
            return None
        if _has_forbidden_mode_bits(st):
            return None
        try:
            value = f.read().strip()
        except OSError:
            return None
    return value or None


def _wait_for_secret(path: str, attempts: int = 20, delay: float = 0.01):
    """Poll briefly for a concurrently-created secure file to be filled."""
    for _ in range(attempts):
        secret = _read_secret_from_path(path)
        if secret is not None:
            return secret
        if not _is_secure_secret_file(path):
            return None
        time.sleep(delay)
    return _read_secret_from_path(path)


def _create_secret_at_path(path: str, secret: str) -> bool:
    """Create the secret file with mode 0600, atomically (O_EXCL).

    Returns False if the file already exists (or cannot be created).
    """
    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL
    # Refuse to follow a pre-placed symlink at the destination.
    flags |= getattr(os, 'O_NOFOLLOW', 0)
    try:
        fd = os.open(path, flags, _DEV_SECRET_FILE_MODE)
    except OSError:
        return False
    try:
        with os.fdopen(fd, 'w') as f:
            f.write(secret)
            f.flush()
            try:
                os.fsync(f.fileno())
            except OSError:
                pass
    except Exception:
        # We created this file exclusively; do not leave a partial secret.
        try:
            os.unlink(path)
        except OSError:
            pass
        return False
    return True


def read_dev_fallback_secret(name: str):
    """Return the persisted secret for ``name`` if the file is secure.

    Returns None when the file does not exist or is not owned by the current
    user / is group or world accessible.
    """
    return _read_secret_from_path(get_dev_secret_file_path(name))


def create_dev_fallback_secret_file(name: str, secret: str) -> bool:
    """Create the secret file with mode 0600, atomically (O_EXCL).

    Returns False if the file already exists (or cannot be created).
    """
    return _create_secret_at_path(get_dev_secret_file_path(name), secret)


def _persistence_error(name: str, primary_path: str, fallback_path: str, reason: str):
    return DevSecretPersistenceError(
        f"Could not establish a shared development secret for {name!r}: {reason}. "
        f"The predictable file {primary_path!r} is not usable (it must be a "
        f"regular file owned by the current user with mode 0600 containing the "
        f"secret) and the secure fallback file {fallback_path!r} could not be "
        f"used either. Remove or fix the insecure file (e.g. 'chmod 0600 "
        f"{primary_path}' if you own it, or delete it and any pre-existing "
        f"file/symlink at the fallback location), or set the corresponding "
        f"environment variable (e.g. JWT_SECRET_KEY, SECRET_KEY, ADMIN_TOKEN) "
        f"instead of using the development fallback."
    )


def _ensure_secure_fallback_dir(dir_path: str, name: str, primary_path: str, fallback_path: str) -> None:
    """Create/verify the per-user private fallback directory (mode 0700)."""
    created = False
    try:
        os.mkdir(dir_path, _DEV_SECRET_DIR_MODE)
        created = True
    except FileExistsError:
        pass
    except OSError as exc:
        raise _persistence_error(
            name, primary_path, fallback_path,
            f"cannot create fallback directory {dir_path!r} ({exc})",
        ) from exc
    try:
        st = os.lstat(dir_path)
    except OSError as exc:
        raise _persistence_error(
            name, primary_path, fallback_path,
            f"cannot stat fallback directory {dir_path!r} ({exc})",
        ) from exc
    if not stat.S_ISDIR(st.st_mode):
        raise _persistence_error(
            name, primary_path, fallback_path,
            f"fallback location {dir_path!r} exists but is not a directory",
        )
    # A directory we just created cannot have been pre-placed by anyone
    # else; only a pre-existing one needs the ownership check.
    if not created and not _is_owned_by_current_user(st):
        raise _persistence_error(
            name, primary_path, fallback_path,
            f"fallback directory {dir_path!r} is owned by another user",
        )
    if _has_forbidden_mode_bits(st):
        # We own it, so tightening its permissions is safe.
        try:
            os.chmod(dir_path, _DEV_SECRET_DIR_MODE)
        except OSError as exc:
            raise _persistence_error(
                name, primary_path, fallback_path,
                f"cannot restrict fallback directory {dir_path!r} to mode 0700 ({exc})",
            ) from exc
        st = os.lstat(dir_path)
        if _has_forbidden_mode_bits(st):
            raise _persistence_error(
                name, primary_path, fallback_path,
                f"fallback directory {dir_path!r} remains group/world accessible",
            )


def _get_or_create_fallback_secret(name: str, primary_path: str) -> str:
    """Return the shared secret persisted in the secure fallback location.

    Raises :class:`DevSecretPersistenceError` if no shared secret can be
    established there.
    """
    fallback_path = _get_fallback_secret_file_path(name)
    dir_path = get_dev_fallback_secret_dir_path()
    # Validate/repair the directory before trusting any file inside it: a
    # group/world-writable or symlinked directory makes its contents unsafe.
    _ensure_secure_fallback_dir(dir_path, name, primary_path, fallback_path)
    secret = _wait_for_secret(fallback_path) if _is_secure_secret_file(fallback_path) else None
    if secret is not None:
        return secret
    # Another process may have won the race while we ensured the directory.
    secret = _read_secret_from_path(fallback_path)
    if secret is not None:
        return secret
    generated = os.urandom(32).hex()
    if _create_secret_at_path(fallback_path, generated):
        return generated
    # Lost the race (or a pre-placed insecure file is in the way): reuse the
    # winner's secret if it is secure, otherwise fail rather than diverge.
    secret = _wait_for_secret(fallback_path)
    if secret is not None:
        return secret
    raise _persistence_error(
        name, primary_path, fallback_path,
        "a file already exists at the fallback location but is not a secure "
        "0600 file owned by the current user",
    )


def get_dev_fallback_secret(name: str) -> str:
    """Return the persistent dev secret for ``name``, creating it if needed.

    An existing predictable file is only used when it is owned by the current
    user and has no group/world access (valid 0600 files are reused as
    before). When that file is rejected, a shared secret is established in a
    per-user private fallback directory instead of returning a new ephemeral
    key per call. If no shared secret can be established, raises
    :class:`DevSecretPersistenceError`.
    """
    primary_path = get_dev_secret_file_path(name)
    fallback_path = _get_fallback_secret_file_path(name)
    cache_key = (name, primary_path, fallback_path)
    cached = _secret_cache.get(cache_key)
    if cached is not None:
        return cached

    secret = read_dev_fallback_secret(name)
    if secret is not None:
        _secret_cache[cache_key] = secret
        return secret

    if not os.path.lexists(primary_path):
        generated = os.urandom(32).hex()
        if _create_secret_at_path(primary_path, generated):
            _secret_cache[cache_key] = generated
            return generated
        # Lost a creation race: reuse the winner's secret if it is secure.
        secret = _wait_for_secret(primary_path)
        if secret is not None:
            _secret_cache[cache_key] = secret
            return secret
        # Otherwise the file now at the predictable path is not usable;
        # fall through to the shared fallback location.

    secret = _get_or_create_fallback_secret(name, primary_path)
    _secret_cache[cache_key] = secret
    return secret
