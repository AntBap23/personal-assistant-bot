from __future__ import annotations

import os
from dataclasses import dataclass


def _load_dotenv(path: str = ".env") -> None:
    if not os.path.exists(path):
        return

    with open(path, "r", encoding="utf-8") as handle:
        for raw_line in handle:
            line = raw_line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, value = line.split("=", 1)
            os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


@dataclass(frozen=True)
class Settings:
    google_client_id: str
    google_client_secret: str
    google_refresh_token: str
    google_calendar_id: str = "primary"
    notion_token: str | None = None
    notion_api_version: str = "2022-06-28"
    notion_database_ids: tuple[str, ...] = ()
    slack_webhook_url: str | None = None

    @classmethod
    def from_env(cls) -> "Settings":
        _load_dotenv()

        database_ids = tuple(
            item.strip()
            for item in os.getenv("NOTION_DATABASE_IDS", "").split(",")
            if item.strip()
        )

        return cls(
            google_client_id=_require("GOOGLE_CLIENT_ID"),
            google_client_secret=_require("GOOGLE_CLIENT_SECRET"),
            google_refresh_token=_require("GOOGLE_REFRESH_TOKEN"),
            google_calendar_id=os.getenv("GOOGLE_CALENDAR_ID", "primary"),
            notion_token=os.getenv("NOTION_TOKEN") or None,
            notion_api_version=os.getenv("NOTION_API_VERSION", "2022-06-28"),
            notion_database_ids=database_ids,
            slack_webhook_url=os.getenv("SLACK_WEBHOOK_URL") or None,
        )


def _require(key: str) -> str:
    value = os.getenv(key)
    if value:
        return value
    raise ValueError(f"Missing required environment variable: {key}")
