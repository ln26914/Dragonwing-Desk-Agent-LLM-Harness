
from datetime import datetime

from outlook_adapter import create_outlook_event


def create_calendar(arguments):
    title = arguments["title"]
    date = arguments["date"]
    time = arguments["time"]

    if not isinstance(title, str) or not title.strip():
        raise ValueError("An event title is required.")

    if not isinstance(date, str) or not isinstance(time, str):
        raise ValueError("Date and time must be strings.")

    if len(title) > 200:
        raise ValueError("Event title is too long.")

    datetime.strptime(date, "%Y-%m-%d")
    datetime.strptime(time, "%H:%M")

    return create_outlook_event(
        title=title,
        date=date,
        time=time,
        duration_minutes=60
    )


TOOLS = {
    "create_outlook_event": create_calendar
}
