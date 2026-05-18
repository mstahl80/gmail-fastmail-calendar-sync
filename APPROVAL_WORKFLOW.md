# Calendar Prep Approval Workflow

When the calendar prep script runs, it will detect holidays and ask for your approval before posting events.

## How It Works (Monthly)

### 1. Last Day of Month at 6 PM
Launchd automatically triggers the calendar prep script.

### 2. Holiday Detection
The script detects federal holidays in the upcoming month:
```
POTENTIAL HOLIDAYS DETECTED
  2026-11-26: Thanksgiving
  2026-11-27: Day after Thanksgiving
```

### 3. What You'll See

**System notification appears:**
```
Calendar Prep Approval Needed
2 holiday(s) detected. Approve at:
~/.cache/gmail-fastmail-sync/holiday_approval.txt
```

**Log file created at:**
```
~/.cache/gmail-fastmail-sync/holiday_approval.txt
```

**Content of approval file:**
```
PENDING APPROVAL
Generated: 2026-11-30T18:00:00.000000

Holidays detected for next month:
  2026-12-25: Christmas
  2027-01-01: New Year's Day

To approve and skip these holidays:
  echo 'APPROVED' > ~/.cache/gmail-fastmail-sync/holiday_approval.txt
  python3 prep_calendar.py

To skip approval and sync all days:
  rm ~/.cache/gmail-fastmail-sync/holiday_approval.txt
  python3 prep_calendar.py
```

## Your Options

### Option 1: Approve & Skip Holidays ✅ (Recommended)

Skips events on detected holidays:

```bash
echo 'APPROVED' > ~/.cache/gmail-fastmail-sync/holiday_approval.txt
cd /Users/mstahl/Projects/gmail-fastmail-calendar-sync
source venv/bin/activate
python3 prep_calendar.py
```

**Result:**
- Thanksgiving and day after: ❌ No work events
- All other days: ✅ Work events added

### Option 2: Skip Approval & Add All Days

Adds events on all days including holidays:

```bash
rm ~/.cache/gmail-fastmail-sync/holiday_approval.txt
cd /Users/mstahl/Projects/gmail-fastmail-calendar-sync
source venv/bin/activate
python3 prep_calendar.py
```

**Result:**
- All days: ✅ Work events added (including holidays)

### Option 3: Selective Approval

Approve but modify which holidays to skip:

Edit the approval file to specify dates:

```bash
# Edit the file
nano ~/.cache/gmail-fastmail-sync/holiday_approval.txt

# Change the last line to:
# APPROVED: 2026-12-25
# (skip only Christmas, not New Year's Day)

# Then run the script
cd /Users/mstahl/Projects/gmail-fastmail-calendar-sync
source venv/bin/activate
python3 prep_calendar.py
```

## Viewing the Approval Log

Check what was approved and when:

```bash
tail -f ~/.cache/gmail-fastmail-sync/prep_calendar.log
```

Output:
```
2026-11-30 18:00:00 - INFO - Approval needed! Review: ~/.cache/gmail-fastmail-sync/holiday_approval.txt
2026-11-30 18:05:00 - INFO - Holiday approval confirmed, skipping 2 date(s)
2026-11-30 18:05:01 - INFO - Added 21 Somerset Trust events
2026-11-30 18:05:02 - INFO - Added 13 Action Account events
```

## Timeline Example

### November 30, 6:00 PM
- Launchd triggers `prep_calendar.py`
- Script detects holidays in December
- Approval file created at `~/.cache/gmail-fastmail-sync/holiday_approval.txt`
- System notification: "Calendar Prep Approval Needed"
- **Script pauses, waiting for your approval**

### November 30, 6:15 PM (You approve)
```bash
echo 'APPROVED' > ~/.cache/gmail-fastmail-sync/holiday_approval.txt
python3 prep_calendar.py
```
- Script completes
- Events added for December (minus holidays)

## Automatic Approval (Optional)

If you want to automatically approve holidays every month without manual intervention:

Edit the launchd plist to always approve:

```bash
nano ~/Library/LaunchAgents/com.user.calendar-prep.plist
```

Change the ProgramArguments to auto-approve:

```xml
<key>ProgramArguments</key>
<array>
    <string>/bin/sh</string>
    <string>-c</string>
    <string>mkdir -p ~/.cache/gmail-fastmail-sync && echo 'APPROVED' > ~/.cache/gmail-fastmail-sync/holiday_approval.txt && cd /Users/mstahl/Projects/gmail-fastmail-calendar-sync && source venv/bin/activate && python3 prep_calendar.py</string>
</array>
```

Then reload:
```bash
launchctl unload ~/Library/LaunchAgents/com.user.calendar-prep.plist
launchctl load ~/Library/LaunchAgents/com.user.calendar-prep.plist
```

## Checking Approval Status

### See if approval is needed:
```bash
ls ~/.cache/gmail-fastmail-sync/holiday_approval.txt
```

If file exists → approval pending  
If file doesn't exist → already processed or no holidays

### See what holidays were detected:
```bash
cat ~/.cache/gmail-fastmail-sync/holiday_approval.txt
```

### See full prep history:
```bash
cat ~/.cache/gmail-fastmail-sync/prep_calendar.log
```

## Troubleshooting

### Notification didn't appear
- Check if notifications are enabled on macOS
- View the approval file manually: `cat ~/.cache/gmail-fastmail-sync/holiday_approval.txt`
- Check logs: `tail -f ~/.cache/gmail-fastmail-sync/prep_calendar.log`

### Forgot to approve and launchd already ran again next month
- Previous month's events are still there (no deletion)
- Run approval manually for current month
- Check logs to see what was already synced

### Want to re-run approval for a month already prepped
```bash
# Reset the month from "prepped" status
nano ~/.cache/gmail-fastmail-sync/prep_calendar_state.json
# Remove the month from months_prepped list

# Re-run
python3 prep_calendar.py
```

## Default Holidays Detected

The script checks for these federal holidays:

- January 1 — New Year's Day
- January (3rd Monday) — MLK Jr. Birthday
- February (3rd Monday) — Presidents' Day
- May (last Monday) — Memorial Day
- June 19 — Juneteenth
- July 4 — Independence Day
- September (1st Monday) — Labor Day
- October (2nd Monday) — Columbus Day
- November 11 — Veterans Day
- November (4th Thursday) — Thanksgiving
- December 25 — Christmas

**Note:** These are approximate dates. Actual federal holidays may vary by year and location.

## Custom Holidays

To add custom holidays (company closures, etc.), edit `prep_calendar.py`:

Find this section:
```python
FEDERAL_HOLIDAYS = {
    (1, 1): "New Year's Day",
    ...
}
```

Add your custom holidays:
```python
FEDERAL_HOLIDAYS = {
    (1, 1): "New Year's Day",
    ...
    (7, 5): "Floating Independence Day Holiday",  # Your company's extra day off
    (11, 28): "Extra Thanksgiving Day",
}
```

Then restart:
```bash
launchctl unload ~/Library/LaunchAgents/com.user.calendar-prep.plist
launchctl load ~/Library/LaunchAgents/com.user.calendar-prep.plist
```
