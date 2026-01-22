import os
import pickle
import os
from datetime import datetime, timedelta, timezone
from typing import List, Dict, Any, Optional
from langchain.tools import tool
from google.auth.transport.requests import Request
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from google.auth.exceptions import RefreshError
from dotenv import load_dotenv

load_dotenv()

# If modifying these scopes, delete the file token.pickle.
SCOPES = ["https://www.googleapis.com/auth/calendar.readonly"]


def authenticate_google_calendar():
    """Authenticate and return the Google Calendar service object."""
    creds = None
    # The file token.pickle stores the user's access and refresh tokens.
    token_file = os.getenv("GOOGLE_CALENDAR_TOKEN_FILE", "token.pickle")

    if os.path.exists(token_file):
        with open(token_file, "rb") as token:
            creds = pickle.load(token)

    # If there are no (valid) credentials available, let the user log in.
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            try:
                creds.refresh(Request())
            except RefreshError:
                # If refresh fails, we need to re-authenticate
                creds = None
        else:
            # No valid credentials, start OAuth flow
            if not os.path.exists("credentials.json"):
                print("Error: credentials.json not found. Please download OAuth credentials from Google Cloud Console.")
                return None
            
            from google_auth_oauthlib.flow import InstalledAppFlow
            
            try:
                flow = InstalledAppFlow.from_client_secrets_file(
                    'credentials.json', SCOPES)
                creds = flow.run_local_server(port=0)
                
                # Save the credentials for the next run
                with open(token_file, 'wb') as token:
                    pickle.dump(creds, token)
                    
                print(f"Authentication successful! Credentials saved to {token_file}")
            except Exception as e:
                print(f"Error during authentication: {str(e)}")
                return None

    if creds:
        service = build("calendar", "v3", credentials=creds)
        return service
    else:
        return None


def _list_all_calendars(service) -> List[Dict[str, Any]]:
    """Return every calendar accessible to the authenticated user."""
    calendars: List[Dict[str, Any]] = []
    page_token: Optional[str] = None

    while True:
        response = (
            service.calendarList()
            .list(pageToken=page_token)
            .execute()
        )
        calendars.extend(response.get("items", []))
        page_token = response.get("nextPageToken")
        if not page_token:
            break

    return calendars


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


def _format_event(event: Dict[str, Any], calendar_name: str) -> Dict[str, Any]:
    """Normalize the event payload shared across tools."""
    start = event["start"].get("dateTime", event["start"].get("date"))
    end = event["end"].get("dateTime", event["end"].get("date"))
    return {
        "summary": event.get("summary", "No title"),
        "start": _to_local_time_str(start),
        "end": _to_local_time_str(end),
        "description": event.get("description", ""),
        "location": event.get("location", ""),
        "id": event["id"],
        "calendar": calendar_name,
    }


def _collect_events_from_all_calendars(
    service,
    *,
    time_min: str,
    time_max: Optional[str],
    max_total: int,
    query: Optional[str] = None,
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
            events.append(_format_event(event, calendar_name))

    events.sort(key=lambda event: event["start"])
    return events[:max_total] if max_total else events


@tool
def get_google_calendar_events_next_24_hours() -> List[Dict[str, Any]]:
    """Get events from Google Calendar in the next 24 hours."""
    try:
        service = authenticate_google_calendar()
        if not service:
            return [
                {
                    "message": "Google Calendar is not authorized. Please set up credentials to access calendar events."
                }
            ]

        # Define the time range (next 24 hours)
        now = datetime.now().astimezone()
        later = now + timedelta(hours=24)

        # Convert to RFC3339 format for Google Calendar API
        now_str = now.isoformat()
        later_str = later.isoformat()

        # Call the Calendar API
        events = _collect_events_from_all_calendars(
            service,
            time_min=now_str,
            time_max=later_str,
            max_total=10,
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
    """Get events from Google Calendar in the next week."""
    try:
        service = authenticate_google_calendar()
        if not service:
            return [
                {
                    "message": "Google Calendar is not authorized. Please set up credentials to access calendar events."
                }
            ]

        # Define the time range (next week)
        now = datetime.now().astimezone()
        later = now + timedelta(days=7)

        # Convert to RFC3339 format for Google Calendar API
        now_str = now.isoformat()
        later_str = later.isoformat()

        # Call the Calendar API
        events = _collect_events_from_all_calendars(
            service,
            time_min=now_str,
            time_max=later_str,
            max_total=20,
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
    """Get events from Google Calendar for today."""
    try:
        service = authenticate_google_calendar()
        if not service:
            return [
                {
                    "message": "Google Calendar is not authorized. Please set up credentials to access calendar events."
                }
            ]

        # Define the time range (today)
        now = datetime.now().astimezone()
        start_of_day = now.replace(hour=0, minute=0, second=0, microsecond=0)
        end_of_day = start_of_day + timedelta(days=1)

        # Convert to RFC3339 format for Google Calendar API
        start_str = start_of_day.isoformat()
        end_str = end_of_day.isoformat()

        # Call the Calendar API
        events = _collect_events_from_all_calendars(
            service,
            time_min=start_str,
            time_max=end_str,
            max_total=15,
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
    """Search for events in Google Calendar by keyword.

    Args:
        query: Keyword to search for in event titles and descriptions
    """
    try:
        service = authenticate_google_calendar()
        if not service:
            return [
                {
                    "message": "Google Calendar is not authorized. Please set up credentials to access calendar events."
                }
            ]

        # Define the time range (next 30 days)
        now = datetime.now().astimezone()
        later = now + timedelta(days=30)

        # Convert to RFC3339 format for Google Calendar API
        now_str = now.isoformat()
        later_str = later.isoformat()

        # Call the Calendar API with q parameter for search
        events = _collect_events_from_all_calendars(
            service,
            time_min=now_str,
            time_max=later_str,
            max_total=10,
            query=query,
        )

        if not events:
            return [{"message": f"No events found matching '{query}'."}]

        return events
    except Exception as e:
        return [
            {"message": f"Google Calendar is not properly configured. Error: {str(e)}"}
        ]


@tool
def get_google_calendar_events_by_date_range(start_date: str, end_date: str) -> List[Dict[str, Any]]:
    """Get events from Google Calendar within a specific date range.

    Args:
        start_date: Start date in YYYY-MM-DD format
        end_date: End date in YYYY-MM-DD format
    """
    try:
        service = authenticate_google_calendar()
        if not service:
            return [
                {
                    "message": "Google Calendar is not authorized. Please set up credentials to access calendar events."
                }
            ]

        # Parse the date strings into datetime objects
        local_tz = datetime.now().astimezone().tzinfo
        start_dt = datetime.strptime(start_date, "%Y-%m-%d").replace(tzinfo=local_tz)
        end_dt = datetime.strptime(end_date, "%Y-%m-%d").replace(tzinfo=local_tz)

        # Convert to RFC3339 format for Google Calendar API
        start_str = start_dt.isoformat()
        end_str = end_dt.isoformat()

        # Call the Calendar API
        events = _collect_events_from_all_calendars(
            service,
            time_min=start_str,
            time_max=end_str,
            max_total=50,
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
    """Get events from Google Calendar within a relative date range.

    Args:
        days_from: Number of days from today to start the range (e.g., 8 for 8 days from now)
        days_to: Number of days from today to end the range (e.g., 12 for 12 days from now)
    """
    try:
        service = authenticate_google_calendar()
        if not service:
            return [
                {
                    "message": "Google Calendar is not authorized. Please set up credentials to access calendar events."
                }
            ]

        # Calculate the date range based on relative days
        now = datetime.now().astimezone()
        start_dt = now + timedelta(days=days_from)
        end_dt = now + timedelta(days=days_to)

        # Convert to RFC3339 format for Google Calendar API
        start_str = start_dt.isoformat()
        end_str = end_dt.isoformat()

        # Call the Calendar API
        events = _collect_events_from_all_calendars(
            service,
            time_min=start_str,
            time_max=end_str,
            max_total=50,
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
    """Return a list of all Google Calendar tools."""
    return [
        get_google_calendar_events_next_24_hours,
        get_google_calendar_events_next_week,
        get_google_calendar_events_today,
        search_google_calendar_events,
        get_google_calendar_events_by_date_range,
        get_google_calendar_events_by_relative_range,
    ]
