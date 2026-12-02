"""Helpers shared by all tests.

The app modules import streamlit at the top. The tests never start Streamlit: each test
replaces a module's ``st`` with ``FakeStreamlit``, which records what the page would draw
and returns the values a user would enter. If streamlit is not installed (for example on a
machine without the project's venv), a small placeholder module is registered so that the
app modules can still be imported.

Run all tests from the folder that contains app.py:
    python -m unittest discover -s tests -v
"""

import ast
import contextlib
import importlib
import pathlib
import sys
import types
from unittest import mock

ROOT = pathlib.Path(__file__).resolve().parents[1]  # folder that holds app.py
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

try:  # the real package when the project's venv is active
    import streamlit  # noqa: F401
except ModuleNotFoundError:  # placeholder: enough for the imports, never used to draw
    _stub = types.ModuleType("streamlit")
    _stub.session_state = {}
    _stub.secrets = {}

    def _identity(func=None, **_kwargs):
        return func if func is not None else (lambda f: f)

    _stub.cache_data = _stub.cache_resource = _identity
    sys.modules["streamlit"] = _stub


class RerunCalled(Exception):
    """Raised by FakeStreamlit.rerun(), like the real st.rerun() stops the script."""


class StopCalled(Exception):
    """Raised by FakeStreamlit.stop(), like the real st.stop()."""


class SessionState(dict):
    """dict with attribute access, like st.session_state."""

    def __getattr__(self, name):
        try:
            return self[name]
        except KeyError as error:
            raise AttributeError(name) from error

    def __setattr__(self, name, value):
        self[name] = value


class FakeStreamlit:
    """Records the calls a page makes and plays the user's input."""

    def __init__(self, session=None, secrets=None, inputs=None, clicked=()):
        self.session_state = SessionState(session or {})
        self.secrets = secrets if secrets is not None else {}
        self.inputs = dict(inputs or {})      # label -> value returned by text_input / toggle
        self.clicked = set(clicked)           # keys or labels of buttons the user clicks
        self.calls = []                       # (name, args, kwargs)
        self.sidebar = self                   # st.sidebar.caption(...) and "with st.sidebar:"
        self._form = ""

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False

    # -- recording -------------------------------------------------------------
    def _record(self, name, *args, **kwargs):
        self.calls.append((name, args, kwargs))

    def called(self, name):
        return [(args, kwargs) for n, args, kwargs in self.calls if n == name]

    def texts(self, name):
        return [args[0] for args, _ in self.called(name)]

    def html_text(self):
        return "\n".join(self.texts("html"))

    # -- output ------------------------------------------------------------------
    def __getattr__(self, name):
        # write, caption, title, divider, set_page_config, page_link, toast, error, warning, ...
        if name.startswith("__"):
            raise AttributeError(name)
        return lambda *args, **kwargs: self._record(name, *args, **kwargs)

    # -- layout ------------------------------------------------------------------
    def container(self, *args, **kwargs):
        self._record("container", *args, **kwargs)
        return contextlib.nullcontext()

    def columns(self, spec, *args, **kwargs):
        self._record("columns", spec, *args, **kwargs)
        count = spec if isinstance(spec, int) else len(spec)
        return [contextlib.nullcontext(self) for _ in range(count)]

    def tabs(self, labels):
        self._record("tabs", labels)
        return [contextlib.nullcontext(self) for _ in labels]

    def form(self, key, **kwargs):
        self._record("form", key, **kwargs)
        self._form = key
        return contextlib.nullcontext()

    # -- input ---------------------------------------------------------------------
    def text_input(self, label, *args, key=None, **kwargs):
        self._record("text_input", label, key=key, **kwargs)
        return self.inputs.get(key or label, "")

    def toggle(self, label, value=False, **kwargs):
        self._record("toggle", label, value=value, **kwargs)
        return self.inputs.get(label, value)

    def button(self, label, key=None, **kwargs):
        self._record("button", label, key=key, **kwargs)
        return (key or label) in self.clicked

    def form_submit_button(self, label, **kwargs):
        self._record("form_submit_button", label, **kwargs)
        return f"{self._form}:{label}" in self.clicked

    # -- control flow -------------------------------------------------------------------
    def rerun(self, *args, **kwargs):
        self._record("rerun", *args, **kwargs)
        raise RerunCalled()

    def stop(self):
        self._record("stop")
        raise StopCalled()


@contextlib.contextmanager
def fake_streamlit(*modules, **options):
    """Give every listed module the same FakeStreamlit as ``st`` for the duration of a test."""
    fake = FakeStreamlit(**options)
    with contextlib.ExitStack() as stack:
        for module in modules:
            stack.enter_context(mock.patch.object(module, "st", fake))
        yield fake


def load_functions(relative_path, names, namespace=None):
    """Load only some top-level definitions of a page file.

    Pages such as pages/1_Calendar.py draw the page as soon as they are imported, so the
    tests compile just the functions and constants they need, with the file's real name and
    line numbers.
    """
    path = ROOT / relative_path
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    wanted = []
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.ClassDef)) and node.name in names:
            wanted.append(node)
        elif isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id in names for t in node.targets):
            wanted.append(node)
    found = {getattr(n, "name", None) or n.targets[0].id for n in wanted}
    missing = set(names) - found
    if missing:
        raise LookupError(f"{relative_path}: not found {sorted(missing)}")
    module = ast.Module(body=wanted, type_ignores=[])
    ns = dict(namespace or {})
    exec(compile(module, str(path), "exec"), ns)
    return ns


def fresh_import(name, **replacements):
    """Import a module again with some of its imports replaced (e.g. a fake db module)."""
    with mock.patch.dict(sys.modules, replacements):
        sys.modules.pop(name, None)
        module = importlib.import_module(name)
    sys.modules.pop(name, None)
    return module
