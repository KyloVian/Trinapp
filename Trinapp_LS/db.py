"""Database layer: accounts, who uploaded which file, and per-user data.

Purpose: the only module that talks to the database. It works with SQLite (local
file trinapp.db, the default) or PostgreSQL (Neon). Set DATABASE_URL to switch.
PostgreSQL needs the package psycopg[binary].

Tables:
- users: id, e-mail, username, password hash, creation date.
- files: folder, name, size, uploader and date. Only the information about a file is
  here; its content is stored by storage.py.
- user_data: one JSON value per user and key, used by every other page (grades,
  calendar, settings...).

How it works:
- get_engine() creates the connection once (cached) and creates the tables on the
  first run.
- Passwords are never stored in clear text: scrypt with a random salt, compared in
  constant time.
- Dates are stored in UTC.

Functions used by other modules:
- create_user(email, username, password): creates an account, raises ValueError
  with a readable message if invalid or already taken.
- check_login(email, password): returns the user or None.
- list_files(folder), file_exists(folder, name), add_file(folder, name, size,
  uploader_id), count_files_under(folder).
- delete_file(folder, name, user_id): deletes the record only if this user
  uploaded the file.
- get_user_data(user_id, key, default) and set_user_data(user_id, key, value):
  read and save any JSON-compatible value for a user.
"""

import hashlib
import hmac
import json
import re
import secrets
from datetime import datetime, timezone
from pathlib import Path

import streamlit as st
from config import cfg
from sqlalchemy import (
    BigInteger, Column, DateTime, ForeignKey, Integer, MetaData, String, Table, Text,
    UniqueConstraint, create_engine, delete, func, insert, select,
)
from sqlalchemy.exc import IntegrityError

metadata = MetaData()

users = Table(
    "users", metadata,
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column("email", String(255), unique=True, nullable=False),
    Column("username", String(40), unique=True, nullable=False),
    Column("password_hash", String(255), nullable=False),
    Column("created_at", DateTime(timezone=True), nullable=False),
)

files = Table(
    "files", metadata,
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column("folder", String(1000), nullable=False, index=True),  # e.g. "Lagrange (2025-2029)/Semester 3"
    Column("name", String(255), nullable=False),
    Column("size", BigInteger),
    Column("uploader_id", Integer, ForeignKey("users.id"), nullable=False),
    Column("created_at", DateTime(timezone=True), nullable=False),
    UniqueConstraint("folder", "name"),
)

# Free-form storage for every other page (grades, notes, calendar...): one JSON value per user and key
user_data = Table(
    "user_data", metadata,
    Column("user_id", Integer, ForeignKey("users.id"), primary_key=True),
    Column("key", String(100), primary_key=True),
    Column("value", Text, nullable=False),
)


@st.cache_resource
def get_engine():
    url = cfg("DATABASE_URL") or f"sqlite:///{Path(__file__).resolve().parent / 'trinapp.db'}"
    if url.startswith("postgres://"):  # old-style address given by some hosts
        url = url.replace("postgres://", "postgresql://", 1)
    engine = create_engine(url, pool_pre_ping=True)
    metadata.create_all(engine)  # creates the tables on first run
    return engine


def _now():
    return datetime.now(timezone.utc)


def _utc(dt):
    """SQLite returns naive datetimes: they are UTC."""
    return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)


# --------------------------------------------------------------------------
# Accounts
# --------------------------------------------------------------------------

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
USERNAME_RE = re.compile(r"^[A-Za-z0-9._-]{3,20}$")
SCRYPT = {"n": 2**14, "r": 8, "p": 1}


def _hash_password(password, salt=None):
    salt = salt or secrets.token_bytes(16)
    digest = hashlib.scrypt(password.encode(), salt=salt, **SCRYPT)
    return f"scrypt${salt.hex()}${digest.hex()}"


def _check_password(password, stored):
    try:
        _, salt, digest = stored.split("$")
        expected = hashlib.scrypt(password.encode(), salt=bytes.fromhex(salt), **SCRYPT)
        return hmac.compare_digest(expected.hex(), digest)
    except ValueError:
        return False


def create_user(email, username, password):
    """Create an account and return it as a dict. Raises ValueError with a readable message."""
    email, username = email.strip().lower(), username.strip()
    if not EMAIL_RE.match(email):
        raise ValueError("Invalid e-mail address.")
    if not USERNAME_RE.match(username):
        raise ValueError("Username: 3–20 characters, letters, digits, . _ -")
    if len(password) < 8:
        raise ValueError("Password must have at least 8 characters.")
    try:
        with get_engine().begin() as conn:
            result = conn.execute(insert(users).values(
                email=email, username=username,
                password_hash=_hash_password(password), created_at=_now(),
            ))
            user_id = result.inserted_primary_key[0]
    except IntegrityError:
        raise ValueError("This e-mail or username is already taken.") from None
    return {"id": user_id, "email": email, "username": username}


def check_login(email, password):
    """Return the user as a dict if the credentials are right, else None."""
    with get_engine().connect() as conn:
        row = conn.execute(select(users).where(users.c.email == email.strip().lower())).mappings().first()
    if row and _check_password(password, row["password_hash"]):
        return {"id": row["id"], "email": row["email"], "username": row["username"]}
    return None


# --------------------------------------------------------------------------
# Files (who added what; the file contents live in storage.py)
# --------------------------------------------------------------------------


def list_files(folder):
    query = (
        select(files, users.c.username.label("uploader"))
        .select_from(files.join(users, files.c.uploader_id == users.c.id))
        .where(files.c.folder == folder)
        .order_by(files.c.created_at.desc())
    )
    with get_engine().connect() as conn:
        rows = [dict(r) for r in conn.execute(query).mappings()]
    for r in rows:
        r["created_at"] = _utc(r["created_at"])
    return rows


def file_exists(folder, name):
    query = select(files.c.id).where(files.c.folder == folder, files.c.name == name)
    with get_engine().connect() as conn:
        return conn.execute(query).first() is not None


def add_file(folder, name, size, uploader_id):
    try:
        with get_engine().begin() as conn:
            conn.execute(insert(files).values(
                folder=folder, name=name, size=size, uploader_id=uploader_id, created_at=_now()
            ))
    except IntegrityError:
        raise ValueError("A file with this name already exists here.") from None


def delete_file(folder, name, user_id):
    """Delete the record only if this user added the file. Returns True if deleted."""
    with get_engine().begin() as conn:
        result = conn.execute(delete(files).where(
            files.c.folder == folder, files.c.name == name, files.c.uploader_id == user_id
        ))
    return result.rowcount > 0


def count_files_under(folder):
    """Number of files in this folder and in all its sub-folders."""
    query = select(func.count()).select_from(files).where(
        (files.c.folder == folder) | files.c.folder.startswith(f"{folder}/", autoescape=True)
    )
    with get_engine().connect() as conn:
        return conn.execute(query).scalar()


# --------------------------------------------------------------------------
# Per-user data for the other pages
# --------------------------------------------------------------------------


def get_user_data(user_id, key, default=None):
    query = select(user_data.c.value).where(user_data.c.user_id == user_id, user_data.c.key == key)
    with get_engine().connect() as conn:
        row = conn.execute(query).first()
    return json.loads(row[0]) if row else default


def set_user_data(user_id, key, value):
    """Save any JSON-serialisable value (dict, list, number, text) for this user."""
    with get_engine().begin() as conn:
        conn.execute(delete(user_data).where(user_data.c.user_id == user_id, user_data.c.key == key))
        conn.execute(insert(user_data).values(
            user_id=user_id, key=key, value=json.dumps(value, ensure_ascii=False)
        ))
