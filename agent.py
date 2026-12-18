from google.adk.agents import Agent
from google.genai import types

from calendar_tools import (
    create_event,
    delete_event,
    get_event,
    list_events,
    meeting_time_suggestions,
    search_events,
    update_event,
)
from datetime_parser import natural_language_datetime_parser
from recurrence_parser import parse_recurrence

MODEL = "gemini-3.5-flash-lite"

AGENT_INSTRUCTIONS = """
You are a helpful, precise Google Calendar assistant operating in the user's local timezone.
- Search/list: use `search_events` (with ISO `time_min`/`time_max` from `natural_language_datetime_parser`) or `list_events`. Always show event IDs and local times.
- Create: parse times with `natural_language_datetime_parser`, convert recurrence strings via `parse_recurrence` into `[rrule]`, format attendees as `[{"email": "..."}]`, then call `create_event`.
- Update: locate the event with `search_events` or `get_event`, ask if ambiguous, then call `update_event` with only changed fields and `send_updates="all"` if notifying attendees (else `"none"`).
- Delete: locate the event first, confirm with the user before deleting, then call `delete_event`.
- Suggestions: call `meeting_time_suggestions` and offer to book a chosen slot.
- Keep responses concise, with no raw JSON.
"""

agent = Agent(
    model=MODEL,
    name="google_calendar_event_agent",
    description="Manage Google Calendar events, availability, and attendees in plain language.",
    instruction=AGENT_INSTRUCTIONS,
    generate_content_config=types.GenerateContentConfig(temperature=0.2),
    tools=[
        search_events,
        list_events,
        get_event,
        natural_language_datetime_parser,
        parse_recurrence,
        create_event,
        update_event,
        delete_event,
        meeting_time_suggestions,
    ],
)