from __future__ import annotations

from dataclasses import dataclass
from datetime import date

import requests

from assistant_bot.config import Settings


@dataclass(frozen=True)
class NotionTask:
    title: str
    status: str | None
    due_date: str | None
    url: str


class NotionClient:
    def __init__(self, settings: Settings) -> None:
        self._settings = settings

    def list_tasks_for_day(self, target_day: date) -> list[NotionTask]:
        if not self._settings.notion_token or not self._settings.notion_database_ids:
            return []

        tasks: list[NotionTask] = []
        for database_id in self._settings.notion_database_ids:
            response = requests.post(
                f"https://api.notion.com/v1/databases/{database_id}/query",
                headers={
                    "Authorization": f"Bearer {self._settings.notion_token}",
                    "Notion-Version": self._settings.notion_api_version,
                    "Content-Type": "application/json",
                },
                json={
                    "page_size": 50,
                    "filter": {
                        "or": [
                            {
                                "property": "Due",
                                "date": {"equals": target_day.isoformat()},
                            },
                            {
                                "property": "Status",
                                "status": {"does_not_equal": "Done"},
                            },
                        ]
                    },
                },
                timeout=20,
            )
            response.raise_for_status()

            for row in response.json().get("results", []):
                properties = row.get("properties", {})
                tasks.append(
                    NotionTask(
                        title=_extract_title(properties) or "Untitled task",
                        status=_extract_status(properties),
                        due_date=_extract_due_date(properties),
                        url=row.get("url", ""),
                    )
                )
        return tasks


def _extract_title(properties: dict) -> str | None:
    for value in properties.values():
        if value.get("type") == "title":
            items = value.get("title", [])
            return "".join(item.get("plain_text", "") for item in items).strip() or None
    return None


def _extract_status(properties: dict) -> str | None:
    for value in properties.values():
        if value.get("type") == "status":
            status = value.get("status")
            return status.get("name") if status else None
    return None


def _extract_due_date(properties: dict) -> str | None:
    for value in properties.values():
        if value.get("type") == "date":
            date_value = value.get("date")
            return date_value.get("start") if date_value else None
    return None
