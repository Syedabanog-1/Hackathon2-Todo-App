"""
Natural language date/time parsing for AI Chatbot Todo Manager.
"""
import dateparser
from datetime import datetime
from typing import Optional, Tuple


def parse_natural_datetime(text: str) -> Tuple[Optional[str], Optional[str]]:
    """
    Parse natural language datetime to ISO 8601 date and time.

    Args:
        text: Natural language datetime (e.g., "tomorrow at 5pm", "next Monday", "in 2 days")

    Returns:
        Tuple of (due_date, due_time) in ISO 8601 format
        - due_date: "YYYY-MM-DD" or None
        - due_time: "HH:MM:SS" or None

    Examples:
        >>> parse_natural_datetime("tomorrow at 5pm")
        ("2025-12-11", "17:00:00")

        >>> parse_natural_datetime("next Monday")
        ("2025-12-16", None)

        >>> parse_natural_datetime("in 2 days")
        ("2025-12-12", None)

        >>> parse_natural_datetime("at 3pm today")
        ("2025-12-10", "15:00:00")
    """
    if not text:
        return None, None

    # Parse with dateparser with future preference
    dt = dateparser.parse(text, settings={
        'RETURN_AS_TIMEZONE_AWARE': False,
        'PREFER_DATES_FROM': 'future',
        'RELATIVE_BASE': datetime.now()
    })

    if not dt:
        return None, None

    # Extract date
    due_date = dt.strftime("%Y-%m-%d")

    # Extract time only if explicitly mentioned
    # Check if input contains time keywords
    time_keywords = ['am', 'pm', 'at', ':', "o'clock", 'noon', 'midnight', 'morning', 'afternoon', 'evening', 'night']
    has_time = any(keyword in text.lower() for keyword in time_keywords)

    if has_time and (dt.hour != 0 or dt.minute != 0 or dt.second != 0):
        due_time = dt.strftime("%H:%M:%S")
    else:
        due_time = None

    return due_date, due_time


def parse_date_range_keyword(keyword: str) -> Tuple[Optional[str], Optional[str]]:
    """
    Parse date range keywords like 'today', 'tomorrow', 'this week' into date ranges.

    Args:
        keyword: Date range keyword (e.g., "today", "tomorrow", "this week")

    Returns:
        Tuple of (start_date, end_date) in ISO 8601 format

    Examples:
        >>> parse_date_range_keyword("today")
        ("2025-12-10", "2025-12-10")

        >>> parse_date_range_keyword("tomorrow")
        ("2025-12-11", "2025-12-11")
    """
    keyword = keyword.lower().strip()
    now = datetime.now()

    if keyword == "today":
        date_str = now.strftime("%Y-%m-%d")
        return date_str, date_str

    elif keyword == "tomorrow":
        dt = dateparser.parse("tomorrow", settings={'RETURN_AS_TIMEZONE_AWARE': False})
        if dt:
            date_str = dt.strftime("%Y-%m-%d")
            return date_str, date_str

    elif keyword in ["this week", "week"]:
        start_dt = dateparser.parse("monday this week", settings={'RETURN_AS_TIMEZONE_AWARE': False})
        end_dt = dateparser.parse("sunday this week", settings={'RETURN_AS_TIMEZONE_AWARE': False})
        if start_dt and end_dt:
            return start_dt.strftime("%Y-%m-%d"), end_dt.strftime("%Y-%m-%d")

    elif keyword in ["next week"]:
        start_dt = dateparser.parse("monday next week", settings={'RETURN_AS_TIMEZONE_AWARE': False})
        end_dt = dateparser.parse("sunday next week", settings={'RETURN_AS_TIMEZONE_AWARE': False})
        if start_dt and end_dt:
            return start_dt.strftime("%Y-%m-%d"), end_dt.strftime("%Y-%m-%d")

    # Try parsing as generic date
    dt = dateparser.parse(keyword, settings={'RETURN_AS_TIMEZONE_AWARE': False})
    if dt:
        date_str = dt.strftime("%Y-%m-%d")
        return date_str, date_str

    return None, None
