from __future__ import annotations

import argparse
import sys
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from assistant_bot.briefing import build_morning_briefing
from assistant_bot.config import Settings
from assistant_bot.google_calendar import GoogleCalendarClient
from assistant_bot.notion import NotionClient
from assistant_bot.output import post_to_slack


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Generate a morning personal assistant briefing."
    )
    parser.add_argument(
        "--timezone",
        default="America/Chicago",
        help="IANA timezone for the daily briefing.",
    )
    parser.add_argument(
        "--date",
        help="Optional date override in YYYY-MM-DD format.",
    )
    parser.add_argument(
        "--post-to-slack",
        action="store_true",
        help="Post the generated briefing to Slack if SLACK_WEBHOOK_URL is set.",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    settings = Settings.from_env()
    timezone = ZoneInfo(args.timezone)
    now = (
        datetime.fromisoformat(f"{args.date}T08:00:00").replace(tzinfo=timezone)
        if args.date
        else datetime.now(timezone)
    )

    calendar_client = GoogleCalendarClient(settings, args.timezone)
    notion_client = NotionClient(settings)

    events = calendar_client.list_events_for_day(now)
    tasks = notion_client.list_tasks_for_day(now.date())

    briefing = build_morning_briefing(now, events, tasks)
    print(briefing.body)

    if args.post_to_slack:
        if not settings.slack_webhook_url:
            raise ValueError("SLACK_WEBHOOK_URL is required when using --post-to-slack")
        post_to_slack(settings.slack_webhook_url, briefing.body)


if __name__ == "__main__":
    main()
