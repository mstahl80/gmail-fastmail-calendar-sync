#!/usr/bin/env python3
"""
Fastmail Calendar Prep Script
Adds recurring work events to Fastmail calendar on the last day of each month.
Identifies holidays and asks for approval before posting updates.
"""

import json
import logging
import sys
from datetime import datetime, timedelta, date
from pathlib import Path
from typing import List, Dict, Tuple

import caldav
from icalendar import Event as IEvent
from dateutil import rrule

# Setup logging
LOG_DIR = Path.home() / ".cache" / "gmail-fastmail-sync"
LOG_DIR.mkdir(parents=True, exist_ok=True)
LOG_FILE = LOG_DIR / "prep_calendar.log"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    handlers=[
        logging.FileHandler(LOG_FILE),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)

# State file to track what's been added
STATE_FILE = LOG_DIR / "prep_calendar_state.json"

# Common US Federal Holidays
FEDERAL_HOLIDAYS = {
    (1, 1): "New Year's Day",
    (1, 20): "MLK Jr. Birthday",  # 3rd Monday (approximate)
    (2, 17): "Presidents' Day",   # 3rd Monday (approximate)
    (5, 27): "Memorial Day",      # Last Monday (approximate)
    (6, 19): "Juneteenth",
    (7, 4): "Independence Day",
    (9, 2): "Labor Day",          # 1st Monday (approximate)
    (10, 14): "Columbus Day",     # 2nd Monday (approximate)
    (11, 11): "Veterans Day",
    (11, 28): "Thanksgiving",     # 4th Thursday (approximate)
    (12, 25): "Christmas",
}


class CalendarPrep:
    def __init__(self, config_path: str):
        """Initialize with configuration."""
        with open(config_path) as f:
            self.config = json.load(f)

        self.fastmail_client = None
        self.fastmail_calendar = None
        self.state = self._load_state()

    def _load_state(self) -> Dict:
        """Load state of added events."""
        if STATE_FILE.exists():
            with open(STATE_FILE) as f:
                return json.load(f)
        return {"months_prepped": []}

    def _save_state(self):
        """Save state."""
        with open(STATE_FILE, 'w') as f:
            json.dump(self.state, f, indent=2)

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

    def get_next_month_dates(self) -> Tuple[date, date]:
        """Get the first and last day of next month."""
        today = date.today()
        # First day of next month
        if today.month == 12:
            first_day = date(today.year + 1, 1, 1)
        else:
            first_day = date(today.year, today.month + 1, 1)

        # Last day of next month
        if first_day.month == 12:
            last_day = date(first_day.year + 1, 1, 1) - timedelta(days=1)
        else:
            last_day = date(first_day.year, first_day.month + 1, 1) - timedelta(days=1)

        return first_day, last_day

    def get_potential_holidays(self, start_date: date, end_date: date) -> List[Dict]:
        """Identify potential holidays in the date range."""
        holidays = []

        for month_day, holiday_name in FEDERAL_HOLIDAYS.items():
            holiday_month, holiday_day = month_day
            try:
                holiday_date = date(start_date.year, holiday_month, holiday_day)
                if start_date <= holiday_date <= end_date:
                    holidays.append({
                        "date": holiday_date.isoformat(),
                        "name": holiday_name,
                        "type": "federal"
                    })
            except ValueError:
                # Invalid date (like Feb 30)
                pass

        logger.info(f"Found {len(holidays)} potential holidays in {start_date} to {end_date}")
        return holidays

    def ask_holiday_approval(self, holidays: List[Dict]) -> List[str]:
        """Check for approval file or save holidays for manual approval."""
        if not holidays:
            return []

        approval_file = LOG_DIR / "holiday_approval.txt"

        logger.info("=" * 60)
        logger.info("POTENTIAL HOLIDAYS DETECTED")
        logger.info("=" * 60)

        for holiday in holidays:
            logger.info(f"  {holiday['date']}: {holiday['name']}")

        logger.info("=" * 60)

        # Check if running interactively (has terminal)
        if sys.stdin.isatty():
            # Interactive mode - ask user directly
            response = input(
                "Skip events on these holidays? (y/n, or comma-separated dates to skip): "
            ).strip().lower()

            if response in ['y', 'yes']:
                return [h['date'] for h in holidays]
            elif response in ['n', 'no']:
                return []
            else:
                return response.split(',')
        else:
            # Non-interactive mode (running via launchd)
            # Save holidays for manual approval
            approval_content = "PENDING APPROVAL\n"
            approval_content += f"Generated: {datetime.utcnow().isoformat()}\n\n"
            approval_content += "Holidays detected for next month:\n"
            for holiday in holidays:
                approval_content += f"  {holiday['date']}: {holiday['name']}\n"
            approval_content += "\nTo approve and skip these holidays:\n"
            approval_content += f"  echo 'APPROVED' > {approval_file}\n"
            approval_content += "  python3 prep_calendar.py\n\n"
            approval_content += "To skip approval and sync all days:\n"
            approval_content += f"  rm {approval_file}\n"
            approval_content += "  python3 prep_calendar.py\n"

            with open(approval_file, 'w') as f:
                f.write(approval_content)

            logger.info(f"Approval needed! Review: {approval_file}")
            logger.info("Run 'echo APPROVED > ~/.cache/gmail-fastmail-sync/holiday_approval.txt' to approve")

            # Send system notification
            try:
                import subprocess
                message = f"{len(holidays)} holiday(s) detected. Approve at:\n{approval_file}"
                subprocess.run([
                    'osascript', '-e',
                    f'display notification "{message}" with title "Calendar Prep Approval Needed"'
                ], check=False)
            except:
                pass

            # Exit and wait for user approval
            logger.info("Waiting for approval before syncing...")
            sys.exit(0)

    def create_somerset_trust_events(self, month_start: date, month_end: date, skip_dates: List[str]):
        """Create recurring Somerset Trust work events (M-F, 8:00 AM - 4:30 PM)."""
        logger.info("\nAdding Somerset Trust events (M-F, 8:00 AM - 4:30 PM)...")

        skip_date_set = set(skip_dates)
        count = 0

        # Generate all weekdays in the month
        for current_date in rrule.rrule(
            rrule.DAILY,
            dtstart=month_start,
            until=month_end,
            byweekday=(rrule.MO, rrule.TU, rrule.WE, rrule.TH, rrule.FR)
        ):
            current_date = current_date.date()

            # Skip holidays
            if current_date.isoformat() in skip_date_set:
                logger.info(f"  Skipping {current_date} (holiday)")
                continue

            # Create event
            event = IEvent()
            event.add("uid", f"somerset-{current_date.isoformat()}")
            event.add("summary", "Work at Somerset Trust - 131 N Center Avenue Somerset PA 15501")
            event.add("location", "131 N Center Avenue, Somerset, PA 15501")
            event.add("dtstart", datetime.combine(current_date, datetime.min.time().replace(hour=8, minute=0)))
            event.add("dtend", datetime.combine(current_date, datetime.min.time().replace(hour=16, minute=30)))
            event.add("dtstamp", datetime.utcnow())

            try:
                self.fastmail_calendar.save_event(event.to_ical().decode("utf-8"))
                count += 1
            except Exception as e:
                logger.error(f"Failed to add Somerset Trust event for {current_date}: {e}")

        logger.info(f"Added {count} Somerset Trust events")
        return count

    def create_action_account_events(self, month_start: date, month_end: date, skip_dates: List[str]):
        """Create recurring Action Account events (TUE/WED/THU, 4:45 AM - 7:15 AM)."""
        logger.info("\nAdding Action Account events (TUE/WED/THU, 4:45 AM - 7:15 AM)...")

        # Only through October 31, 2026
        cutoff_date = date(2026, 10, 31)
        if month_start > cutoff_date:
            logger.info("Action Account events end date has passed, skipping")
            return 0

        # Adjust end date if past cutoff
        actual_end = min(month_end, cutoff_date)

        skip_date_set = set(skip_dates)
        count = 0

        # Generate TUE, WED, THU in the month
        for current_date in rrule.rrule(
            rrule.DAILY,
            dtstart=month_start,
            until=actual_end,
            byweekday=(rrule.TU, rrule.WE, rrule.TH)
        ):
            current_date = current_date.date()

            # Skip holidays
            if current_date.isoformat() in skip_date_set:
                logger.info(f"  Skipping {current_date} (holiday)")
                continue

            # Create event
            event = IEvent()
            event.add("uid", f"action-{current_date.isoformat()}")
            event.add("summary", "Work at Action Account - 214 Woodstown Highway, Hollsopple, PA 15935")
            event.add("location", "214 Woodstown Highway, Hollsopple, PA 15935")
            event.add("dtstart", datetime.combine(current_date, datetime.min.time().replace(hour=4, minute=45)))
            event.add("dtend", datetime.combine(current_date, datetime.min.time().replace(hour=7, minute=15)))
            event.add("dtstamp", datetime.utcnow())

            try:
                self.fastmail_calendar.save_event(event.to_ical().decode("utf-8"))
                count += 1
            except Exception as e:
                logger.error(f"Failed to add Action Account event for {current_date}: {e}")

        logger.info(f"Added {count} Action Account events")
        return count

    def run(self):
        """Execute calendar prep for next month."""
        try:
            logger.info("=" * 60)
            logger.info("Starting calendar prep...")
            logger.info("=" * 60)

            self.authenticate_fastmail()

            month_start, month_end = self.get_next_month_dates()
            month_key = month_start.strftime("%Y-%m")

            logger.info(f"Prepping calendar for: {month_start.strftime('%B %Y')}")
            logger.info(f"Date range: {month_start} to {month_end}")

            # Check if already prepped this month
            if month_key in self.state.get("months_prepped", []):
                logger.warning(f"Calendar already prepped for {month_key}, skipping")
                return

            # Get potential holidays
            holidays = self.get_potential_holidays(month_start, month_end)

            # Check for approval if holidays detected
            approval_file = LOG_DIR / "holiday_approval.txt"
            if holidays and not sys.stdin.isatty():
                # Non-interactive: check for approval file
                if not approval_file.exists():
                    self.ask_holiday_approval(holidays)
                    return
                else:
                    # Approval file exists, skip the detected holidays
                    approval_file.unlink()  # Remove approval file after using it
                    skip_dates = [h['date'] for h in holidays]
                    logger.info(f"Holiday approval confirmed, skipping {len(skip_dates)} date(s)")
            else:
                # Interactive mode or no holidays
                skip_dates = self.ask_holiday_approval(holidays)

            # Add events
            somerset_count = self.create_somerset_trust_events(month_start, month_end, skip_dates)
            action_count = self.create_action_account_events(month_start, month_end, skip_dates)

            # Track completion
            if "months_prepped" not in self.state:
                self.state["months_prepped"] = []
            self.state["months_prepped"].append(month_key)
            self._save_state()

            logger.info("=" * 60)
            logger.info(f"✓ Calendar prep complete!")
            logger.info(f"  Somerset Trust events: {somerset_count}")
            logger.info(f"  Action Account events: {action_count}")
            logger.info(f"  Total events added: {somerset_count + action_count}")
            logger.info("=" * 60)

        except Exception as e:
            logger.error(f"Calendar prep failed: {e}")
            sys.exit(1)


def main():
    """Main entry point."""
    config_path = Path.home() / ".config" / "calendar-sync" / "config.json"

    if not config_path.exists():
        logger.error(f"Configuration file not found: {config_path}")
        sys.exit(1)

    prep = CalendarPrep(str(config_path))
    prep.run()


if __name__ == "__main__":
    main()
