

import json
import os
import urllib.request
from pathlib import Path
from datetime import datetime, timedelta

import msal


CLIENT_ID = "b2f67648-0ea8-455c-a4c8-a3329f8a51f9"
AUTHORITY = "https://login.microsoftonline.com/consumers"
SCOPES = ["Calendars.ReadWrite", "User.Read"]

CACHE_FILE = Path(__file__).resolve().parent / ".msal_cache.json"


def save_cache(cache):
    if not cache.has_state_changed:
        return

    flags = os.O_WRONLY | os.O_CREAT | os.O_TRUNC
    fd = os.open(CACHE_FILE, flags, 0o600)

    with os.fdopen(fd, "w") as file:
        file.write(cache.serialize())


def get_access_token():
    cache = msal.SerializableTokenCache()

    if CACHE_FILE.exists():
        cache.deserialize(CACHE_FILE.read_text(encoding="utf-8"))

    app = msal.PublicClientApplication(
        CLIENT_ID,
        authority=AUTHORITY,
        token_cache=cache
    )

    accounts = app.get_accounts()

    result = None

    if accounts:
        result = app.acquire_token_silent(
            SCOPES,
            account=accounts[0]
        )

    if not result:
        flow = app.initiate_device_flow(scopes=SCOPES)

        if "user_code" not in flow:
            raise RuntimeError("Could not start Microsoft sign-in.")

        print(flow["message"])
        result = app.acquire_token_by_device_flow(flow)

    save_cache(cache)

    if not result or "access_token" not in result:
        raise RuntimeError("Microsoft authentication failed.")

    return result["access_token"]


def list_events():
    token = get_access_token()

    url = "https://graph.microsoft.com/v1.0/me/calendar/events?$top=5"

    request = urllib.request.Request(
        url,
        headers={"Authorization": f"Bearer {token}"}
    )

    with urllib.request.urlopen(request, timeout=30) as response:
        data = json.load(response)

    events = data.get("value", [])

    print(f"\nOutlook Calendar: {len(events)} events returned")

    for event in events:
        print("-", event.get("subject", "(Untitled)"))


def create_outlook_event(title, date, time, duration_minutes=60):
    start = datetime.strptime(
        f"{date} {time}", "%Y-%m-%d %H:%M"
    )
    end = start + timedelta(minutes=duration_minutes)

    event = {
        "subject": title,
        "start": {
            "dateTime": start.isoformat(),
            "timeZone": "Pacific Standard Time"
        },
        "end": {
            "dateTime": end.isoformat(),
            "timeZone": "Pacific Standard Time"
        }
    }

    token = get_access_token()

    data = json.dumps(event).encode("utf-8")

    request = urllib.request.Request(
        "https://graph.microsoft.com/v1.0/me/calendar/events",
        data=data,
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json"
        },
        method="POST"
    )

    with urllib.request.urlopen(request, timeout=30) as response:
        created_event = json.load(response)

    return created_event



if __name__ == "__main__":
    list_events()
