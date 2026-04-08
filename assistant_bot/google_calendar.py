from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

import requests

from assistant_bot.config import Settings


GOOGLE_TOKEN_URL = "https://oauth2.googleapis.com/token"
GOOGLE_EVENTS_URL = "https://www.googleapis.com/calendar/v3/calendars/{calendar_id}/events"


@dataclass(frozen=True)
class CalendarEvent:
    title: str
    start: datetime
    end: datetime
    location: str | None = None
    description: str | None = None
    meeting_link: str | None = None

    @property
    def is_all_day(self) -> bool:
        return (
            self.start.hour == 0
            and self.start.minute == 0
            and self.end - self.start >= timedelta(days=1)
        )


class GoogleCalendarClient:
    def __init__(self, settings: Settings, timezone_name: str) -> None:
        self._settings = settings
        self._timezone = ZoneInfo(timezone_name)

    def list_events_for_day(self, target_day: datetime) -> list[CalendarEvent]:
        access_token = self._exchange_refresh_token()
        day_start = target_day.astimezone(self._timezone).replace(
            hour=0, minute=0, second=0, microsecond=0
        )
        day_end = day_start + timedelta(days=1)

        response = requests.get(
            GOOGLE_EVENTS_URL.format(calendar_id=self._settings.google_calendar_id),
            headers={"Authorization": f"Bearer {access_token}"},
            params={
                "singleEvents": "true",
                "orderBy": "startTime",
                "timeMin": day_start.isoformat(),
                "timeMax": day_end.isoformat(),
            },
            timeout=20,
        )
        response.raise_for_status()

        events: list[CalendarEvent] = []
        for item in response.json().get("items", []):
            status = item.get("status")
            if status == "cancelled":
                continue

            start = _parse_google_datetime(item["start"], self._timezone)
            end = _parse_google_datetime(item["end"], self._timezone)
            conference = item.get("hangoutLink")

            events.append(
                CalendarEvent(
                    title=item.get("summary", "Untitled event"),
                    start=start,
                    end=end,
                    location=item.get("location"),
                    description=item.get("description"),
                    meeting_link=conference,
                )
            )
        return events

    def _exchange_refresh_token(self) -> str:
        response = requests.post(
            GOOGLE_TOKEN_URL,
            data={
                "client_id": self._settings.google_client_id,
                "client_secret": self._settings.google_client_secret,
                "refresh_token": self._settings.google_refresh_token,
                "grant_type": "refresh_token",
            },
            timeout=20,
        )
        response.raise_for_status()
        return response.json()["access_token"]


def _parse_google_datetime(payload: dict[str, str], timezone: ZoneInfo) -> datetime:
    if "dateTime" in payload:
        return datetime.fromisoformat(payload["dateTime"].replace("Z", "+00:00")).astimezone(
            timezone
        )

    date_only = datetime.fromisoformat(payload["date"])
    return date_only.replace(tzinfo=timezone)
