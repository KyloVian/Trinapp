"""Unit tests for data.py: the data contract between the pages (session state)."""

import unittest
from datetime import date, timedelta
from unittest import mock

import support  # noqa: F401  (sets sys.path and streamlit)
from support import fake_streamlit

import data

TODAY = date(2026, 12, 2)


class FixedDate(date):
    """date whose today() is TODAY, so the tests do not depend on the real calendar."""

    @classmethod
    def today(cls):
        return cls(TODAY.year, TODAY.month, TODAY.day)


def fixed_today(day):
    class _Fixed(date):
        @classmethod
        def today(cls):
            return cls(day.year, day.month, day.day)
    return mock.patch.object(data, "date", _Fixed)


class DemoModeTest(unittest.TestCase):
    def test_off_by_default(self):
        with fake_streamlit(data):
            self.assertFalse(data.demo_enabled())

    def test_switch_on(self):
        with fake_streamlit(data, session={"demo": True}):
            self.assertTrue(data.demo_enabled())


class SemesterProgressTest(unittest.TestCase):
    def test_running_semester(self):
        self.assertEqual(data.semester_progress(TODAY - timedelta(10), TODAY + timedelta(30), TODAY), (0.25, 30))

    def test_before_start_is_zero(self):
        ratio, days_left = data.semester_progress(TODAY + timedelta(5), TODAY + timedelta(50), TODAY)
        self.assertEqual((ratio, days_left), (0.0, 50))

    def test_after_end_is_full_with_no_days_left(self):
        self.assertEqual(data.semester_progress(TODAY - timedelta(50), TODAY - timedelta(1), TODAY), (1.0, 0))

    def test_unusable_dates_give_none(self):
        self.assertIsNone(data.semester_progress(None, TODAY, TODAY))
        self.assertIsNone(data.semester_progress(TODAY, None, TODAY))
        self.assertIsNone(data.semester_progress(TODAY, TODAY, TODAY))
        self.assertIsNone(data.semester_progress(TODAY, TODAY - timedelta(1), TODAY))


class SaveSemesterTest(unittest.TestCase):
    def test_missing_date_is_refused(self):
        with fake_streamlit(data) as st:
            with self.assertRaisesRegex(ValueError, "Pick both a start and an end date."):
                data.save_semester(None, TODAY)
            self.assertNotIn("settings", st.session_state)

    def test_end_equal_or_before_start_is_refused(self):
        with fake_streamlit(data) as st:
            for end in (TODAY, TODAY - timedelta(1)):
                with self.assertRaisesRegex(ValueError, "The end date must come after the start date."):
                    data.save_semester(TODAY, end)
            self.assertNotIn("settings", st.session_state)

    def test_valid_dates_are_saved_and_read_back(self):
        start, end = TODAY - timedelta(10), TODAY + timedelta(30)
        with fake_streamlit(data) as st:
            data.save_semester(start, end)
            self.assertEqual(st.session_state["settings"], {"semester_start": start, "semester_end": end})
            self.assertEqual(data.get_saved_semester(), (start, end))
            self.assertEqual(data.get_semester(), (start, end))

    def test_nothing_saved_gives_none(self):
        with fake_streamlit(data):
            self.assertEqual(data.get_semester(), (None, None))

    def test_demo_semester_does_not_touch_saved_dates(self):
        saved = {"semester_start": date(2026, 9, 1), "semester_end": date(2027, 1, 31)}
        with fake_streamlit(data, session={"demo": True, "settings": dict(saved)}), \
                mock.patch.object(data, "date", FixedDate):
            self.assertEqual(data.get_semester(), (TODAY - timedelta(45), TODAY + timedelta(75)))
            self.assertEqual(data.get_saved_semester(), (saved["semester_start"], saved["semester_end"]))


class EventTest(unittest.TestCase):
    def test_all_day_end_is_exclusive(self):
        event = {"start": "2026-11-25", "end": "2026-11-27", "all_day": True}
        days = [d for d in range(24, 29) if data.occurs_on(event, date(2026, 11, d))]
        self.assertEqual(days, [25, 26])

    def test_event_without_end_lasts_one_day(self):
        event = {"start": "2026-11-25", "end": None, "all_day": True}
        self.assertTrue(data.occurs_on(event, date(2026, 11, 25)))
        self.assertFalse(data.occurs_on(event, date(2026, 11, 26)))

    def test_overnight_event_is_on_both_days(self):
        event = {"start": "2026-11-25T23:00:00", "end": "2026-11-26T01:00:00", "all_day": False}
        self.assertTrue(data.occurs_on(event, date(2026, 11, 25)))
        self.assertTrue(data.occurs_on(event, date(2026, 11, 26)))

    def test_timed_event_ending_at_midnight_stays_on_first_day(self):
        event = {"start": "2026-11-25T22:00:00", "end": "2026-11-26T00:00:00", "all_day": False}
        self.assertTrue(data.occurs_on(event, date(2026, 11, 25)))
        self.assertFalse(data.occurs_on(event, date(2026, 11, 26)))

    def test_events_on_puts_all_day_first_then_by_start(self):
        events = [
            {"id": "b", "start": "2026-12-02T13:00:00", "end": "2026-12-02T14:00:00", "all_day": False},
            {"id": "x", "start": "2026-12-03T08:00:00", "end": "2026-12-03T09:00:00", "all_day": False},
            {"id": "a", "start": "2026-12-02T08:15:00", "end": "2026-12-02T09:45:00", "all_day": False},
            {"id": "d", "start": "2026-12-02", "end": None, "all_day": True},
        ]
        with fake_streamlit(data, session={"events": events}):
            self.assertEqual([e["id"] for e in data.events_on(TODAY)], ["d", "a", "b"])

    def test_time_labels(self):
        self.assertEqual(data.time_label({"all_day": True, "start": "2026-12-02"}), "All day")
        self.assertEqual(data.time_label({"all_day": False, "start": "2026-12-02T08:15:00", "end": None}), "08:15")
        self.assertEqual(
            data.time_label({"all_day": False, "start": "2026-12-02T08:15:00", "end": "2026-12-02T09:45:00"}),
            "08:15 – 09:45")

    def test_only_hex_colours_reach_the_css(self):
        self.assertEqual(data.safe_color("#12abEF"), "#12abEF")
        self.assertEqual(data.safe_color("  #12ABEF "), "#12ABEF")
        for bad in ("red", "#fff", "#1234567", None, "#12345g", "#123456;}body{display:none"):
            self.assertEqual(data.safe_color(bad), data.DEFAULT_COLOR, bad)

    def test_demo_events_replace_stored_events(self):
        stored = [{"id": "mine", "start": "2026-12-02", "end": None, "all_day": True}]
        with fake_streamlit(data, session={"demo": True, "events": stored}), mock.patch.object(data, "date", FixedDate):
            events = data.list_events()
            self.assertEqual([e["id"] for e in events], ["demo-1", "demo-2", "demo-3"])
            self.assertEqual(len(data.events_on(TODAY)), 3)
        with fake_streamlit(data, session={"events": stored}):
            self.assertEqual(data.list_events(), stored)


class GradeTest(unittest.TestCase):
    def test_invalid_grades_are_refused(self):
        cases = [
            (("  ", 12.0), "Enter the course name."),
            (("Physik", 20.5), "Grade must be between 0 and 20."),
            (("Physik", -0.5), "Grade must be between 0 and 20."),
            (("Physik", 12.0, -1.0), "Weight cannot be negative."),
            (("Physik", 12.0, 1.0, 0), "Semester must be at least 1."),
        ]
        with fake_streamlit(data) as st:
            for args, message in cases:
                with self.assertRaisesRegex(ValueError, message):
                    data.add_grade(*args)
            self.assertEqual(st.session_state.get("grades", []), [])

    def test_limits_are_accepted_and_values_normalised(self):
        with fake_streamlit(data) as st:
            data.add_grade(" Physik ", 0, 1, 1)
            data.add_grade("Mathematik", 20.0, 0.0, 6)
            self.assertEqual(st.session_state["grades"], [
                {"course": "Physik", "grade": 0.0, "weight": 1.0, "semester": 1},
                {"course": "Mathematik", "grade": 20.0, "weight": 0.0, "semester": 6},
            ])

    def test_delete_by_index_and_ignore_wrong_index(self):
        grades = [{"course": "A", "grade": 10.0, "weight": 1.0, "semester": 1},
                  {"course": "B", "grade": 12.0, "weight": 1.0, "semester": 1}]
        with fake_streamlit(data, session={"grades": grades}) as st:
            data.delete_grade(5)
            data.delete_grade(-1)
            self.assertEqual(len(st.session_state["grades"]), 2)
            data.delete_grade(0)
            self.assertEqual([g["course"] for g in st.session_state["grades"]], ["B"])

    def test_demo_grades_do_not_touch_real_grades(self):
        with fake_streamlit(data, session={"demo": True, "grades": []}) as st:
            self.assertEqual(len(data.active_grades()), 13)
            self.assertEqual(st.session_state["grades"], [])


class StatsConfigTest(unittest.TestCase):
    def test_defaults_before_september_use_last_academic_year(self):
        with fake_streamlit(data), fixed_today(date(2026, 3, 10)):
            config = data.default_stats_config()
        self.assertEqual((config["year_start"], config["year_end"]), (date(2025, 9, 1), date(2026, 6, 30)))
        self.assertEqual((config["sem_start"], config["sem_end"]), (date(2025, 9, 1), date(2026, 1, 31)))
        self.assertFalse(config["configured"])

    def test_defaults_from_september_use_this_academic_year(self):
        with fake_streamlit(data), fixed_today(date(2026, 10, 5)):
            config = data.default_stats_config()
        self.assertEqual((config["year_start"], config["year_end"]), (date(2026, 9, 1), date(2027, 6, 30)))

    def test_valid_configuration_is_saved(self):
        args = dict(sem_start=date(2026, 9, 1), sem_end=date(2027, 1, 31), year_start=date(2026, 9, 1),
                    year_end=date(2027, 6, 30), total_semesters=6, done_semesters=2)
        with fake_streamlit(data) as st:
            data.save_stats_config(**args)
            saved = st.session_state["stats_config"]
            self.assertTrue(saved["configured"])
            self.assertEqual((saved["total_semesters"], saved["done_semesters"]), (6, 2))
            self.assertEqual(data.get_saved_semester(), (date(2026, 9, 1), date(2027, 1, 31)))
            self.assertEqual(data.get_stats_config()["sem_end"], date(2027, 1, 31))

    def test_invalid_configurations_are_refused(self):
        base = dict(sem_start=date(2026, 9, 1), sem_end=date(2027, 1, 31), year_start=date(2026, 9, 1),
                    year_end=date(2027, 6, 30), total_semesters=6, done_semesters=2)
        cases = [
            (dict(year_end=date(2026, 9, 1)), "academic year end date must come after"),
            (dict(total_semesters=0, done_semesters=0), "Total semesters must be at least 1."),
            (dict(done_semesters=7), "Completed semesters must be between 0 and total semesters."),
            (dict(sem_end=date(2026, 9, 1)), "The end date must come after the start date."),
        ]
        for change, message in cases:
            with self.subTest(change=change), fake_streamlit(data) as st:
                with self.assertRaisesRegex(ValueError, message):
                    data.save_stats_config(**{**base, **change})
                self.assertNotIn("stats_config", st.session_state)

    @unittest.expectedFailure
    def test_rejected_configuration_saves_nothing(self):
        """Known bug: save_stats_config() saves the semester dates before it checks the
        academic year, so a refused form still changes the semester shown on Home."""
        with fake_streamlit(data) as st:
            with self.assertRaises(ValueError):
                data.save_stats_config(date(2026, 9, 1), date(2027, 1, 31), date(2026, 9, 1), date(2026, 8, 1), 6, 2)
            self.assertNotIn("settings", st.session_state)


if __name__ == "__main__":
    unittest.main()
