import os
import pickle
import os
from datetime import datetime, timedelta
from typing import List, Dict, Any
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
            # No valid credentials, continue without Google Calendar tools
            return None

    if creds:
        service = build("calendar", "v3", credentials=creds)
        return service
    else:
        return None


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
        now = datetime.utcnow()
        later = now + timedelta(hours=24)

        # Convert to RFC3339 format for Google Calendar API
        now_str = now.isoformat() + "Z"
        later_str = later.isoformat() + "Z"

        # Call the Calendar API
        events_result = (
            service.events()
            .list(
                calendarId="primary",
                timeMin=now_str,
                timeMax=later_str,
                maxResults=10,
                singleEvents=True,
                orderBy="startTime",
            )
            .execute()
        )

        events = events_result.get("items", [])

        if not events:
            return [{"message": "No upcoming events found in the next 24 hours."}]

        formatted_events = []
        for event in events:
            start = event["start"].get("dateTime", event["start"].get("date"))
            end = event["end"].get("dateTime", event["end"].get("date"))
            formatted_events.append(
                {
                    "summary": event.get("summary", "No title"),
                    "start": start,
                    "end": end,
                    "description": event.get("description", ""),
                    "location": event.get("location", ""),
                    "id": event["id"],
                }
            )

        return formatted_events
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
        now = datetime.utcnow()
        later = now + timedelta(days=7)

        # Convert to RFC3339 format for Google Calendar API
        now_str = now.isoformat() + "Z"
        later_str = later.isoformat() + "Z"

        # Call the Calendar API
        events_result = (
            service.events()
            .list(
                calendarId="primary",
                timeMin=now_str,
                timeMax=later_str,
                maxResults=20,
                singleEvents=True,
                orderBy="startTime",
            )
            .execute()
        )

        events = events_result.get("items", [])

        if not events:
            return [{"message": "No upcoming events found in the next week."}]

        formatted_events = []
        for event in events:
            start = event["start"].get("dateTime", event["start"].get("date"))
            end = event["end"].get("dateTime", event["end"].get("date"))
            formatted_events.append(
                {
                    "summary": event.get("summary", "No title"),
                    "start": start,
                    "end": end,
                    "description": event.get("description", ""),
                    "location": event.get("location", ""),
                    "id": event["id"],
                }
            )

        return formatted_events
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
        now = datetime.utcnow()
        start_of_day = now.replace(hour=0, minute=0, second=0, microsecond=0)
        end_of_day = start_of_day + timedelta(days=1)

        # Convert to RFC3339 format for Google Calendar API
        start_str = start_of_day.isoformat() + "Z"
        end_str = end_of_day.isoformat() + "Z"

        # Call the Calendar API
        events_result = (
            service.events()
            .list(
                calendarId="primary",
                timeMin=start_str,
                timeMax=end_str,
                maxResults=15,
                singleEvents=True,
                orderBy="startTime",
            )
            .execute()
        )

        events = events_result.get("items", [])

        if not events:
            return [{"message": "No events found for today."}]

        formatted_events = []
        for event in events:
            start = event["start"].get("dateTime", event["start"].get("date"))
            end = event["end"].get("dateTime", event["end"].get("date"))
            formatted_events.append(
                {
                    "summary": event.get("summary", "No title"),
                    "start": start,
                    "end": end,
                    "description": event.get("description", ""),
                    "location": event.get("location", ""),
                    "id": event["id"],
                }
            )

        return formatted_events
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
        now = datetime.utcnow()
        later = now + timedelta(days=30)

        # Convert to RFC3339 format for Google Calendar API
        now_str = now.isoformat() + "Z"
        later_str = later.isoformat() + "Z"

        # Call the Calendar API with q parameter for search
        events_result = (
            service.events()
            .list(
                calendarId="primary",
                timeMin=now_str,
                timeMax=later_str,
                q=query,
                maxResults=10,
                singleEvents=True,
                orderBy="startTime",
            )
            .execute()
        )

        events = events_result.get("items", [])

        if not events:
            return [{"message": f"No events found matching '{query}'."}]

        formatted_events = []
        for event in events:
            start = event["start"].get("dateTime", event["start"].get("date"))
            end = event["end"].get("dateTime", event["end"].get("date"))
            formatted_events.append(
                {
                    "summary": event.get("summary", "No title"),
                    "start": start,
                    "end": end,
                    "description": event.get("description", ""),
                    "location": event.get("location", ""),
                    "id": event["id"],
                }
            )

        return formatted_events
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
    ]

