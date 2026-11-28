"""Date calculation and parsing tools for LifeOps AI."""

import re
from datetime import date, datetime, timedelta
from typing import Dict, Any, Union, Optional


def parse_date_string(date_str: str) -> date:
    """
    Parses various date formats into a standard python date object.
    Supports:
    - ISO formats: '2026-11-20', '2026/11/20'
    - Natural dates: '20 November 2026', '20 Nov 2026', 'November 20, 2026', '20th November'
    - Relative words: 'today', 'tomorrow'
    """
    if not date_str:
        raise ValueError("Due date string cannot be empty.")

    s = date_str.strip().lower()
    today = date.today()

    if s in ["today"]:
        return today
    if s in ["tomorrow"]:
        return today + timedelta(days=1)
    if s in ["yesterday"]:
        return today - timedelta(days=1)

    # Remove ordinal suffixes: 1st, 2nd, 3rd, 4th -> 1, 2, 3, 4
    s_clean = re.sub(r"(\d+)(st|nd|rd|th)", r"\1", s)

    # Try standard formats
    formats = [
        "%Y-%m-%d",
        "%d-%m-%Y",
        "%Y/%m/%d",
        "%d/%m/%Y",
        "%d %B %Y",
        "%d %b %Y",
        "%B %d %Y",
        "%b %d %Y",
        "%B %d, %Y",
        "%b %d, %Y",
        "%d %B",
        "%d %b",
        "%B %d",
        "%b %d",
    ]

    for fmt in formats:
        try:
            dt = datetime.strptime(s_clean, fmt)
            # If format did not include year (parsed as 1900), infer year
            year = dt.year
            if year == 1900:
                year = today.year
                # If date in current year is already far in past (>90 days), might be next year
                target = date(year, dt.month, dt.day)
                if (today - target).days > 90:
                    year += 1
            return date(year, dt.month, dt.day)
        except ValueError:
            continue

    # Fallback to ISO format regex
    iso_match = re.search(r"(\d{4})-(\d{1,2})-(\d{1,2})", s)
    if iso_match:
        y, m, d = int(iso_match.group(1)), int(iso_match.group(2)), int(iso_match.group(3))
        return date(y, m, d)

    raise ValueError(f"Could not parse date '{date_str}'. Please use format YYYY-MM-DD or 'DD Month YYYY'.")


def calculate_days_remaining(due_date: Union[str, date]) -> Dict[str, Any]:
    """
    Calculates number of days remaining until a deadline from the actual current date.
    
    Inputs:
    - due_date: ISO date string or natural date string (e.g. '2026-11-20', '20 November')
    
    Outputs:
    - days_remaining: integer (negative if overdue)
    - is_overdue: boolean
    - is_today: boolean
    - human_status: readable description
    - formatted_due_date: 'YYYY-MM-DD'
    """
    try:
        if isinstance(due_date, (datetime, date)):
            parsed_date = due_date if isinstance(due_date, date) else due_date.date()
        else:
            parsed_date = parse_date_string(str(due_date))
    except Exception as e:
        return {
            "success": False,
            "error": f"Invalid date format: {str(e)}",
            "days_remaining": None,
            "is_overdue": False,
            "is_today": False,
            "human_status": "Invalid date"
        }

    today = date.today()
    delta = (parsed_date - today).days

    if delta < 0:
        human_status = f"Overdue by {abs(delta)} day(s)"
        is_overdue = True
        is_today = False
    elif delta == 0:
        human_status = "Due today!"
        is_overdue = False
        is_today = True
    elif delta == 1:
        human_status = "Due tomorrow!"
        is_overdue = False
        is_today = False
    else:
        human_status = f"{delta} days remaining"
        is_overdue = False
        is_today = False

    return {
        "success": True,
        "due_date": parsed_date.isoformat(),
        "days_remaining": delta,
        "is_overdue": is_overdue,
        "is_today": is_today,
        "human_status": human_status,
        "current_date": today.isoformat()
    }
