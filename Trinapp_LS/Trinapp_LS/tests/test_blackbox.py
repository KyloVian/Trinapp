"""Black-box test cases from the acceptance criteria (presentation, slide "Testfälle").

Each test plays what the user does on a page and checks what the page shows, through the
same functions the page calls. The ids match the table in the presentation.
"""

import tempfile
import unittest
from datetime import date, datetime, time, timedelta
from unittest import mock

import support  # noqa: F401
from support import fake_streamlit

import data
import storage
import widgets.semester as semester
from test_pages_logic import CAL, FRENCH, convert

TODAY = date.today()


def configure(st, sem_start, sem_end):
    """Grades › Configure: the user saves the semester dates (academic year left as proposed)."""
    data.save_stats_config(sem_start, sem_end, date(2026, 9, 1), date(2027, 6, 30), 6, 2)


def home_semester_card(st):
    semester.render()
    return st.html_text()


class BlackBoxTest(unittest.TestCase):
    def test_1_running_semester(self):
        with fake_streamlit(data, semester) as st:
            configure(st, TODAY - timedelta(10), TODAY + timedelta(30))
            html = home_semester_card(st)
        self.assertIn("25%", html)
        self.assertIn("30 days left", html)

    def test_2_semester_not_started(self):
        start = TODAY + timedelta(5)
        with fake_streamlit(data, semester) as st:
            configure(st, start, TODAY + timedelta(100))
            html = home_semester_card(st)
        self.assertIn("0%", html)
        self.assertIn(f"Starts on {semester.short_date(start)}", html)

    def test_3_all_day_event_has_an_exclusive_end(self):
        # Calendar form: all day, start 25 Nov, end 26 Nov; the page stores the day after as end
        start, last_day = date(2026, 11, 25), date(2026, 11, 26)
        event = CAL["build_event"]({}, "Exam week", datetime.combine(start, time.min),
                                   datetime.combine(last_day, time.min) + timedelta(days=1), True, "#2350C8", "")
        with fake_streamlit(data) as st, mock.patch.dict(CAL, {"st": st}):
            CAL["save_calendar_events"]([event])
            shown = [d for d in (25, 26, 27) if data.events_on(date(2026, 11, d))]
        self.assertEqual(shown, [25, 26])

    def test_4_pass_mark_converts_to_4_0(self):
        self.assertEqual(convert(FRENCH, 10.0), ("10.0", "4.0", "4.0"))

    def test_5_end_date_equal_to_start_date_is_refused(self):
        with fake_streamlit(data) as st:
            with self.assertRaisesRegex(ValueError, "The end date must come after the start date."):
                configure(st, TODAY, TODAY)
            self.assertNotIn("settings", st.session_state)
            self.assertNotIn("stats_config", st.session_state)

    def test_6_event_title_made_of_spaces_is_refused(self):
        with self.assertRaisesRegex(ValueError, "Enter a title for your event."):
            CAL["build_event"]({}, "    ", datetime(2026, 12, 3, 18), datetime(2026, 12, 3, 19), False, "#357565", "")

    def test_7_grade_above_20_is_refused(self):
        with fake_streamlit(data) as st:
            with self.assertRaisesRegex(ValueError, "Grade must be between 0 and 20."):
                data.add_grade("Informatik", 20.5)
            self.assertEqual(st.session_state.get("grades", []), [])

    def test_8_folder_with_files_cannot_be_deleted(self):
        with tempfile.TemporaryDirectory() as root:
            store = storage.LocalStorage(root)
            store.save(["Euler (1998-2002)", "Semester 3", "Maths"], "notes.pdf", b"%PDF")
            with self.assertRaisesRegex(ValueError, "The folder is not empty."):
                store.delete_folder(["Euler (1998-2002)", "Semester 3", "Maths"])
            self.assertEqual(store.read(["Euler (1998-2002)", "Semester 3", "Maths"], "notes.pdf"), b"%PDF")


if __name__ == "__main__":
    unittest.main()
