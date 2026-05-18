#!/usr/bin/env python3
"""
Gmail to Fastmail Calendar Sync
Syncs events from Gmail Calendar to Fastmail Calendar on an 8-hour rotation.
"""

import json
import os
import sys
import logging
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Optional

import google.auth.transport.requests
import google.oauth2.credentials
from google.auth.exceptions import RefreshError
from googleapiclient.errors import HttpError
from googleapiclient.discovery import build

import caldav
from icalendar import Event as IEvent

# Setup logging
LOG_DIR = Path.home() / ".cache" / "gmail-fastmail-sync"
LOG_DIR.mkdir(parents=True, exist_ok=True)
LOG_FILE = LOG_DIR / "sync.log"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    handlers=[
        logging.FileHandler(LOG_FILE),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)

# State file to track synced events
STATE_FILE = LOG_DIR / "sync_state.json"


class CalendarSyncer:
    def __init__(self, config_path: str):
        """Initialize syncer with configuration."""
        with open(config_path) as f:
            self.config = json.load(f)

        self.gmail_service = None
        self.fastmail_client = None
        self.fastmail_calendar = None
        self.synced_events = self._load_state()

    def _load_state(self) -> Dict:
        """Load previously synced event IDs."""
        if STATE_FILE.exists():
            with open(STATE_FILE) as f:
                return json.load(f)
        return {}

    def _save_state(self):
        """Save synced event IDs to state file."""
        with open(STATE_FILE, 'w') as f:
            json.dump(self.synced_events, f, indent=2)

    def authenticate_gmail(self):
        """Authenticate with Google Calendar API."""
        try:
            from google_auth_oauthlib.flow import InstalledAppFlow

            creds_path = Path(self.config["google_credentials_path"]).expanduser()
            token_path = creds_path.parent / "token.json"

            if not creds_path.exists():
                raise FileNotFoundError(f"Google credentials not found at {creds_path}")

            scopes = ["https://www.googleapis.com/auth/calendar.readonly"]
            creds = None

            if token_path.exists():
                creds = google.oauth2.credentials.Credentials.from_authorized_user_file(
                    str(token_path), scopes=scopes
                )

            if not creds or not creds.valid:
                if creds and creds.expired and creds.refresh_token:
                    creds.refresh(google.auth.transport.requests.Request())
                else:
                    flow = InstalledAppFlow.from_client_secrets_file(
                        str(creds_path), scopes
                    )
                    creds = flow.run_local_server(port=0)

                with open(token_path, 'w') as token_file:
                    token_file.write(creds.to_json())

            self.gmail_service = build("calendar", "v3", credentials=creds)
            logger.info("Successfully authenticated with Google Calendar")

        except RefreshError:
            logger.error("Failed to refresh Google credentials")
            raise
        except Exception as e:
            logger.error(f"Gmail authentication failed: {e}")
            raise

    def authenticate_fastmail(self):
        """Authenticate with Fastmail CalDAV."""
        try:
            fastmail_url = self.config["fastmail_caldav_url"]
            fastmail_user = self.config["fastmail_username"]
            fastmail_pass = self.config["fastmail_password"]

            self.fastmail_client = caldav.DAVClient(
                url=fastmail_url,
                username=fastmail_user,
                password=fastmail_pass
            )

            principal = self.fastmail_client.principal()
            calendars = principal.calendars()

            calendar_name = self.config.get("fastmail_calendar_name", "Calendar")
            self.fastmail_calendar = None

            for cal in calendars:
                if calendar_name in cal.name:
                    self.fastmail_calendar = cal
                    break

            if not self.fastmail_calendar:
                raise ValueError(f"Fastmail calendar '{calendar_name}' not found")

            logger.info("Successfully authenticated with Fastmail")

        except Exception as e:
            logger.error(f"Fastmail authentication failed: {e}")
            raise

    def get_gmail_events(self, days_back: int = 30) -> List[Dict]:
        """Fetch events from Gmail Calendar."""
        try:
            time_min = (datetime.utcnow() - timedelta(days=days_back)).isoformat() + "Z"

            results = self.gmail_service.events().list(
                calendarId="primary",
                timeMin=time_min,
                maxResults=250,
                singleEvents=True,
                orderBy="updated",
                fields="items(id,summary,description,start,end,updated,location,attendees)"
            ).execute()

            events = results.get("items", [])
            logger.info(f"Fetched {len(events)} events from Gmail")
            return events

        except HttpError as e:
            logger.error(f"Failed to fetch Gmail events: {e}")
            raise

    def event_to_ical(self, gmail_event: Dict) -> str:
        """Convert Gmail event to iCalendar format."""
        from datetime import date as date_type

        ical_event = IEvent()
        ical_event.add("uid", gmail_event["id"])
        ical_event.add("summary", gmail_event.get("summary", "Untitled"))
        ical_event.add("description", gmail_event.get("description", ""))

        if gmail_event.get("location"):
            ical_event.add("location", gmail_event["location"])

        start = gmail_event.get("start", {})
        end = gmail_event.get("end", {})

        if "dateTime" in start:
            ical_event.add("dtstart", datetime.fromisoformat(start["dateTime"].replace("Z", "+00:00")))
        elif "date" in start:
            ical_event.add("dtstart", date_type.fromisoformat(start["date"]))

        if "dateTime" in end:
            ical_event.add("dtend", datetime.fromisoformat(end["dateTime"].replace("Z", "+00:00")))
        elif "date" in end:
            ical_event.add("dtend", date_type.fromisoformat(end["date"]))

        ical_event.add("dtstamp", datetime.utcnow())

        return ical_event.to_ical().decode("utf-8")

    def sync_event(self, gmail_event: Dict) -> bool:
        """Sync a single event to Fastmail."""
        try:
            event_id = gmail_event["id"]
            event_summary = gmail_event.get("summary", "Untitled")

            # Skip if we've already synced this event recently
            if event_id in self.synced_events:
                return True

            ical_str = self.event_to_ical(gmail_event)

            # Save event to Fastmail calendar
            self.fastmail_calendar.save_event(ical_str)
            logger.info(f"Synced event: {event_summary}")

            # Track this event
            self.synced_events[event_id] = {
                "summary": event_summary,
                "synced_at": datetime.utcnow().isoformat()
            }
            return True

        except Exception as e:
            logger.error(f"Failed to sync event {gmail_event.get('summary', 'unknown')}: {e}")
            return False

    def run(self):
        """Execute the sync process."""
        try:
            logger.info("Starting calendar sync...")

            self.authenticate_gmail()
            self.authenticate_fastmail()

            gmail_events = self.get_gmail_events(days_back=30)

            synced_count = 0
            for event in gmail_events:
                if self.sync_event(event):
                    synced_count += 1

            self._save_state()
            logger.info(f"Sync complete. Synced {synced_count}/{len(gmail_events)} events")

        except Exception as e:
            logger.error(f"Sync failed: {e}")
            sys.exit(1)


def main():
    """Main entry point."""
    config_path = os.environ.get(
        "CALENDAR_SYNC_CONFIG",
        str(Path.home() / ".config" / "calendar-sync" / "config.json")
    )

    if not Path(config_path).exists():
        logger.error(f"Configuration file not found: {config_path}")
        sys.exit(1)

    syncer = CalendarSyncer(config_path)
    syncer.run()


if __name__ == "__main__":
    main()
