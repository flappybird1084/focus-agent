import os
import pickle
import re
from datetime import datetime, timedelta, timezone
from typing import List, Dict, Any, Optional

import schoolopy
from dotenv import load_dotenv
from google.auth.exceptions import RefreshError
from google.auth.transport.requests import Request
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from langchain.tools import tool

load_dotenv()

SCOPES = ["https://www.googleapis.com/auth/calendar.readonly"]

# Reuse the Schoology client to look up assignments/sections by ID.
sc = schoolopy.Schoology(
    schoolopy.Auth(os.getenv("SCHOOLOGY_KEY"), os.getenv("SCHOOLOGY_SECRET"))
)

ASSIGNMENT_ID_PATTERN = re.compile(r"/assignment/(\d+)|aid=(\d+)", re.IGNORECASE)


def authenticate_google_calendar():
    """Authenticate and return the Google Calendar service object."""
    creds = None
    token_file = os.getenv("GOOGLE_CALENDAR_TOKEN_FILE", "token.pickle")

    if os.path.exists(token_file):
        with open(token_file, "rb") as token:
            creds = pickle.load(token)

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            try:
                creds.refresh(Request())
            except RefreshError:
                creds = None
        else:
            if not os.path.exists("credentials.json"):
                print(
                    "Error: credentials.json not found. Please download OAuth credentials from Google Cloud Console."
                )
                return None

            try:
                flow = InstalledAppFlow.from_client_secrets_file(
                    "credentials.json", SCOPES
                )
                creds = flow.run_local_server(port=0)
                with open(token_file, "wb") as token:
                    pickle.dump(creds, token)
                print(f"Authentication successful! Credentials saved to {token_file}")
            except Exception as e:
                print(f"Error during authentication: {str(e)}")
                return None

    if creds:
        return build("calendar", "v3", credentials=creds)
    return None


def _list_all_calendars(service) -> List[Dict[str, Any]]:
    """Return every calendar accessible to the authenticated user."""
    calendars: List[Dict[str, Any]] = []
    page_token: Optional[str] = None

    while True:
        response = service.calendarList().list(pageToken=page_token).execute()
        calendars.extend(response.get("items", []))
        page_token = response.get("nextPageToken")
        if not page_token:
            break

    return calendars


def _build_schoology_assignment_lookup() -> Dict[str, Dict[str, Any]]:
    """
    Build a map of assignment_id -> section/assignment context by walking
    the user's sections. No caching; computed per tool call.
    """
    lookup: Dict[str, Dict[str, Any]] = {}
    try:
        sections = sc.get_sections()
    except Exception:
        return lookup

    for section in sections:
        try:
            assignments = sc.get_assignments(section.id)
        except Exception:
            continue

        for assignment in assignments:
            lookup[str(assignment.id)] = {
                "section_id": section.id,
                "section_title": getattr(section, "course_title", ""),
                "assignment_title": getattr(assignment, "title", ""),
                "assignment_id": assignment.id,
                "due": getattr(assignment, "due", None),
            }
    return lookup


def _extract_assignment_id(text: Optional[str]) -> Optional[str]:
    if not text:
        return None
    match = ASSIGNMENT_ID_PATTERN.search(text)
    if not match:
        return None
    group = match.group(1) or match.group(2)
    return group


def _format_event(
    event: Dict[str, Any],
    calendar_name: str,
    assignment_lookup: Optional[Dict[str, Dict[str, Any]]],
) -> Dict[str, Any]:
    """Normalize the event payload and enrich with Schoology context when possible."""
    start = event["start"].get("dateTime", event["start"].get("date"))
    end = event["end"].get("dateTime", event["end"].get("date"))
    start = _to_local_time_str(start)
    end = _to_local_time_str(end)
    formatted = {
        "summary": event.get("summary", "No title"),
        "start": start,
        "end": end,
        "description": event.get("description", ""),
        "location": event.get("location", ""),
        "id": event["id"],
        "calendar": calendar_name,
    }

    if assignment_lookup:
        assignment_id = (
            _extract_assignment_id(formatted["description"])
            or _extract_assignment_id(formatted["location"])
            or _extract_assignment_id(formatted["summary"])
        )
        if assignment_id:
            formatted["schoology_assignment_id"] = assignment_id
            details = assignment_lookup.get(assignment_id)
            if details:
                formatted["schoology_section_id"] = details.get("section_id")
                formatted["schoology_section_title"] = details.get("section_title")
                formatted["schoology_assignment_title"] = details.get(
                    "assignment_title"
                )
                formatted["schoology_due"] = details.get("due")
    return formatted


def _to_local_time_str(value: Optional[str]) -> Optional[str]:
    if not value or "T" not in value:
        return value
    try:
        if value.endswith("Z"):
            parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
        else:
            parsed = datetime.fromisoformat(value)
    except ValueError:
        return value
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=timezone.utc)
    return parsed.astimezone().isoformat()


def _collect_events_from_all_calendars(
    service,
    *,
    time_min: str,
    time_max: Optional[str],
    max_total: int,
    query: Optional[str] = None,
    assignment_lookup: Optional[Dict[str, Dict[str, Any]]] = None,
) -> List[Dict[str, Any]]:
    """Gather events from every calendar and normalize the result."""
    calendars = _list_all_calendars(service)
    events: List[Dict[str, Any]] = []

    for calendar in calendars:
        list_kwargs: Dict[str, Any] = {
            "calendarId": calendar["id"],
            "timeMin": time_min,
            "maxResults": max_total,
            "singleEvents": True,
            "orderBy": "startTime",
        }
        if time_max:
            list_kwargs["timeMax"] = time_max
        if query:
            list_kwargs["q"] = query

        request = service.events().list(**list_kwargs)
        response = request.execute()
        calendar_events = response.get("items", [])
        calendar_name = calendar.get("summary", calendar.get("id", "Unknown calendar"))

        for event in calendar_events:
            events.append(
                _format_event(event, calendar_name, assignment_lookup)
            )

    events.sort(key=lambda event: event["start"])
    return events[:max_total] if max_total else events


@tool
def get_google_calendar_events_next_24_hours() -> List[Dict[str, Any]]:
    """Get events from Google Calendar in the next 24 hours (enriched with Schoology context when available)."""
    try:
        service = authenticate_google_calendar()
        if not service:
            return [
                {
                    "message": "Google Calendar is not authorized. Please set up credentials to access calendar events."
                }
            ]

        now = datetime.now().astimezone()
        later = now + timedelta(hours=24)
        now_str = now.isoformat()
        later_str = later.isoformat()

        events = _collect_events_from_all_calendars(
            service,
            time_min=now_str,
            time_max=later_str,
            max_total=10,
            assignment_lookup=_build_schoology_assignment_lookup(),
        )

        if not events:
            return [{"message": "No upcoming events found in the next 24 hours."}]

        return events
    except Exception as e:
        return [
            {"message": f"Google Calendar is not properly configured. Error: {str(e)}"}
        ]


@tool
def get_google_calendar_events_next_week() -> List[Dict[str, Any]]:
    """Get events from Google Calendar in the next week (enriched with Schoology context when available)."""
    try:
        service = authenticate_google_calendar()
        if not service:
            return [
                {
                    "message": "Google Calendar is not authorized. Please set up credentials to access calendar events."
                }
            ]

        now = datetime.now().astimezone()
        later = now + timedelta(days=7)
        now_str = now.isoformat()
        later_str = later.isoformat()

        events = _collect_events_from_all_calendars(
            service,
            time_min=now_str,
            time_max=later_str,
            max_total=20,
            assignment_lookup=_build_schoology_assignment_lookup(),
        )

        if not events:
            return [{"message": "No upcoming events found in the next week."}]

        return events
    except Exception as e:
        return [
            {"message": f"Google Calendar is not properly configured. Error: {str(e)}"}
        ]


@tool
def get_google_calendar_events_today() -> List[Dict[str, Any]]:
    """Get events from Google Calendar for today (enriched with Schoology context when available)."""
    try:
        service = authenticate_google_calendar()
        if not service:
            return [
                {
                    "message": "Google Calendar is not authorized. Please set up credentials to access calendar events."
                }
            ]

        now = datetime.now().astimezone()
        start_of_day = now.replace(hour=0, minute=0, second=0, microsecond=0)
        end_of_day = start_of_day + timedelta(days=1)
        start_str = start_of_day.isoformat()
        end_str = end_of_day.isoformat()

        events = _collect_events_from_all_calendars(
            service,
            time_min=start_str,
            time_max=end_str,
            max_total=15,
            assignment_lookup=_build_schoology_assignment_lookup(),
        )

        if not events:
            return [{"message": "No events found for today."}]

        return events
    except Exception as e:
        return [
            {"message": f"Google Calendar is not properly configured. Error: {str(e)}"}
        ]


@tool
def search_google_calendar_events(query: str) -> List[Dict[str, Any]]:
    """Search for events in Google Calendar by keyword (enriched with Schoology context when available)."""
    try:
        service = authenticate_google_calendar()
        if not service:
            return [
                {
                    "message": "Google Calendar is not authorized. Please set up credentials to access calendar events."
                }
            ]

        now = datetime.now().astimezone()
        later = now + timedelta(days=30)
        now_str = now.isoformat()
        later_str = later.isoformat()

        events = _collect_events_from_all_calendars(
            service,
            time_min=now_str,
            time_max=later_str,
            max_total=10,
            query=query,
            assignment_lookup=_build_schoology_assignment_lookup(),
        )

        if not events:
            return [{"message": f"No events found matching '{query}'."}]

        return events
    except Exception as e:
        return [
            {"message": f"Google Calendar is not properly configured. Error: {str(e)}"}
        ]


@tool
def get_google_calendar_events_by_date_range(
    start_date: str, end_date: str
) -> List[Dict[str, Any]]:
    """Get events from Google Calendar within a specific date range (enriched with Schoology context when available)."""
    try:
        service = authenticate_google_calendar()
        if not service:
            return [
                {
                    "message": "Google Calendar is not authorized. Please set up credentials to access calendar events."
                }
            ]

        local_tz = datetime.now().astimezone().tzinfo
        start_dt = datetime.strptime(start_date, "%Y-%m-%d").replace(tzinfo=local_tz)
        end_dt = datetime.strptime(end_date, "%Y-%m-%d").replace(tzinfo=local_tz)
        start_str = start_dt.isoformat()
        end_str = end_dt.isoformat()

        events = _collect_events_from_all_calendars(
            service,
            time_min=start_str,
            time_max=end_str,
            max_total=50,
            assignment_lookup=_build_schoology_assignment_lookup(),
        )

        if not events:
            return [{"message": f"No events found between {start_date} and {end_date}."}]

        return events
    except ValueError:
        return [
            {
                "message": "Invalid date format. Please use YYYY-MM-DD format for both start and end dates."
            }
        ]
    except Exception as e:
        return [
            {"message": f"Google Calendar is not properly configured. Error: {str(e)}"}
        ]


@tool
def get_google_calendar_events_by_relative_range(
    days_from: int, days_to: int
) -> List[Dict[str, Any]]:
    """Get events from Google Calendar within a relative date range (enriched with Schoology context when available)."""
    try:
        service = authenticate_google_calendar()
        if not service:
            return [
                {
                    "message": "Google Calendar is not authorized. Please set up credentials to access calendar events."
                }
            ]

        now = datetime.now().astimezone()
        start_dt = now + timedelta(days=days_from)
        end_dt = now + timedelta(days=days_to)
        start_str = start_dt.isoformat()
        end_str = end_dt.isoformat()

        events = _collect_events_from_all_calendars(
            service,
            time_min=start_str,
            time_max=end_str,
            max_total=50,
            assignment_lookup=_build_schoology_assignment_lookup(),
        )

        if not events:
            return [
                {
                    "message": f"No events found between {days_from} and {days_to} days from now."
                }
            ]

        return events
    except Exception as e:
        return [
            {"message": f"Google Calendar is not properly configured. Error: {str(e)}"}
        ]


def get_google_calendar_tools():
    """Return a list of all Google Calendar tools (Schoology-enriched)."""
    return [
        get_google_calendar_events_next_24_hours,
        get_google_calendar_events_next_week,
        get_google_calendar_events_today,
        search_google_calendar_events,
        get_google_calendar_events_by_date_range,
        get_google_calendar_events_by_relative_range,
    ]
