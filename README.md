# Personal Assistant Bot

This project creates a lightweight personal assistant that can generate a morning daily briefing from the same Google Calendar that shows up inside Notion Calendar, then optionally enrich that briefing with tasks from your Notion workspace.

## What it does

- Pulls your day's events from Google Calendar.
- Pulls due or still-open tasks from one or more Notion databases.
- Generates a morning briefing with:
  - today's schedule
  - open Notion tasks
  - a simple focus-block suggestion
  - a few assistant-style notes
- Can print the briefing locally or post it to Slack with a webhook.

## Important limitation

Notion Calendar does not currently expose a general read-your-calendar-events API. The practical way to support your Notion Calendar schedule is to connect this bot to the Google Calendar account that Notion Calendar is already showing.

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
