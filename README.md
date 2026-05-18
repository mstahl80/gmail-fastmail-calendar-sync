# Gmail to Fastmail Calendar Sync

Automatically syncs calendar events from your Gmail Calendar to your Fastmail Calendar on an 8-hour rotation.

## Features

- **One-way sync**: Gmail → Fastmail
- **Smart updates**: Updates existing events if they've been modified
- **Automatic scheduling**: Runs every 8 hours via macOS launchd
- **Logging**: Detailed logs for troubleshooting
- **State tracking**: Remembers synced events to avoid duplicates

## Prerequisites

- Python 3.7+
- macOS (for launchd scheduling)
- Google Calendar API credentials
- Fastmail CalDAV access

## Quick Start

### 1. Clone/Download this repository

```bash
cd /Users/mstahl/Projects/gmail-fastmail-calendar-sync
```

### 2. Set up Google Calendar API credentials

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project (or use existing)
3. Enable the Google Calendar API
4. Create OAuth 2.0 credentials (Desktop application)
5. Download the credentials as JSON
6. Save to `~/.config/calendar-sync/google_credentials.json`

### 3. Set up Fastmail access

1. Log in to [Fastmail](https://www.fastmail.com/)
2. Go to Settings → Passwords
3. Create an app password (needed for CalDAV access)
4. Note your email and app password

### 4. Create configuration file

Copy the example config and customize it:

```bash
cp config.example.json ~/.config/calendar-sync/config.json
# Edit with your credentials:
# nano ~/.config/calendar-sync/config.json
```

Configuration template:
```json
{
  "google_credentials_path": "~/.config/calendar-sync/google_credentials.json",
  "fastmail_caldav_url": "https://caldav.fastmail.com/",
  "fastmail_username": "your-email@fastmail.com",
  "fastmail_password": "your-app-password",
  "fastmail_calendar_name": "Calendar",
  "sync_interval_hours": 8,
  "days_back_sync": 30
}
```

### 5. Run setup script

```bash
chmod +x setup.sh
./setup.sh
```

This will:
- Create necessary directories
- Set up a Python virtual environment
- Install dependencies
- Install the launchd service

### 6. Start the service

```bash
launchctl load ~/Library/LaunchAgents/com.user.calendar-sync.plist
```

## Usage

### Check service status

```bash
launchctl list | grep calendar-sync
```

### View logs

```bash
# Real-time sync log
tail -f ~/.cache/gmail-fastmail-sync/sync.log

# Launchd logs
tail -f ~/.cache/gmail-fastmail-sync/launchd-output.log
tail -f ~/.cache/gmail-fastmail-sync/launchd-error.log
```

### Manual sync test

```bash
source /Users/mstahl/Projects/gmail-fastmail-calendar-sync/venv/bin/activate
python3 /Users/mstahl/Projects/gmail-fastmail-calendar-sync/sync_calendars.py
```

### Stop the service

```bash
launchctl unload ~/Library/LaunchAgents/com.user.calendar-sync.plist
```

### Restart the service

```bash
launchctl unload ~/Library/LaunchAgents/com.user.calendar-sync.plist
launchctl load ~/Library/LaunchAgents/com.user.calendar-sync.plist
```

## Configuration

Edit `~/.config/calendar-sync/config.json` to customize:

- **google_credentials_path**: Path to Google OAuth credentials JSON
- **fastmail_caldav_url**: Usually `https://caldav.fastmail.com/`
- **fastmail_username**: Your Fastmail email address
- **fastmail_password**: App password (not your main password!)
- **fastmail_calendar_name**: Name of calendar to sync to (default: "Calendar")
- **sync_interval_hours**: How often to sync (default: 8 hours)
- **days_back_sync**: How far back to sync events (default: 30 days)

## Troubleshooting

### Service not running

Check if it's loaded:
```bash
launchctl list | grep calendar-sync
```

If missing, load it:
```bash
launchctl load ~/Library/LaunchAgents/com.user.calendar-sync.plist
```

### Authentication errors

Check your credentials:
- Google credentials: Make sure `google_credentials.json` is in the right location
- Fastmail: Verify app password is correct (not your main password)

View logs for details:
```bash
tail -f ~/.cache/gmail-fastmail-sync/sync.log
```

### No events being synced

1. Check that events exist in Gmail Calendar
2. Verify the `days_back_sync` setting (default: 30 days)
3. Ensure Fastmail calendar name matches config
4. Run manual test to see detailed output:
   ```bash
   python3 /Users/mstahl/Projects/gmail-fastmail-calendar-sync/sync_calendars.py
   ```

### Events not updating

The script only updates events if it has previously synced them. Make sure:
- Event was in Gmail when initially synced
- Config `days_back_sync` covers the period

### Fastmail calendar not found

List available calendars:
```python
import caldav
client = caldav.DAVClient(url="https://caldav.fastmail.com/", 
                          username="your-email@fastmail.com",
                          password="app-password")
principal = client.principal()
for cal in principal.calendars():
    print(cal.name)
```

Then update `fastmail_calendar_name` in config.json to match.

## File Structure

```
gmail-fastmail-calendar-sync/
├── sync_calendars.py              # Main sync script
├── config.example.json            # Config template
├── requirements.txt               # Python dependencies
├── setup.sh                       # Setup script
├── com.user.calendar-sync.plist   # launchd configuration
└── README.md                      # This file

~/.config/calendar-sync/
└── config.json                    # Your configuration (create from example)
└── google_credentials.json        # Google OAuth credentials

~/.cache/gmail-fastmail-sync/
├── sync.log                       # Sync logs
├── sync_state.json                # Tracks synced events
├── launchd-output.log             # Launchd stdout
└── launchd-error.log              # Launchd stderr
```

## How it works

1. **Authenticates** with both Google Calendar and Fastmail
2. **Fetches** recent events from Gmail Calendar (default: last 30 days)
3. **Checks** if events already exist in Fastmail
4. **Creates** new events in Fastmail
5. **Updates** existing events if they've been modified
6. **Tracks** synced events to avoid duplicates
7. **Logs** all activity for monitoring

## Security Notes

- Google credentials stored in `~/.config/calendar-sync/`
- Fastmail uses app password (not your main password)
- Config file should have restrictive permissions:
  ```bash
  chmod 600 ~/.config/calendar-sync/config.json
  ```
- Logs don't contain sensitive credentials

## Advanced: Change sync interval

To change from 8 hours to a different interval:

1. Edit `com.user.calendar-sync.plist`
2. Change `<integer>28800</integer>` (StartInterval in seconds)
3. Examples:
   - 3600 = 1 hour
   - 14400 = 4 hours
   - 43200 = 12 hours
4. Restart service:
   ```bash
   launchctl unload ~/Library/LaunchAgents/com.user.calendar-sync.plist
   launchctl load ~/Library/LaunchAgents/com.user.calendar-sync.plist
   ```

## Limitations

- One-way sync only (Gmail → Fastmail)
- Does not delete events from Fastmail if removed from Gmail
- Does not sync event attendees or advanced properties
- Requires manual credential setup

## Support

For issues, check:
1. Logs in `~/.cache/gmail-fastmail-sync/`
2. Verify credentials in `~/.config/calendar-sync/config.json`
3. Test manually: `python3 sync_calendars.py`

## License

MIT
