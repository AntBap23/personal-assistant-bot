from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime

from assistant_bot.google_calendar import CalendarEvent
from assistant_bot.notion import NotionTask


@dataclass(frozen=True)
class DailyBriefing:
    title: str
    body: str


def build_morning_briefing(
    now: datetime,
    events: list[CalendarEvent],
    tasks: list[NotionTask],
) -> DailyBriefing:
    date_label = now.strftime("%A, %B %d")
    lines = [f"# Daily Briefing for {date_label}", ""]

    lines.extend(_build_schedule_section(events))
    lines.append("")
    lines.extend(_build_task_section(tasks))
    lines.append("")
    lines.extend(_build_assistant_section(events, tasks))

    return DailyBriefing(
        title=f"Daily schedule for {date_label}",
        body="\n".join(lines).strip(),
    )


def _build_schedule_section(events: list[CalendarEvent]) -> list[str]:
    section = ["## Schedule"]
    if not events:
        section.append("- No calendar events today.")
        return section

    for event in events:
        if event.is_all_day:
            time_label = "All day"
        else:
            time_label = f"{event.start.strftime('%-I:%M %p')} - {event.end.strftime('%-I:%M %p')}"

        extra_bits = [bit for bit in [event.location, event.meeting_link] if bit]
        suffix = f" ({' | '.join(extra_bits)})" if extra_bits else ""
        section.append(f"- {time_label}: {event.title}{suffix}")
    return section


def _build_task_section(tasks: list[NotionTask]) -> list[str]:
    section = ["## Notion Tasks"]
    if not tasks:
        section.append("- No Notion tasks were pulled in.")
        return section

    for task in tasks[:8]:
        status = f" [{task.status}]" if task.status else ""
        due = f" due {task.due_date}" if task.due_date else ""
        section.append(f"- {task.title}{status}{due}")
    return section


def _build_assistant_section(
    events: list[CalendarEvent], tasks: list[NotionTask]
) -> list[str]:
    section = ["## Assistant Notes"]

    if events:
        first_event = next((event for event in events if not event.is_all_day), None)
        if first_event:
            section.append(
                f"- First meeting starts at {first_event.start.strftime('%-I:%M %p')}. Try to protect 30 quiet minutes before it."
            )

        focus_windows = _find_focus_windows(events)
        if focus_windows:
            start, end = focus_windows[0]
            section.append(
                f"- Best focus block: {start.strftime('%-I:%M %p')} to {end.strftime('%-I:%M %p')}."
            )

    open_tasks = [task for task in tasks if (task.status or "").lower() != "done"]
    if open_tasks:
        section.append(f"- You have {len(open_tasks)} open Notion task(s) still in play today.")
    else:
        section.append("- Task load looks light today.")

    section.append(
        "- This bot can also be extended to post to Slack, draft a prep note before meetings, or send an end-of-day recap."
    )
    return section


def _find_focus_windows(
    events: list[CalendarEvent],
) -> list[tuple[datetime, datetime]]:
    timed_events = [event for event in events if not event.is_all_day]
    windows: list[tuple[datetime, datetime]] = []

    for earlier, later in zip(timed_events, timed_events[1:]):
        gap = later.start - earlier.end
        if gap.total_seconds() >= 45 * 60:
            windows.append((earlier.end, later.start))
    return windows
