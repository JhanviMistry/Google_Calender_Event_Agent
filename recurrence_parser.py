import re


def parse_recurrence(recurrence_string: str) -> str:
    """Convert natural-language recurrence (e.g., 'every Monday for 5 weeks') to RRULE."""
    m = re.match(
        r"every\s+(\w+)(?:\s+for\s+(\d+)\s+(week|month|year)s?)?",
        recurrence_string.strip(),
        re.IGNORECASE,
    )
    if not m:
        raise ValueError(f"Couldn't parse recurrence string: {recurrence_string}")

    mapping = {
        "daily": "DAILY",
        "weekly": "WEEKLY",
        "monthly": "MONTHLY",
        "yearly": "YEARLY",
        "monday": "WEEKLY;BYDAY=MO",
        "tuesday": "WEEKLY;BYDAY=TU",
        "wednesday": "WEEKLY;BYDAY=WE",
        "thursday": "WEEKLY;BYDAY=TH",
        "friday": "WEEKLY;BYDAY=FR",
        "saturday": "WEEKLY;BYDAY=SA",
        "sunday": "WEEKLY;BYDAY=SU",
    }
    key = m.group(1).lower()
    if key not in mapping:
        raise ValueError(f"Unsupported recurrence frequency: {m.group(1)}")

    rrule = f"RRULE:FREQ={mapping[key]}"
    if m.group(2):
        count = int(m.group(2))
        unit = m.group(3).lower()
        mult = {"week": 1, "month": 4, "year": 52}[unit]
        rrule += f";COUNT={count * mult}"
    return rrule