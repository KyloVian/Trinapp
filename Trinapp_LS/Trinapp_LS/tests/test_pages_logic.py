"""Unit tests for the logic inside the pages (Calendar, Grades) and the account rules of db.py.

The pages draw themselves when they are imported, so only their functions are loaded
(support.load_functions). The db functions tested here need no database.
"""

import hashlib
import hmac
import re
import secrets
import unittest
import uuid
from datetime import datetime
from unittest import mock
from zoneinfo import ZoneInfo

import support  # noqa: F401
from support import fake_streamlit, load_functions

import data

CAL = load_functions("pages/1_Calendar.py",
                     ["TIME_ZONE", "parse_date", "build_event", "get_calendar_events", "save_calendar_events"],
                     {"datetime": datetime, "uuid4": uuid.uuid4, "ZoneInfo": ZoneInfo, "data": data,
                      "st": __import__("streamlit")})

try:
    import pandas as pd
except ModuleNotFoundError:  # pragma: no cover
    pd = None

GRADES = load_functions("pages/3_Grades.py",
                        ["PASS_THRESHOLD", "CONVERSION_TABLE", "SYSTEMS", "convert_grade", "fmt_range",
                         "compute_duration_hours"],
                        {"pd": pd})

ACCOUNTS = load_functions("db.py", ["EMAIL_RE", "USERNAME_RE", "SCRYPT", "_hash_password", "_check_password",
                                    "create_user"],
                          {"re": re, "hashlib": hashlib, "hmac": hmac, "secrets": secrets})


def scale(prefix):
    """Name of a grading scale in SYSTEMS, found by its first word (the labels can change)."""
    return next(name for name in GRADES["SYSTEMS"] if name.startswith(prefix))


FRENCH, SWISS, GERMAN = scale("French"), scale("Swiss"), scale("German")


def convert(system, value):
    rows = GRADES["convert_grade"](system, value)
    fmt = GRADES["fmt_range"]
    return fmt([r[0] for r in rows], ".1f"), fmt([r[1] for r in rows], ".1f"), fmt([r[2] for r in rows], ".1f")


class CalendarLogicTest(unittest.TestCase):
    def test_utc_time_is_shown_in_paris_time(self):
        self.assertEqual(CAL["parse_date"]("2026-12-03T09:00:00Z"), datetime(2026, 12, 3, 10, 0))
        self.assertEqual(CAL["parse_date"]("2026-07-03T09:00:00Z"), datetime(2026, 7, 3, 11, 0))  # summer time

    def test_date_only_values_stay_as_they_are(self):
        self.assertEqual(CAL["parse_date"]("2026-12-03"), datetime(2026, 12, 3))

    def test_event_needs_a_title_and_a_positive_duration(self):
        start = datetime(2026, 12, 3, 10)
        with self.assertRaisesRegex(ValueError, "Enter a title for your event."):
            CAL["build_event"]({}, "   ", start, datetime(2026, 12, 3, 11), False, "#123456", "")
        for end in (start, datetime(2026, 12, 3, 9)):
            with self.assertRaisesRegex(ValueError, "The end must be after the start."):
                CAL["build_event"]({}, "Exam", start, end, False, "#123456", "")

    def test_all_day_event_keeps_dates_only(self):
        event = CAL["build_event"]({}, " Exam ", datetime(2026, 12, 3), datetime(2026, 12, 5), True, "#123456", " Room 2 ")
        self.assertEqual((event["start"], event["end"], event["allDay"]), ("2026-12-03", "2026-12-05", True))
        self.assertEqual((event["title"], event["extendedProps"]["description"]), ("Exam", "Room 2"))
        self.assertTrue(event["id"])

    def test_editing_keeps_the_id_and_extra_fields(self):
        original = {"id": "abc", "source": "import", "extendedProps": {"room": "B12"}}
        event = CAL["build_event"](original, "Lab", datetime(2026, 12, 3, 8, 15), datetime(2026, 12, 3, 9, 45),
                                   False, "#2350C8", "")
        self.assertEqual((event["id"], event["source"], event["extendedProps"]["room"]), ("abc", "import", "B12"))
        self.assertEqual(event["start"], "2026-12-03T08:15:00")

    def test_calendar_saves_events_in_the_shared_format(self):
        fc_event = {"id": "e1", "title": "Lab", "start": "2026-12-03T08:15:00", "end": "2026-12-03T09:45:00",
                    "allDay": False, "backgroundColor": "red", "extendedProps": {"description": "B12"}}
        with fake_streamlit(data) as st, mock.patch.dict(CAL, {"st": st}):
            CAL["save_calendar_events"]([fc_event])
            saved = st.session_state["events"]
            self.assertEqual(saved, [{"id": "e1", "title": "Lab", "start": "2026-12-03T08:15:00",
                                      "end": "2026-12-03T09:45:00", "all_day": False,
                                      "color": data.DEFAULT_COLOR, "description": "B12"}])
            self.assertEqual(len(data.events_on(datetime(2026, 12, 3).date())), 1)  # Home sees it
            back = CAL["get_calendar_events"]()
            self.assertEqual((back[0]["allDay"], back[0]["extendedProps"]), (False, {"description": "B12"}))

    def test_demo_calendar_is_read_only(self):
        with fake_streamlit(data, session={"demo": True}):
            with self.assertRaisesRegex(ValueError, "Demo data is read-only."):
                CAL["save_calendar_events"]([])


class GradeConverterTest(unittest.TestCase):
    def test_table_covers_every_tenth_of_the_french_scale(self):
        table = GRADES["CONVERSION_TABLE"]
        self.assertEqual(len(table), 201)
        self.assertEqual([round(r[0] * 10) for r in table], list(range(201)))

    def test_table_is_monotonic_and_within_each_scale(self):
        table = GRADES["CONVERSION_TABLE"]
        for previous, row in zip(table, table[1:]):
            self.assertGreaterEqual(row[1], previous[1])   # Swiss: higher is better
            self.assertLessEqual(row[2], previous[2])      # German: lower is better
        self.assertTrue(all(1.0 <= r[1] <= 6.0 and 1.0 <= r[2] <= 5.0 for r in table))

    def test_pass_mark_matches_on_all_scales(self):
        self.assertEqual(GRADES["PASS_THRESHOLD"], 10.0)
        self.assertEqual(convert(FRENCH, 10.0), ("10.0", "4.0", "4.0"))
        self.assertEqual(convert(SWISS, 4.0), ("10.0", "4.0", "4.0"))

    def test_best_and_worst_grades(self):
        self.assertEqual(convert(FRENCH, 20.0), ("20.0", "6.0", "1.0"))
        self.assertEqual(convert(FRENCH, 0.0), ("0.0", "1.0", "5.0"))
        self.assertEqual(convert(GERMAN, 1.0), ("20.0", "6.0", "1.0"))

    def test_value_between_table_rows_gives_a_range(self):
        self.assertEqual(convert(FRENCH, 15.5), ("15.5", "5.1", "2.4"))
        self.assertEqual(convert(SWISS, 5.5), ("17.3–17.7", "5.5", "1.7–1.8"))

    def test_input_is_rounded_to_one_decimal(self):
        self.assertEqual(convert(FRENCH, 12.04), convert(FRENCH, 12.0))

    def test_scale_limits_used_by_the_page(self):
        systems = GRADES["SYSTEMS"]
        self.assertEqual((systems[SWISS]["lo"], systems[SWISS]["hi"]), (1.0, 6.0))
        self.assertEqual((systems[GERMAN]["lo"], systems[GERMAN]["hi"]), (1.0, 5.0))

    @unittest.skipIf(pd is None, "needs pandas")
    def test_study_hours_from_calendar_events(self):
        hours = GRADES["compute_duration_hours"]
        self.assertEqual(hours({"start": "2026-12-03T08:15:00", "end": "2026-12-03T09:45:00"}), 1.5)
        self.assertEqual(hours({"start": "2026-12-03", "end": "2026-12-04"}), 1.0)          # all day: default 1 h
        self.assertEqual(hours({"start": "2026-12-03T10:00:00", "end": "2026-12-03T09:00:00"}), 1.0)  # negative
        self.assertEqual(hours({"start": "2026-12-03T10:00:00", "end": "not a dateT"}), 1.0)  # unreadable


class AccountRulesTest(unittest.TestCase):
    def test_password_hash_is_salted_and_checked(self):
        stored = ACCOUNTS["_hash_password"]("correct-horse")
        self.assertTrue(stored.startswith("scrypt$"))
        self.assertNotIn("correct-horse", stored)
        self.assertNotEqual(stored, ACCOUNTS["_hash_password"]("correct-horse"))  # new salt each time
        self.assertTrue(ACCOUNTS["_check_password"]("correct-horse", stored))
        self.assertFalse(ACCOUNTS["_check_password"]("wrong", stored))
        self.assertFalse(ACCOUNTS["_check_password"]("correct-horse", "not-a-hash"))

    def test_invalid_sign_up_is_refused_before_the_database(self):
        def no_database():
            raise AssertionError("the database must not be used for invalid input")

        ACCOUNTS["get_engine"] = no_database
        create = ACCOUNTS["create_user"]
        cases = [
            (("no-at-sign", "lucas", "long-enough"), "Invalid e-mail address."),
            (("lucas@example.com", "lu", "long-enough"), "Username: 3–20 characters"),
            (("lucas@example.com", "lucas schmidt", "long-enough"), "Username: 3–20 characters"),
            (("lucas@example.com", "lucas", "short"), "Password must have at least 8 characters."),
        ]
        for args, message in cases:
            with self.subTest(args=args), self.assertRaisesRegex(ValueError, message):
                create(*args)


if __name__ == "__main__":
    unittest.main()
