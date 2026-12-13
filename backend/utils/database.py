"""Shared PyMongo connection pooling for the synchronous API."""

from functools import lru_cache
from os import getenv

from pymongo import MongoClient


@lru_cache(maxsize=1)
def _client(uri):
    return MongoClient(
        uri,
        connect=False,
        serverSelectionTimeoutMS=5000,
        connectTimeoutMS=5000,
    )


def get_database(uri=None):
    uri = uri or getenv("MONGODB_URI", "mongodb://localhost:27017/")
    return _client(uri).get_default_database(default="openlearnx")
