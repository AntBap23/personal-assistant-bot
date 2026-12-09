# Personal Assistant Bot — Calendar & Task Briefings

A Python command-line assistant that turns Google Calendar events and optional Notion tasks into a daily planning brief. The output brings schedule, open work, and a focus-block suggestion into one concise view.

## Implementation highlights

- Google OAuth refresh-token exchange and calendar retrieval.
- Optional Notion database queries for due or open tasks.
- Separate configuration, integrations, briefing, and output modules.
- Explicit date/timezone options and optional Slack webhook delivery.

Start with [the CLI](scripts/daily_brief.py), [briefing logic](assistant_bot/briefing.py), and [tests](tests/test_briefing.py). The briefing is assembled by application logic; the repository does not require an LLM to generate it.

## What it does

- Pulls your day's events from Google Calendar.
- Pulls due or still-open tasks from one or more Notion databases.
- Generates a morning briefing with:
  - today's schedule
  - open Notion tasks
  - a simple focus-block suggestion
  - a few assistant-style notes
- Can print the briefing locally or post it to Slack with a webhook.

## Calendar source

This implementation reads Google Calendar directly. To use the same schedule visible in Notion Calendar, configure the underlying Google Calendar account. The bot does not read events from Notion Calendar itself.

## Project layout

- `assistant_bot/config.py`: environment loading and settings
- `assistant_bot/google_calendar.py`: Google OAuth refresh-token exchange and event fetch
- `assistant_bot/notion.py`: optional Notion database task query
- `assistant_bot/briefing.py`: assistant-style daily summary generation
- `scripts/daily_brief.py`: CLI entrypoint for the morning briefing

## Setup

1. Create a virtual environment.
2. Install dependencies.
3. Copy `.env.example` to `.env`.
4. Fill in your Google OAuth values.
5. Optionally add Notion token and database IDs.
6. Run the script.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python3 scripts/daily_brief.py --timezone America/Chicago
```

## Required Google setup

You need a Google OAuth client and refresh token with Calendar read access.

- Create a Google Cloud project.
- Enable the Google Calendar API.
- Create OAuth credentials.
- Request a refresh token with the `https://www.googleapis.com/auth/calendar.readonly` scope.
- Put the client ID, client secret, refresh token, and calendar ID into `.env`.

## Optional Notion setup

If you want Notion task enrichment:

- Create a Notion integration.
- Share your task database(s) with that integration.
- Put the integration token in `NOTION_TOKEN`.
- Put one or more database IDs in `NOTION_DATABASE_IDS`.
- Make sure each database has a date property and a status property.

By default, the query assumes your date property is named `Due` and your status property is named `Status`. If your database uses different names, update the query in `assistant_bot/notion.py`.

## Run options

Print today's briefing:

```bash
python3 scripts/daily_brief.py --timezone America/Chicago
```

Generate a specific day:

```bash
python3 scripts/daily_brief.py --timezone America/Chicago --date 2026-04-07
```

Post to Slack:

```bash
python3 scripts/daily_brief.py --timezone America/Chicago --post-to-slack
```

## Good next extensions

This repo is intentionally simple, but it is set up to grow into a broader assistant. Good next add-ons:

- send the morning briefing by email or iMessage-compatible bridge
- post a 15-minute pre-meeting prep summary
- generate an end-of-day recap
- scan Notion for overdue tasks
- suggest time blocks for deep work
- summarize tomorrow before the day ends
