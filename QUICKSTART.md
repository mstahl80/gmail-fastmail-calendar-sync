# Quick Start Guide

Get your calendar sync running in 5 minutes.

## Step 1: Get Google credentials (5 min)

1. Open [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project or use existing
3. Enable **Google Calendar API**
4. Create **OAuth 2.0 credentials** (Desktop app)
5. Download JSON file
6. Save to: `~/.config/calendar-sync/google_credentials.json`

## Step 2: Get Fastmail app password (2 min)

1. Log in to [Fastmail](https://www.fastmail.com/)
2. Settings → Passwords → Generate app password
3. Note your email and the generated password

## Step 3: Create config (1 min)

```bash
mkdir -p ~/.config/calendar-sync
cat > ~/.config/calendar-sync/config.json << 'EOF'
{
  "google_credentials_path": "~/.config/calendar-sync/google_credentials.json",
  "fastmail_caldav_url": "https://caldav.fastmail.com/",
  "fastmail_username": "your-email@fastmail.com",
  "fastmail_password": "your-fastmail-app-password",
  "fastmail_calendar_name": "Calendar",
  "sync_interval_hours": 8,
  "days_back_sync": 30
}
EOF

# Secure the config file
chmod 600 ~/.config/calendar-sync/config.json
```

Replace:
- `your-email@fastmail.com` with your actual Fastmail email
- `your-fastmail-app-password` with the password you just generated

## Step 4: Run setup (2 min)

```bash
cd /Users/mstahl/Projects/gmail-fastmail-calendar-sync
./setup.sh
```

## Step 5: Start the service

```bash
launchctl load ~/Library/LaunchAgents/com.user.calendar-sync.plist
```

## Done! ✅

Your calendar will sync every 8 hours.

### Check it's working

```bash
# See service status
launchctl list | grep calendar-sync

# View recent logs
tail -f ~/.cache/gmail-fastmail-sync/sync.log
```

### Test manually first (optional)

Before loading the service, test it:

```bash
source /Users/mstahl/Projects/gmail-fastmail-calendar-sync/venv/bin/activate
python3 /Users/mstahl/Projects/gmail-fastmail-calendar-sync/sync_calendars.py
```

## Troubleshooting

**Service won't start?**
- Check config file exists: `ls ~/.config/calendar-sync/config.json`
- Check Google credentials: `ls ~/.config/calendar-sync/google_credentials.json`
- View errors: `tail -f ~/.cache/gmail-fastmail-sync/launchd-error.log`

**No events syncing?**
- Make sure events exist in Gmail Calendar
- Check logs: `tail -f ~/.cache/gmail-fastmail-sync/sync.log`
- Test manually as shown above

**Fastmail calendar not found?**
```bash
# Find your calendar name
source /Users/mstahl/Projects/gmail-fastmail-calendar-sync/venv/bin/activate
python3 << 'EOF'
import caldav
client = caldav.DAVClient(url="https://caldav.fastmail.com/", 
                          username="your-email@fastmail.com",
                          password="your-app-password")
principal = client.principal()
for cal in principal.calendars():
    print(f"Calendar: {cal.name}")
EOF
```

Then update `fastmail_calendar_name` in config.json to match.

## More help?

See `README.md` for full documentation.
