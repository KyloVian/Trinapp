"""Unit tests for the Home cards: widgets/__init__.py, widgets/semester.py, widgets/today.py."""

import unittest
from datetime import date, timedelta
from unittest import mock

import support  # noqa: F401
from support import fake_streamlit

import data
import utils
import widgets
import widgets.semester as semester
import widgets.today as today

TODAY = date.today()


def home_modules():
    return (data, widgets, semester, today)


class RegistryTest(unittest.TestCase):
    def test_available_lists_card_modules_only(self):
        self.assertEqual(widgets.available(), ["semester", "today"])

    def test_every_card_follows_the_widget_protocol(self):
        for module in (semester, today):
            self.assertIsInstance(module.TITLE, str)
            self.assertTrue(callable(module.render))
            self.assertTrue(utils.page_exists(module.PAGE), module.PAGE)


class RenderCardTest(unittest.TestCase):
    def test_unknown_card_shows_a_message_instead_of_crashing(self):
        with fake_streamlit(*home_modules()) as st:
            widgets.render_card("weather")
        self.assertEqual(st.texts("error"),
                         ["Unknown Home widget “weather”. Available widgets: semester, today."])

    def test_missing_library_inside_a_card_is_not_hidden(self):
        error = ModuleNotFoundError("No module named 'plotly'", name="plotly")
        with fake_streamlit(*home_modules()), mock.patch.object(widgets.importlib, "import_module", side_effect=error):
            with self.assertRaises(ModuleNotFoundError):
                widgets.render_card("semester")

    def test_card_has_title_link_and_content(self):
        with fake_streamlit(*home_modules(), session={"demo": True}) as st:
            widgets.render_card("semester")
        self.assertIn('<p class="tr-card-title">Semester progress</p>', st.html_text())
        links = st.called("page_link")
        self.assertEqual(links[0][0][0], utils.GRADES_PAGE)
        self.assertEqual(links[0][1]["label"], "Grades & Progress")
        self.assertIn("38%", st.html_text())

    def test_no_link_while_the_target_page_is_missing(self):
        with fake_streamlit(*home_modules(), session={"demo": True}) as st, \
                mock.patch.object(widgets, "page_exists", return_value=False):
            widgets.render_card("today")
        self.assertEqual(st.called("page_link"), [])

    def test_title_is_escaped(self):
        with fake_streamlit(*home_modules()) as st, mock.patch.object(semester, "TITLE", "<b>x</b>"):
            widgets.render_card("semester")
        self.assertIn("&lt;b&gt;x&lt;/b&gt;", st.html_text())

    def test_layout_uses_relative_widths(self):
        with fake_streamlit(*home_modules(), session={"demo": True}) as st:
            widgets.render_layout([[("semester", 3), ("today", 2)], ["today"]])
        self.assertEqual([args[0] for args, _ in st.called("columns")], [[3, 2], [1]])


class SemesterCardTest(unittest.TestCase):
    def draw(self, start, end):
        with fake_streamlit(*home_modules()) as st:
            semester.draw(start, end)
        return st.html_text()

    def test_running_semester(self):
        html = self.draw(TODAY - timedelta(10), TODAY + timedelta(30))
        self.assertIn("25%", html)
        self.assertIn("30 days left", html)

    def test_one_day_left_is_singular(self):
        html = self.draw(TODAY - timedelta(9), TODAY + timedelta(1))
        self.assertIn("1 day left", html)

    def test_not_started_yet(self):
        start = TODAY + timedelta(5)
        html = self.draw(start, TODAY + timedelta(50))
        self.assertIn("0%", html)
        self.assertIn(f"Starts on {semester.short_date(start)}", html)

    def test_finished(self):
        html = self.draw(TODAY - timedelta(60), TODAY - timedelta(1))
        self.assertIn("100%", html)
        self.assertIn("Semester finished", html)

    def test_without_dates_shows_the_hint(self):
        with fake_streamlit(*home_modules()) as st:
            semester.render()
        self.assertIn(semester.EMPTY_TEXT, st.html_text())

    def test_short_date(self):
        self.assertEqual(semester.short_date(date(2026, 3, 9)), "9 Mar 2026")


class TodayCardTest(unittest.TestCase):
    def test_no_events(self):
        with fake_streamlit(*home_modules()) as st:
            today.render()
        self.assertIn("Nothing planned today", st.html_text())

    def test_demo_events_in_order_with_times(self):
        with fake_streamlit(*home_modules(), session={"demo": True}) as st:
            today.render()
        labels = [args[0] for args, _ in st.called("button")]
        self.assertEqual(len(labels), 3)
        # The label separates time and title with an em space (U+2003).
        self.assertRegex(labels[0], r"^:gray\[All day\]\s+\*\*Exam registration deadline\*\*$")
        self.assertIn("08:15 – 09:45", labels[1])
        self.assertIn("13:00 – 14:00", labels[2])

    def test_click_opens_the_event_in_the_calendar(self):
        with fake_streamlit(*home_modules(), session={"demo": True}, clicked={"task_demo-2"}) as st:
            today.render()
        self.assertEqual(st.session_state["calendar_focus"], "demo-2")
        self.assertEqual(st.texts("switch_page"), [utils.CALENDAR_PAGE])

    def test_click_without_calendar_page_shows_a_toast(self):
        with fake_streamlit(*home_modules(), session={"demo": True}, clicked={"task_demo-1"}) as st, \
                mock.patch.object(today, "page_exists", return_value=False):
            today.render()
        self.assertEqual(st.called("switch_page"), [])
        self.assertEqual(len(st.called("toast")), 1)

    def test_markdown_characters_stay_literal(self):
        self.assertEqual(today.md_escape("**Exam** [1]"), r"\*\*Exam\*\* \[1\]")


if __name__ == "__main__":
    unittest.main()
