"""Integrity-checked pickle loading for model artifacts.

Unpickling runs arbitrary code, so a tampered artifact is a code-execution
vector. `load_verified` only unpickles a file whose SHA-256 matches the digest
stored next to it in `<file>.sha256` (the digest file is produced when the
artifact is published). A missing or mismatching digest raises, and callers
fall back to their non-model code path.
"""
import hashlib
import hmac
import pickle


def _sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def load_verified(path):
    try:
        with open(f"{path}.sha256", "r", encoding="utf-8") as f:
            expected = f.read().split()[0].strip().lower()
    except (OSError, IndexError):
        raise ValueError(f"No integrity digest found for {path} ({path}.sha256)")
    if not hmac.compare_digest(_sha256(path), expected):
        raise ValueError(f"Integrity check failed for {path}")
    with open(path, "rb") as f:
        return pickle.load(f)
