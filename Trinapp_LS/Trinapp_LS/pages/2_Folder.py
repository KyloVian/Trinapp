"""Shared file browser for class, semester, subject, and course-material folders."""

import json
import os
from datetime import datetime
from pathlib import Path

import streamlit as st
from utils import setup

setup("2_Folder")

# --------------------------------------------------------------------------
# Configuration
# --------------------------------------------------------------------------

# Root of the shared binder, the same for every user of the app.
# Point it to a synced OneDrive folder with the TRINAPP_FOLDER_DIR environment
# variable, or edit the default below.
# Structure: <ROOT>/<class>/Semester <1-6>/<subject>/<any sub-folders>/<files>
BASE_DIR = Path(os.path.dirname(os.path.abspath(__file__)))
ROOT_NAME = "Folder"
ROOT = Path(os.getenv("TRINAPP_FOLDER_DIR", BASE_DIR.parent / ROOT_NAME))

CLASS_NAMES = [
    "Bernoulli", "Euler", "Merian", "Lambert", "Curie", "Balmer", "Pasteur", "Bessel",
    "Kepler", "Braun", "Pascal", "Planck", "Rousseau", "Pauli", "Hertz", "Carnot",
    "Tesla", "Voltaire", "Ampère", "Bloch", "Coulomb", "Descartes", "Eiffel", "Franklin",
    "Gauss", "Humboldt", "Joule", "Kelvin", "Lagrange", "Maxwell",
]
FIRST_YEAR = 1997  # Bernoulli (1997-2001); each following class starts one year later
CLASSES = [f"{n} ({FIRST_YEAR + i}-{FIRST_YEAR + i + 4})" for i, n in enumerate(CLASS_NAMES)]

SEMESTERS = [f"Semester {i}" for i in range(1, 7)]
META_FILE = ".meta.json"  # who uploaded which file, stored inside each folder

# --------------------------------------------------------------------------
# Helpers
# --------------------------------------------------------------------------


def ensure_structure():
    """Create the class folders (and their semesters) if they do not exist yet."""
    for c in CLASSES:
        for s in SEMESTERS:
            (ROOT / c / s).mkdir(parents=True, exist_ok=True)


def list_dirs(path):
    """Return visible child directories, excluding hidden metadata folders."""
    return [p.name for p in path.iterdir() if p.is_dir() and not p.name.startswith(".")]


def read_meta(folder):
    """Read uploader metadata, returning an empty mapping if it is absent or invalid."""
    path = folder / META_FILE
    if path.exists():
        try:
            return json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            return {}
    return {}


def write_meta(folder, meta):
    """Persist the uploader metadata for the files in a folder."""
    (folder / META_FILE).write_text(json.dumps(meta, indent=2, ensure_ascii=False), encoding="utf-8")


def clean_name(name):
    """Keep a plain name only: no path parts, no hidden or relative names."""
    name = Path(name).name.strip()
    return "" if name in ("", ".", "..") or name.startswith(".") else name


def go(path):
    """Navigate to a folder path and rerun the Streamlit page."""
    st.session_state.path = path
    st.rerun()


# --------------------------------------------------------------------------
# Navigation
# --------------------------------------------------------------------------

ROOT.mkdir(parents=True, exist_ok=True)
ensure_structure()

path = st.session_state.setdefault("path", [])
current = ROOT.joinpath(*path)
if not current.is_dir():  # folder removed or renamed outside the app
    go([])

# Breadcrumb navigation lets users jump back to any ancestor folder.
crumbs = [ROOT_NAME] + path
cols = st.columns(len(crumbs) + 1, gap="small")
for i, label in enumerate(crumbs):
    if cols[i].button(label, key=f"crumb_{i}", type="tertiary"):
        go(path[:i])

# Show the class list at the root; show the current folder's children elsewhere.
if not path:
    folders = list(reversed(CLASSES))  # newest class first
    folders += sorted(set(list_dirs(current)) - set(CLASSES))
else:
    folders = sorted(list_dirs(current))

if folders:
    grid = st.columns(3, gap="medium")
    for i, name in enumerate(folders):
        if grid[i % 3].button(name, key=f"dir_{i}", width="stretch"):
            go(path + [name])
else:
    st.caption("No sub-folders here.")

with st.popover("New folder"):
    new_name = st.text_input("Folder name", key="new_folder")
    if st.button("Create") and clean_name(new_name):
        (current / clean_name(new_name)).mkdir(exist_ok=True)
        st.rerun()

# --------------------------------------------------------------------------
# The root contains classes only, so file listings start one level below it.
# --------------------------------------------------------------------------

if not path:
    st.stop()

st.divider()

meta = read_meta(current)
files = sorted(
    (p for p in current.iterdir() if p.is_file() and not p.name.startswith(".")),
    key=lambda p: p.stat().st_mtime,
    reverse=True,
)

if not files:
    st.write("No files yet.")

for f in files:
    date = datetime.fromtimestamp(f.stat().st_mtime).strftime("%d.%m.%Y %H:%M")
    c_name, c_user, c_date, c_dl = st.columns([4, 2, 2, 1], vertical_alignment="center")
    c_name.write(f.name)
    c_user.caption(meta.get(f.name, "—"))
    c_date.caption(date)
    with c_dl:
        st.download_button("Download", f.read_bytes(), file_name=f.name, key=f"dl_{f.name}")

# --------------------------------------------------------------------------
# Upload
# --------------------------------------------------------------------------

st.divider()
st.subheader("Add files")

# Replace this temporary uploader name with the authenticated account when available.
username = st.text_input("Your name or e-mail", value=st.session_state.get("user_email", ""))
uploads = st.file_uploader("Files", accept_multiple_files=True, label_visibility="collapsed")

if st.button("Upload", disabled=not (uploads and username.strip())):
    for up in uploads:
        name = clean_name(up.name)
        if name:
            (current / name).write_bytes(up.getbuffer())
            meta[name] = username.strip()
    write_meta(current, meta)
    st.rerun()