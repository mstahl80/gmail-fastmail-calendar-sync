# Calendar Prep Script

Automatically prepares your Fastmail calendar each month with recurring work schedule events.

## Features

- **Automated scheduling**: Runs on the last day of each month at 6:00 PM
- **Work events added**:
  - **Somerset Trust**: Monday-Friday, 8:00 AM - 4:30 PM
    - Location: 131 N Center Avenue, Somerset, PA 15501
  - **Action Account**: Tuesday/Wednesday/Thursday, 4:45 AM - 7:15 AM
    - Location: 214 Woodstown Highway, Hollsopple, PA 15935
    - Through October 31, 2026
- **Holiday detection**: Identifies potential federal holidays and asks for approval before adding events
- **Deduplication**: Tracks which months have been prepped to prevent duplicates

## How It Works

1. **Monthly trigger**: Runs on the 28th-31st of each month at 6:00 PM
2. **Identifies holidays**: Checks for federal holidays in the upcoming month
3. **Asks for approval**: Prompts you to approve holiday skips
4. **Adds events**: Creates all work schedule events (minus approved holidays)
5. **Tracks progress**: Saves state to prevent re-running for the same month

## Running Manually

Test the script anytime:

```bash
cd /Users/mstahl/Projects/gmail-fastmail-calendar-sync
source venv/bin/activate
python3 prep_calendar.py
```

## Enabling Auto-Scheduling

Install the launchd service:

```bash
cp com.user.calendar-prep.plist ~/Library/LaunchAgents/
chmod 644 ~/Library/LaunchAgents/com.user.calendar-prep.plist
launchctl load ~/Library/LaunchAgents/com.user.calendar-prep.plist
```

## Checking Status

```bash
# Check if service is loaded
launchctl list | grep calendar-prep

# View logs
tail -f ~/.cache/gmail-fastmail-sync/prep_calendar.log

# View launchd output
tail -f ~/.cache/gmail-fastmail-sync/prep-output.log
tail -f ~/.cache/gmail-fastmail-sync/prep-error.log
```

## Controlling the Service

```bash
# Disable (stop running)
launchctl unload ~/Library/LaunchAgents/com.user.calendar-prep.plist

# Re-enable (start running)
launchctl load ~/Library/LaunchAgents/com.user.calendar-prep.plist
```

## Holiday Detection

The script identifies these federal holidays:

- New Year's Day (Jan 1)
- MLK Jr. Birthday (Jan, 3rd Monday)
- Presidents' Day (Feb, 3rd Monday)
- Memorial Day (May, last Monday)
- Juneteenth (Jun 19)
- Independence Day (Jul 4)
- Labor Day (Sep, 1st Monday)
- Columbus Day (Oct, 2nd Monday)
- Veterans Day (Nov 11)
- Thanksgiving (Nov, 4th Thursday)
- Christmas (Dec 25)

When the script detects holidays in the upcoming month, it asks:

```
POTENTIAL HOLIDAYS DETECTED
  2026-11-26: Thanksgiving
  ...
========================================
Skip events on these holidays? (y/n, or comma-separated dates to skip):
```

**Response options:**
- `y` or `yes` — Skip all detected holidays
- `n` or `no` — Add events on all days (including holidays)
- `2026-11-26,2026-11-27` — Skip only specific dates

## Work Events Added

### Somerset Trust (M-F)

```
Title:    Work at Somerset Trust - 131 N Center Avenue Somerset PA 15501
Time:     8:00 AM - 4:30 PM
Days:     Monday - Friday
Location: 131 N Center Avenue, Somerset, PA 15501
Duration: Ongoing (every month)
```

### Action Account (TUE/WED/THU)

```
Title:    Work at Action Account - 214 Woodstown Highway, Hollsopple, PA 15935
Time:     4:45 AM - 7:15 AM
Days:     Tuesday, Wednesday, Thursday
Location: 214 Woodstown Highway, Hollsopple, PA 15935
Duration: Through October 31, 2026
```

## Customizing Work Events

To change work events, edit `prep_calendar.py`:

1. Open the script:
   ```bash
   nano /Users/mstahl/Projects/gmail-fastmail-calendar-sync/prep_calendar.py
   ```

2. Find these methods:
   - `create_somerset_trust_events()` — Modify for Somerset Trust
   - `create_action_account_events()` — Modify for Action Account

3. Update:
   - Event title/summary
   - Location
   - Start and end times
   - Days of week (byweekday parameter)
   - End date (for Action Account)

4. Restart the service:
   ```bash
   launchctl unload ~/Library/LaunchAgents/com.user.calendar-prep.plist
   launchctl load ~/Library/LaunchAgents/com.user.calendar-prep.plist
   ```

## Adding More Work Events

To add another recurring work event:

1. Create a new method like:
   ```python
   def create_your_event_name(self, month_start, month_end, skip_dates):
       # Similar to create_somerset_trust_events()
       # Add your event creation logic
   ```

2. Call it from the `run()` method:
   ```python
   your_count = self.create_your_event_name(month_start, month_end, skip_dates)
   ```

3. Update the summary log

## Troubleshooting

### "Calendar already prepped for 2026-05, skipping"

The script detected it already prepared that month. This is normal on repeated runs.

To force re-run:
```bash
# Remove the month from tracking
nano ~/.cache/gmail-fastmail-sync/prep_calendar_state.json
# Remove "2026-05" from the months_prepped list
# Then run: python3 prep_calendar.py
```

### Events not appearing

```bash
# Check logs
tail -f ~/.cache/gmail-fastmail-sync/prep_calendar.log

# Verify Fastmail credentials in config
cat ~/.config/calendar-sync/config.json

# Test manually
python3 prep_calendar.py
```

### Holiday detection not working

Holidays are based on approximate dates. If your holidays don't match, edit:

```python
FEDERAL_HOLIDAYS = {
    (month, day): "Holiday Name",
    ...
}
```

## File Locations

```
Scripts:
  /Users/mstahl/Projects/gmail-fastmail-calendar-sync/prep_calendar.py
  /Users/mstahl/Projects/gmail-fastmail-calendar-sync/com.user.calendar-prep.plist

Logs:
  ~/.cache/gmail-fastmail-sync/prep_calendar.log
  ~/.cache/gmail-fastmail-sync/prep-output.log
  ~/.cache/gmail-fastmail-sync/prep-error.log

State:
  ~/.cache/gmail-fastmail-sync/prep_calendar_state.json
  (Tracks which months have been prepped)

Config:
  ~/.config/calendar-sync/config.json
```

## Integration with Calendar Sync

This script works alongside the main `sync_calendars.py` script:

- **sync_calendars.py**: Syncs Gmail events to Fastmail (every 8 hours)
- **prep_calendar.py**: Adds recurring work events (last day of month at 6 PM)

Both use the same Fastmail calendar, so work events will be synced back to Gmail automatically.

---

**Tip**: Run the prep script manually on the 1st of the month to set up next month's calendar early, then launchd will keep it running automatically.
