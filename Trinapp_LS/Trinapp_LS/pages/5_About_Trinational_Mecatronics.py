"""About page describing the program and its three host schools."""

import os

import streamlit as st
from PIL import Image, ImageOps
from utils import setup

setup("About Trinational Mechatronics")
st.title("About Trinational Mechatronics")

# --------------------------------------------------------------------------
# Content
# --------------------------------------------------------------------------

LOGO = "Logo_detouré.jpg"
PHOTO_SIZE = (800, 500)  # all photos are cropped to this format (width, height)

HISTORY = """
The Trinational Mechatronics program is a joint effort of three universities: the Université de Haute-Alsace (UHA) in Mulhouse, France, the FHNW in Muttenz, Switzerland (formerly FHBB), and the DHBW Lörrach in Germany.

Launched in 1997, with its first class graduating in 2001, it combines languages, science and engineering with full immersion in three cultures. Each class has about 30 students, ideally 10 from each country. Following the Bologna reform, the program was recently shortened from 4 to 3.5 years.

Graduates obtain the following degrees:

- DUT Génie Mécanique et Productique (IUT de Mulhouse)
- B.U.T. Génie Mécanique et Productique (IUT de Mulhouse)
- Licence Sciences et Technologies (UHA)
- Bachelor of Engineering (Germany)
- Bachelor of Science (Switzerland)
- Trinational certificate

"""  

SCHOOLS = [
    {
        "name": "DHBW Lörrach",
        "country": "Germany",
        "photo": "dhbw.jpg",
        "description": "Campus of the Duale Hochschule Baden-Württemberg in Lörrach, "
                       "where the German part of the program takes place.",
        "address": "Hangstraße 46-50, 79539 Lörrach",
        "contacts": [
            {
                "role": "Program director (German side)",
                "name": "Prof. Dr. Thomas B. Berger",
                "email": "bergerth@dhbw-loerrach.de",
            },
            {
                "role": "Program secretary (German side)",
                "name": "Sabine Uhrhan",
                "email": "uhrhan@dhbw-loerrach.de",
            },
        ],
        "moodle": "https://moodle.loerrach.dhbw.de/",
        "website": "https://dhbw-loerrach.de/home",
    },
    {
        "name": "FHNW",
        "country": "Switzerland",
        "photo": "fhnw.jpg",
        "description": "Campus of the Fachhochschule Nordwestschweiz in Muttenz, "
                       "where the Swiss part of the program takes place.",
        "address": "Hofackerstrasse 30, 4132 Muttenz",
        "contacts": [
            {
                "role": "Program director (Swiss side)",
                "name": "Robert Alard",
                "email": "robert.alard@fhnw.ch",
            },
            {
                "role": "Program secretary",
                "name": "Yvonne Greub",
                "email": "yvonne.greub@fhnw.ch",
            },
        ],
        "moodle": "https://moodle.fhnw.ch/",
        "website": "https://www.fhnw.ch/de",
    },
    {
        "name": "IUT de Mulhouse",
        "country": "France",
        "photo": "iut.jpg",
        "description": "Building of the IUT de Mulhouse (Université de Haute-Alsace), "
                       "where the French part of the program takes place.",
        "address": "61 rue Albert Camus, 68093 Mulhouse",
        "contacts": [
            {
                "role": "Program director (French side)",
                "name": "Pascal Henry",
                "email": "pascal.henry@uha.fr",
            },
            {
                "role": "Program secretary",
                "name": "Sophie Baumann",
                "email": "sophie.baumann@uha.fr",
            },
        ],
        "moodle": "https://e-services.uha.fr/",
        "website": "https://www.iutmulhouse.uha.fr/",
    },
]

# --------------------------------------------------------------------------
# Images
# --------------------------------------------------------------------------

BASE_DIR = os.path.dirname(os.path.abspath(__file__))


def find_file(name):
    """Look for a file in the working directory, next to this script, then in the parent folder."""
    if not name:
        return None
    for folder in (BASE_DIR, os.path.join(os.path.dirname(BASE_DIR), "assets"), os.path.dirname(BASE_DIR), os.getcwd()):
        path = os.path.join(folder, name)
        if os.path.exists(path):
            return path
    return None


@st.cache_data
def load_logo(path):
    """Load the logo and make the white background transparent."""
    img = Image.open(path).convert("RGBA")
    img.putdata([
        (r, g, b, 0) if min(r, g, b) > 240 else (r, g, b, 255)
        for r, g, b, _ in img.getdata()
    ])
    return img


# --------------------------------------------------------------------------
# Layout
# --------------------------------------------------------------------------


def render_history():
    """Display the program's background and degree information."""
    st.header("History of the program")
    st.markdown(HISTORY or "—")


def render_photo(name):
    """Display the photo cropped to PHOTO_SIZE, whatever its original size."""
    path = find_file(name)
    if path:
        st.image(ImageOps.fit(Image.open(path), PHOTO_SIZE), width="stretch")
    else:
        st.caption("Photo")


def render_school(s):
    """Display a host school's photo, details, contacts, and external links."""
    render_photo(s["photo"])

    st.subheader(s["name"])
    st.caption(s["country"])
    st.write(s["description"])
    st.write(f" {s['address']}")

    st.markdown("**Contacts**")
    for c in s["contacts"]:
        st.caption(c["role"])
        st.write(c["name"])
        if c.get("email"):
            st.markdown(f"[{c['email']}](mailto:{c['email']})")

    st.link_button("Moodle", s["moodle"], width="stretch")
    st.link_button("Official website", s["website"], width="stretch")


def render_schools():
    """Render the three host schools as side-by-side cards."""
    st.header("Our host schools")
    cols = st.columns(3, gap="large")
    for col, s in zip(cols, SCHOOLS):
        with col:
            render_school(s)


def render_logo():
    """Display the available program logo, warning if no image can be found."""
    path = find_file(LOGO) or find_file("logo.png")
    if not path:
        st.warning(f"Logo not found: {LOGO}")
        return
    st.divider()
    _, center, _ = st.columns([1, 1.2, 1])
    with center:
        st.image(load_logo(path), width="stretch")


render_history()
render_schools()
render_logo()