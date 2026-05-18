# Complete Setup Checklist

Follow this checklist to get your calendar sync running. Estimated time: 15-20 minutes.

## Phase 1: Google Cloud Setup (10 min)

> **See:** `GOOGLE_CLOUD_SETUP.md` for detailed steps

- [ ] Open https://console.cloud.google.com/
- [ ] Sign in with your Google account (the one with Gmail calendar)
- [ ] Create or select a Google Cloud project
- [ ] Enable **Google Calendar API**
- [ ] Configure OAuth consent screen
  - [ ] Set app name: "Gmail Calendar Sync"
  - [ ] Add test user: your email address
  - [ ] Add scope: `calendar.readonly`
- [ ] Create **OAuth 2.0 Client ID** (Desktop application type)
- [ ] Download credentials JSON file
- [ ] Save to: `~/.config/calendar-sync/google_credentials.json`
- [ ] Verify file exists and contains valid JSON:
  ```bash
  cat ~/.config/calendar-sync/google_credentials.json
  ```
- [ ] Secure the file:
  ```bash
  chmod 600 ~/.config/calendar-sync/google_credentials.json
  ```

✅ **Google Cloud setup complete**

---

## Phase 2: Fastmail Setup (5 min)

> **See:** `FASTMAIL_SETUP.md` for detailed steps

- [ ] Sign in to https://www.fastmail.com/
- [ ] Go to Settings → Passwords
- [ ] Generate new **App password**
  - [ ] Type: Select "CalDAV" or "Other (Gmail Calendar Sync)"
- [ ] **Copy the app password immediately** (won't show again)
  - [ ] Save somewhere safe temporarily
- [ ] Note your **Fastmail email address**
  - [ ] (Go to Settings → Account if unsure)
- [ ] Find your **Calendar name**:
  ```bash
  cd /Users/mstahl/Projects/gmail-fastmail-calendar-sync
  python3 -m venv venv
  source venv/bin/activate
  pip install caldav
  
  # Then run:
  python3 << 'EOF'
  import caldav
  
  client = caldav.DAVClient(
      url="https://caldav.fastmail.com/",
      username="your-email@fastmail.com",
      password="your-app-password"
  )
  
  principal = client.principal()
  for cal in principal.calendars():
      print(cal.name)
  EOF
  ```
  - [ ] Note the exact calendar name to use

✅ **Fastmail setup complete**

---

## Phase 3: Create Configuration File (2 min)

> **Path:** `~/.config/calendar-sync/config.json`

- [ ] Create directory:
  ```bash
  mkdir -p ~/.config/calendar-sync
  ```

- [ ] Create config.json with your credentials:
  ```bash
  cat > ~/.config/calendar-sync/config.json << 'EOF'
  {
    "google_credentials_path": "~/.config/calendar-sync/google_credentials.json",
    "fastmail_caldav_url": "https://caldav.fastmail.com/",
    "fastmail_username": "YOUR-FASTMAIL-EMAIL@fastmail.com",
    "fastmail_password": "YOUR-APP-PASSWORD",
    "fastmail_calendar_name": "Calendar",
    "sync_interval_hours": 8,
    "days_back_sync": 30
  }
  EOF
  ```

- [ ] Replace placeholders:
  - [ ] `YOUR-FASTMAIL-EMAIL@fastmail.com` → your actual Fastmail email
  - [ ] `YOUR-APP-PASSWORD` → the app password you generated (remove spaces)
  - [ ] `Calendar` → your actual calendar name if different

- [ ] Verify it looks correct:
  ```bash
  cat ~/.config/calendar-sync/config.json
  ```

- [ ] Secure the file:
  ```bash
  chmod 600 ~/.config/calendar-sync/config.json
  ```

✅ **Configuration file created**

---

## Phase 4: Run Setup Script (3 min)

- [ ] Navigate to project directory:
  ```bash
  cd /Users/mstahl/Projects/gmail-fastmail-calendar-sync
  ```

- [ ] Run setup script:
  ```bash
  ./setup.sh
  ```

  This will:
  - [ ] Create `~/.cache/gmail-fastmail-sync/` directory
  - [ ] Create Python virtual environment
  - [ ] Install dependencies (google-auth, caldav, etc.)
  - [ ] Install launchd configuration
  - [ ] Verify prerequisites are met

- [ ] Fix any errors if setup reports them:
  - [ ] Verify config.json exists
  - [ ] Verify google_credentials.json exists
  - [ ] Check that config.json has correct credentials

✅ **Setup script completed**

---

## Phase 5: Test Manually (3 min - Optional but Recommended)

Before enabling the auto-scheduler, test the sync manually:

```bash
cd /Users/mstahl/Projects/gmail-fastmail-calendar-sync
source venv/bin/activate
python3 sync_calendars.py
```

Expected output:
- [ ] "Successfully authenticated with Google Calendar"
- [ ] "Successfully authenticated with Fastmail"
- [ ] "Fetched X events from Gmail"
- [ ] "Sync complete. Synced X/Y events"

Check logs:
```bash
tail ~/.cache/gmail-fastmail-sync/sync.log
```

✅ **Manual sync test passed**

---

## Phase 6: Enable Auto-Scheduling (1 min)

Once manual test succeeds, enable automatic scheduling:

```bash
launchctl load ~/Library/LaunchAgents/com.user.calendar-sync.plist
```

Verify it's running:
```bash
launchctl list | grep calendar-sync
```

Expected output shows a line with `com.user.calendar-sync`

✅ **Auto-scheduler enabled**

---

## Phase 7: Monitor the Service

Your calendar will now sync every 8 hours automatically.

### Check status anytime:
```bash
# See if service is loaded
launchctl list | grep calendar-sync

# View latest logs
tail -f ~/.cache/gmail-fastmail-sync/sync.log
```

### Expected behavior:
- Syncs every 8 hours (can check logs to confirm)
- New Gmail events appear in Fastmail within 8 hours
- Modified events update in Fastmail
- Existing events aren't duplicated

✅ **Setup complete!**

---

## Troubleshooting

### Service won't start

```bash
# Check detailed error
tail -f ~/.cache/gmail-fastmail-sync/launchd-error.log

# Unload and reload
launchctl unload ~/Library/LaunchAgents/com.user.calendar-sync.plist
launchctl load ~/Library/LaunchAgents/com.user.calendar-sync.plist
```

### No events syncing

```bash
# Test manually
source /Users/mstahl/Projects/gmail-fastmail-calendar-sync/venv/bin/activate
python3 /Users/mstahl/Projects/gmail-fastmail-calendar-sync/sync_calendars.py

# View detailed logs
tail -f ~/.cache/gmail-fastmail-sync/sync.log
```

### Authentication errors

1. Verify google_credentials.json is valid:
   ```bash
   cat ~/.config/calendar-sync/google_credentials.json
   # Should show valid JSON with client_id, client_secret, etc.
   ```

2. Verify config.json credentials:
   ```bash
   cat ~/.config/calendar-sync/config.json
   # Check email and password are correct
   ```

3. Test Fastmail connection:
   ```bash
   source /Users/mstahl/Projects/gmail-fastmail-calendar-sync/venv/bin/activate
   python3 << 'EOF'
   import caldav
   # Test with your credentials from config.json
   client = caldav.DAVClient(
       url="https://caldav.fastmail.com/",
       username="your-email@fastmail.com",
       password="your-app-password"
   )
   principal = client.principal()
   print("✓ Fastmail connection OK")
   EOF
   ```

### Fastmail calendar not found

```bash
# List available calendars
source /Users/mstahl/Projects/gmail-fastmail-calendar-sync/venv/bin/activate
python3 << 'EOF'
import caldav
client = caldav.DAVClient(
    url="https://caldav.fastmail.com/",
    username="your-email@fastmail.com",
    password="your-app-password"
)
principal = client.principal()
for cal in principal.calendars():
    print(f"Calendar: {cal.name}")
EOF

# Update fastmail_calendar_name in config.json to match exactly
```

---

## File Locations Reference

```
Project files:
  /Users/mstahl/Projects/gmail-fastmail-calendar-sync/
  ├── sync_calendars.py
  ├── setup.sh
  ├── requirements.txt
  ├── com.user.calendar-sync.plist
  └── venv/ (created by setup.sh)

Your credentials:
  ~/.config/calendar-sync/
  ├── config.json
  └── google_credentials.json

Logs & state:
  ~/.cache/gmail-fastmail-sync/
  ├── sync.log (main logs)
  ├── sync_state.json (tracks synced events)
  ├── launchd-output.log
  └── launchd-error.log

LaunchAgent:
  ~/Library/LaunchAgents/com.user.calendar-sync.plist
```

---

## Quick Commands

```bash
# Test manually
source /Users/mstahl/Projects/gmail-fastmail-calendar-sync/venv/bin/activate
python3 /Users/mstahl/Projects/gmail-fastmail-calendar-sync/sync_calendars.py

# View logs
tail -f ~/.cache/gmail-fastmail-sync/sync.log

# Check service status
launchctl list | grep calendar-sync

# Start service
launchctl load ~/Library/LaunchAgents/com.user.calendar-sync.plist

# Stop service
launchctl unload ~/Library/LaunchAgents/com.user.calendar-sync.plist

# View launchd errors
tail -f ~/.cache/gmail-fastmail-sync/launchd-error.log

# Restart service
launchctl unload ~/Library/LaunchAgents/com.user.calendar-sync.plist
launchctl load ~/Library/LaunchAgents/com.user.calendar-sync.plist
```

---

## Support

1. Check logs: `tail -f ~/.cache/gmail-fastmail-sync/sync.log`
2. Verify credentials in `~/.config/calendar-sync/config.json`
3. Test manually: `python3 sync_calendars.py`
4. See detailed guides:
   - Google Cloud: `GOOGLE_CLOUD_SETUP.md`
   - Fastmail: `FASTMAIL_SETUP.md`
   - Full docs: `README.md`

---

**You're all set! Your calendar sync is now running automatically every 8 hours.** 🎉
