from __future__ import annotations

import unittest
from datetime import datetime
from zoneinfo import ZoneInfo

from assistant_bot.briefing import build_morning_briefing
from assistant_bot.google_calendar import CalendarEvent
from assistant_bot.notion import NotionTask


class BuildMorningBriefingTests(unittest.TestCase):
    def test_briefing_contains_schedule_tasks_and_notes(self) -> None:
        tz = ZoneInfo("America/Chicago")
        now = datetime(2026, 4, 7, 8, 0, tzinfo=tz)
        events = [
            CalendarEvent(
                title="Team Sync",
                start=datetime(2026, 4, 7, 9, 0, tzinfo=tz),
                end=datetime(2026, 4, 7, 9, 30, tzinfo=tz),
                meeting_link="https://meet.google.com/example",
            ),
            CalendarEvent(
                title="1:1",
                start=datetime(2026, 4, 7, 11, 0, tzinfo=tz),
                end=datetime(2026, 4, 7, 11, 30, tzinfo=tz),
            ),
        ]
        tasks = [
            NotionTask(
                title="Finish project brief",
                status="In progress",
                due_date="2026-04-07",
                url="https://www.notion.so/example",
            )
        ]

        briefing = build_morning_briefing(now, events, tasks)

        self.assertIn("Daily Briefing for Tuesday, April 07", briefing.body)
        self.assertIn("9:00 AM - 9:30 AM: Team Sync", briefing.body)
        self.assertIn("Finish project brief [In progress] due 2026-04-07", briefing.body)
        self.assertIn("Best focus block: 9:30 AM to 11:00 AM.", briefing.body)


if __name__ == "__main__":
    unittest.main()
