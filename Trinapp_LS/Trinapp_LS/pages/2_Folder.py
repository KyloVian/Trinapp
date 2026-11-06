import db
import streamlit as st
from auth import current_user
from storage import ROOT_NAME, clean_name, get_storage
from utils import setup

setup("Folder")  # also requires the login

user = current_user()
storage = get_storage()  # where the files live (local disk or S3), see config.py

# --------------------------------------------------------------------------
# Configuration
# --------------------------------------------------------------------------

# Structure: <class>/Semester <1-6>/<subject>/<any sub-folders>/<files>
# Classes and semesters are built in, everything below is created by users.
# Rules: everyone sees everything and can create or delete folders, but a file can
# only be deleted by the person who added it, and a folder with files inside cannot
# be deleted.
CLASS_NAMES = [
    "Bernoulli", "Euler", "Merian", "Lambert", "Curie", "Balmer", "Pasteur", "Bessel",
    "Kepler", "Braun", "Pascal", "Planck", "Rousseau", "Pauli", "Hertz", "Carnot",
    "Tesla", "Voltaire", "Ampère", "Bloch", "Coulomb", "Descartes", "Eiffel", "Franklin",
    "Gauss", "Humboldt", "Joule", "Kelvin", "Lagrange", "Maxwell",
]
FIRST_YEAR = 1997  # Bernoulli (1997-2001); each following class starts one year later
CLASSES = [f"{n} ({FIRST_YEAR + i}-{FIRST_YEAR + i + 4})" for i, n in enumerate(CLASS_NAMES)]

SEMESTERS = [f"Semester {i}" for i in range(1, 7)]

# --------------------------------------------------------------------------
# Helpers
# --------------------------------------------------------------------------


def go(path):
    st.session_state.path = path
    st.rerun()


def is_builtin(path):
    """Classes and their six semesters always exist and cannot be deleted."""
    if len(path) == 1:
        return path[0] in CLASSES
    if len(path) == 2:
        return path[0] in CLASSES and path[1] in SEMESTERS
    return False


def list_folders(path):
    """Built-in folders for this level, then the ones created by users."""
    existing = set(storage.list_dirs(path))
    if not path:
        return list(reversed(CLASSES)) + sorted(existing - set(CLASSES))  # newest class first
    if len(path) == 1:
        return SEMESTERS + sorted(existing - set(SEMESTERS))
    return sorted(existing)


# --------------------------------------------------------------------------
# Navigation
# --------------------------------------------------------------------------

path = st.session_state.setdefault("path", [])
folder_key = "/".join(path)

# Breadcrumb navigation lets users jump back to any ancestor folder.
crumbs = [ROOT_NAME] + path
cols = st.columns(len(crumbs) + 1, gap="small")
for i, label in enumerate(crumbs):
    if cols[i].button(label, key=f"crumb_{i}", type="tertiary"):
        go(path[:i])

# Folders
folders = list_folders(path)
if folders:
    grid = st.columns(3, gap="medium")
    for i, name in enumerate(folders):
        if grid[i % 3].button(name, key=f"dir_{i}", width="stretch"):
            go(path + [name])
else:
    st.caption("No sub-folders here.")

c_new, c_del, _ = st.columns([1.3, 1.5, 4])

with c_new.popover("New folder"):
    new_name = st.text_input("Folder name", key="new_folder")
    if st.button("Create") and clean_name(new_name):
        storage.mkdir(path, clean_name(new_name))
        st.rerun()

# Delete the folder you are in, except classes and semesters, and only if it has no files
if path and not is_builtin(path):
    with c_del.popover("Delete folder"):
        n_files = db.count_files_under(folder_key)
        if n_files:
            st.write(f"This folder contains {n_files} file(s). It can be deleted once "
                     "the people who added them have removed them.")
        else:
            st.write(f"Delete **{path[-1]}** and its empty sub-folders?")
            if st.button("Yes, delete", key="confirm_delete"):
                try:
                    storage.delete_folder(path)
                except ValueError as e:
                    st.error(str(e))
                else:
                    go(path[:-1])

# --------------------------------------------------------------------------
# The root contains classes only, so file listings start one level below it.
# --------------------------------------------------------------------------

if not path:
    st.stop()

st.divider()

files = db.list_files(folder_key)

if not files:
    st.write("No files yet.")

for f in files:
    date = f["created_at"].astimezone().strftime("%d.%m.%Y %H:%M")  # server's local time zone
    c_name, c_user, c_date, c_dl, c_del = st.columns([4, 2, 2, 1, 1], vertical_alignment="center")
    c_name.write(f["name"])
    c_user.caption(f["uploader"])
    c_date.caption(date)

    url = storage.download_url(path, f["name"])
    if url:  # remote storage: direct link, nothing is downloaded by the app
        c_dl.link_button("Download", url)
    else:
        data = storage.read(path, f["name"])
        if data is None:
            c_dl.caption("missing")
        else:
            c_dl.download_button("Download", data, file_name=f["name"], key=f"dl_{f['id']}")

    if f["uploader_id"] == user["id"]:  # only the person who added a file can delete it
        if c_del.button("Delete", key=f"del_{f['id']}", type="tertiary"):
            storage.delete_file(path, f["name"])
            db.delete_file(folder_key, f["name"], user["id"])
            st.rerun()

# --------------------------------------------------------------------------
# Upload
# --------------------------------------------------------------------------

st.divider()
st.subheader("Add files")
st.caption(f"Uploading as {user['username']}")

n = st.session_state.setdefault("upload_n", 0)  # changing the key empties the uploader
uploads = st.file_uploader("Files", accept_multiple_files=True,
                           label_visibility="collapsed", key=f"upload_{n}")

if st.button("Upload", disabled=not uploads):
    for up in uploads:
        name = clean_name(up.name)
        if not name:
            continue
        if db.file_exists(folder_key, name):
            st.warning(f"« {name} » already exists in this folder: rename it or delete the old one first.")
            continue
        storage.save(path, name, up.getvalue())
        try:
            db.add_file(folder_key, name, up.size, user["id"])
        except Exception:
            storage.delete_file(path, name)
            raise
    st.session_state.upload_n = n + 1
    st.rerun()