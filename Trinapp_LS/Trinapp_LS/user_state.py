"""Saves each user's personal data automatically.

The pages (Notes, Grades, Calendar, Home...) keep their data in st.session_state, which
is empty again after a reload and is not tied to an account. This module copies the keys
listed in PERSISTED_KEYS to the database, per user, and loads them back at login. The
pages themselves need no change: they only have to call require_login() (see auth.py).

To make another page's data persistent, add its session_state key to PERSISTED_KEYS.
Values must be JSON-like (text, numbers, lists, dicts) or dates, which are handled here.
"""

import json
import logging
from datetime import date, datetime

import db
import streamlit as st

PERSISTED_KEYS = ("notes", "grades", "stats_config", "events", "settings")

_SNAPSHOT = "_saved_snapshot"  # each key as last saved (JSON text), to detect changes
_LOADED_FOR = "_state_loaded_for"  # id of the user whose data is currently loaded


def _encode(obj):
    """Make dates storable in JSON by tagging them."""
    if isinstance(obj, datetime):
        return {"__datetime__": obj.isoformat()}
    if isinstance(obj, date):
        return {"__date__": obj.isoformat()}
    if isinstance(obj, dict):
        return {str(k): _encode(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [_encode(v) for v in obj]
    return obj


def _decode(obj):
    """Turn tagged dates back into date / datetime objects."""
    if isinstance(obj, dict):
        if set(obj) == {"__datetime__"}:
            return datetime.fromisoformat(obj["__datetime__"])
        if set(obj) == {"__date__"}:
            return date.fromisoformat(obj["__date__"])
        return {k: _decode(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [_decode(v) for v in obj]
    return obj


def _dump(value):
    return json.dumps(_encode(value), default=str, sort_keys=True, ensure_ascii=False)


def restore(user):
    """Load this user's saved data into session_state (once per login)."""
    if st.session_state.get(_LOADED_FOR) == user["id"]:
        return
    snapshot = {}
    for key in PERSISTED_KEYS:
        value = db.get_user_data(user["id"], key)
        if value is not None:
            st.session_state[key] = _decode(value)
        snapshot[key] = _dump(st.session_state[key]) if key in st.session_state else None
    st.session_state[_SNAPSHOT] = snapshot
    st.session_state[_LOADED_FOR] = user["id"]


def sync(user):
    """Save whatever changed since the last run. Called at the start of every run, so
    a change made before st.rerun() is stored as soon as the page reloads."""
    snapshot = st.session_state.setdefault(_SNAPSHOT, {})
    for key in PERSISTED_KEYS:
        if key not in st.session_state:
            continue
        try:
            dumped = _dump(st.session_state[key])
            if dumped != snapshot.get(key):
                db.set_user_data(user["id"], key, json.loads(dumped))
                snapshot[key] = dumped
        except Exception:  # keep the page usable; the save is retried on the next run
            logging.getLogger(__name__).exception("Could not save %r", key)
            st.toast("Your changes could not be saved.")
