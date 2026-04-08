from __future__ import annotations

import requests


def post_to_slack(webhook_url: str, text: str) -> None:
    response = requests.post(
        webhook_url,
        json={"text": text},
        timeout=20,
    )
    response.raise_for_status()
