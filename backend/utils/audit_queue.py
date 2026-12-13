"""Bounded background writes for request audit records."""

from concurrent.futures import ThreadPoolExecutor
from threading import BoundedSemaphore

_slots = BoundedSemaphore(128)
_executor = ThreadPoolExecutor(max_workers=1, thread_name_prefix="request-audit")


def enqueue_audit(write, document):
    if not _slots.acquire(blocking=False):
        return False
    try:
        future = _executor.submit(write, document)
    except RuntimeError:
        _slots.release()
        return False
    future.add_done_callback(lambda _: _slots.release())
    return True
