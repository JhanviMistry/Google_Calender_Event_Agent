import datetime
import os
from typing import Dict, List, Optional
from zoneinfo import ZoneInfo

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

from datetime_parser import (
    get_user_timezone,
    natural_language_datetime_parser,
    parse_duration,
    parse_iso_to_tz,
)

SCOPES = ["https://www.googleapis.com/auth/calendar"]


def get_calendar_service():
    creds = None
    if os.path.exists("token.json"):
        try:
            creds = Credentials.from_authorized_user_file("token.json", SCOPES)
        except (UnicodeDecodeError, ValueError):
            os.remove("token.json")

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file("credentials.json", SCOPES)
            creds = flow.run_local_server(port=0)
        with open("token.json", "w", encoding="utf-8") as token:
            token.write(creds.to_json())

    return build("calendar", "v3", credentials=creds)


def search_events(
    query: Optional[str] = None,
    time_min: Optional[str] = None,
    time_max: Optional[str] = None,
    max_results: int = 10,
    calendar_id: str = "primary",
) -> List[str]:
    service = get_calendar_service()
    params = {
        "calendarId": calendar_id,
        "maxResults": max_results,
        "singleEvents": True,
        "orderBy": "startTime",
    }
    if query:
        params["q"] = query
    if time_min:
        params["timeMin"] = time_min
    if time_max:
        params["timeMax"] = time_max

    try:
        items = service.events().list(**params).execute().get("items", [])
        if not items:
            return ["No events found."]
        tz = ZoneInfo(get_user_timezone())
        output = []
        for ev in items:
            raw_start = ev["start"].get("dateTime", ev["start"].get("date"))
            if "dateTime" in ev["start"]:
                formatted = parse_iso_to_tz(raw_start, tz).strftime("%Y-%m-%d %I:%M %p %Z")
            else:
                formatted = raw_start
            output.append(f"{formatted} - {ev.get('summary', '(No title)')} - ID: {ev['id']}")
        return output
    except HttpError as error:
        raise ValueError(f"Failed to fetch events: {error}") from error


def list_events(max_results: int = 10) -> List[str]:
    now_iso = datetime.datetime.now(datetime.timezone.utc).isoformat()
    return search_events(time_min=now_iso, max_results=max_results)


def get_event(event_id: str, calendar_id: str = "primary") -> dict:
    service = get_calendar_service()
    try:
        return service.events().get(calendarId=calendar_id, eventId=event_id).execute()
    except HttpError as error:
        raise ValueError(f"Failed to fetch event: {error}") from error


def create_event(
    summary: str,
    start_time: str,
    end_time: str,
    location: str = "",
    description: str = "",
    recurrence: Optional[List[str]] = None,
    attendees: Optional[List[Dict[str, str]]] = None,
    calendar_id: str = "primary",
) -> str:
    tz_name = get_user_timezone()
    service = get_calendar_service()
    body = {
        "summary": summary,
        "start": {"dateTime": start_time, "timeZone": tz_name},
        "end": {"dateTime": end_time, "timeZone": tz_name},
    }
    if location.strip():
        body["location"] = location.strip()
    if description.strip():
        body["description"] = description.strip()
    if recurrence:
        body["recurrence"] = recurrence
    if attendees:
        body["attendees"] = attendees

    try:
        created = service.events().insert(calendarId=calendar_id, body=body).execute()
        return f"Event created: {created.get('htmlLink', created.get('id'))}"
    except HttpError as error:
        raise ValueError(f"Couldn't create event: {error}") from error


def update_event(
    event_id: str,
    summary: Optional[str] = None,
    start_time: Optional[str] = None,
    end_time: Optional[str] = None,
    location: Optional[str] = None,
    description: Optional[str] = None,
    recurrence: Optional[List[str]] = None,
    attendees: Optional[List[Dict[str, str]]] = None,
    calendar_id: str = "primary",
    send_updates: str = "none",
) -> str:
    tz_name = get_user_timezone()
    service = get_calendar_service()
    body = {}
    if summary is not None:
        body["summary"] = summary
    if start_time is not None:
        body["start"] = {"dateTime": start_time, "timeZone": tz_name}
    if end_time is not None:
        body["end"] = {"dateTime": end_time, "timeZone": tz_name}
    if location is not None:
        body["location"] = location
    if description is not None:
        body["description"] = description
    if recurrence is not None:
        body["recurrence"] = recurrence
    if attendees is not None:
        body["attendees"] = attendees
    if not body:
        raise ValueError("No fields provided to update.")

    try:
        updated = service.events().patch(
            calendarId=calendar_id,
            eventId=event_id,
            body=body,
            sendUpdates=send_updates,
        ).execute()
        return f"Event updated: {updated.get('htmlLink', updated.get('id'))}"
    except HttpError as error:
        raise ValueError(f"Couldn't update event: {error}") from error


def delete_event(event_id: str, calendar_id: str = "primary", send_updates: str = "none") -> str:
    service = get_calendar_service()
    try:
        service.events().delete(
            calendarId=calendar_id,
            eventId=event_id,
            sendUpdates=send_updates,
        ).execute()
        return "Event deleted successfully."
    except HttpError as error:
        raise ValueError(f"Couldn't delete event: {error}") from error


def meeting_time_suggestions(
    datetime_str: str,
    duration: str = "1 hour",
    preferred_time: Optional[str] = None,
    calendar_id: str = "primary",
    max_suggestions: int = 3,
) -> List[str]:
    service = get_calendar_service()
    tz = ZoneInfo(get_user_timezone())

    start_iso, _, time_window = natural_language_datetime_parser(datetime_str, duration, preferred_time)
    parsed_date = parse_iso_to_tz(start_iso, tz)
    day_start = parsed_date.replace(hour=0, minute=0, second=0, microsecond=0)
    day_end = day_start + datetime.timedelta(days=1)
    duration_minutes = parse_duration(duration)

    body = {
        "timeMin": day_start.astimezone(datetime.timezone.utc).isoformat(),
        "timeMax": day_end.astimezone(datetime.timezone.utc).isoformat(),
        "items": [{"id": calendar_id}],
    }
    try:
        busy_raw = (
            service.freebusy()
            .query(body=body)
            .execute()
            .get("calendars", {})
            .get(calendar_id, {})
            .get("busy", [])
        )
    except HttpError as error:
        raise ValueError(f"Couldn't query free/busy status: {error}") from error

    busy_slots = [
        (parse_iso_to_tz(b["start"], tz), parse_iso_to_tz(b["end"], tz))
        for b in busy_raw
    ]

    free_slots = []
    cursor = day_start
    delta = datetime.timedelta(minutes=duration_minutes)
    while cursor + delta <= day_end:
        slot_end = cursor + delta
        overlaps = any(not (slot_end <= b_start or cursor >= b_end) for b_start, b_end in busy_slots)
        in_window = True
        if time_window:
            start_hm = cursor.strftime("%H:%M")
            end_hm = slot_end.strftime("%H:%M")
            in_window = start_hm >= time_window[0] and end_hm <= time_window[1]
        if not overlaps and in_window:
            free_slots.append((cursor, slot_end))
        cursor += datetime.timedelta(minutes=30)

    if not free_slots:
        return [f"No available slots found for {duration} on {day_start.strftime('%Y-%m-%d')}."]

    return [
        f"{s.strftime('%Y-%m-%d %I:%M %p %Z')} - {e.strftime('%I:%M %p %Z')}"
        for s, e in free_slots[:max_suggestions]
    ]