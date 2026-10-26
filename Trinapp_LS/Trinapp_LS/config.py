"""Settings: read from environment variables first, then from .streamlit/secrets.toml.

Everything that depends on the server (database address, file storage, keys) is a
setting, never written in the code. Moving the app to another server means
changing these values only:

    DATABASE_URL         where accounts and file info are stored
                         (default: a local SQLite file, trinapp.db)
    TRINAPP_STORAGE      where the files are stored: "local" (default) or "s3"
    TRINAPP_FOLDER_DIR   local mode: folder on disk (default: <project>/Folder)
    S3_BUCKET, S3_ENDPOINT_URL, S3_ACCESS_KEY, S3_SECRET_KEY, S3_REGION
                         s3 mode: any S3-compatible bucket
"""

import os

import streamlit as st


def cfg(name, default=None):
    value = os.getenv(name)
    if value:
        return value
    try:
        return st.secrets.get(name, default)
    except Exception:  # no secrets.toml
        return default
