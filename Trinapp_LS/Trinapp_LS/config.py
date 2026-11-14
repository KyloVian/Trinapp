"""Settings of the app: read from environment variables first, then from
.streamlit/secrets.toml.

Purpose: everything that depends on the server (database address, file storage,
keys) is a setting and never written in the code. Moving the app to another host
means changing these values only.

Main function: cfg(name, default=None)
Order of lookup: environment variable, then Streamlit secrets, then the default.
An empty value counts as not set. If there is no secrets.toml, it returns the
default instead of crashing.

Settings:
- DATABASE_URL: where accounts and file records are stored (default: local SQLite
  file trinapp.db).
- TRINAPP_STORAGE: where the files are stored, "local" (default) or "s3".
- TRINAPP_FOLDER_DIR: local mode only, folder on disk (default: Folder next to the code).
- S3_BUCKET, S3_ENDPOINT_URL, S3_ACCESS_KEY, S3_SECRET_KEY, S3_REGION: any
  S3-compatible bucket (Supabase Storage here).

Used by: db.py (DATABASE_URL) and storage.py (TRINAPP_STORAGE and the S3 settings).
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
