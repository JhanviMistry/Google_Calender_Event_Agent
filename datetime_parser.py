import datetime
import re
from typing import Optional, Tuple
from zoneinfo import ZoneInfo

import dateparser
from dateutil import parser as dateutil_parser
from tzlocal import get_localzone

DEFAULT_TZ = "Europe/London"


def get_user_timezone() -> str:
    try:
        tz = get_localzone()
        key = getattr(tz, "key", None) or str(tz)
        ZoneInfo(key)
        return key
    except Exception:
        return DEFAULT_TZ


def parse_iso_to_tz(value: str, tz: ZoneInfo) -> datetime.datetime:
    dt = datetime.datetime.fromisoformat(value.replace("Z", "+00:00"))
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=datetime.timezone.utc)
    return dt.astimezone(tz)


def parse_duration(duration: str) -> int:
    match = re.search(
        r"(?:for\s+)?(\d+)\s*(hours?|hrs?|minutes?|mins?)",
        duration,
        re.IGNORECASE,
    )
    if not match:
        raise ValueError(f"Could not parse duration string: {duration}")
    value = int(match.group(1))
    unit = match.group(2).lower()
    return value * 60 if unit.startswith(("h", "hr")) else value


def natural_language_datetime_parser(
    datetime_str: str,
    duration: Optional[str] = "1 hour",
    preferred_time: Optional[str] = None,
) -> Tuple[str, str, Optional[Tuple[str, str]]]:
    """Parse a natural-language date/time in local TZ into (start_utc_iso, end_utc_iso, window)."""
    tz_name = get_user_timezone()
    tz = ZoneInfo(tz_name)

    time_window: Optional[Tuple[str, str]] = None
    if preferred_time:
        low = preferred_time.lower().strip()
        windows = {
            "morning": ("09:00", "12:00"),
            "afternoon": ("12:00", "17:00"),
            "evening": ("17:00", "21:00"),
        }
        if low in windows:
            time_window = windows[low]
        else:
            m = re.match(
                r"(\d{1,2}(?::\d{2})?\s*(?:am|pm)?)\s*(?:to|-)\s*(\d{1,2}(?::\d{2})?\s*(?:am|pm)?)",
                low,
            )
            if m:
                t1 = dateutil_parser.parse(m.group(1)).strftime("%H:%M")
                t2 = dateutil_parser.parse(m.group(2)).strftime("%H:%M")
                time_window = (t1, t2)

    parsed = dateparser.parse(
        datetime_str,
        languages=["en"],
        settings={
            "TIMEZONE": tz_name,
            "TO_TIMEZONE": "UTC",
            "RETURN_AS_TIMEZONE_AWARE": True,
            "PREFER_DATES_FROM": "future",
            "DATE_ORDER": "DMY",
        },
    )
    if parsed is None:
        dt = dateutil_parser.parse(datetime_str, fuzzy=True)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=tz)
        parsed = dt.astimezone(datetime.timezone.utc)
    else:
        parsed = parsed.astimezone(datetime.timezone.utc)

    duration_minutes = parse_duration(duration or "1 hour")
    end_dt = parsed + datetime.timedelta(minutes=duration_minutes)

    return (
        parsed.isoformat().replace("+00:00", "Z"),
        end_dt.isoformat().replace("+00:00", "Z"),
        time_window,
    )