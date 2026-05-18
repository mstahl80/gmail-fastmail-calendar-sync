# Fastmail Setup - Detailed Guide

This guide walks through setting up Fastmail app password for CalDAV calendar access.

## Overview

You need an **app password** (not your main password) to allow the sync script to access your Fastmail calendar via CalDAV. This is a one-time setup and is more secure than using your main password.

## Prerequisites

- Active Fastmail account
- Access to your Fastmail email inbox
- 2-factor authentication (recommended but not required for this step)

## Step 1: Sign in to Fastmail

1. Go to: https://www.fastmail.com/
2. Click **Sign in** (top right)
3. Enter your Fastmail email and password
4. Complete any 2FA prompts if you have them enabled

## Step 2: Access Settings

Once signed in:

1. Click your **profile icon** (top right corner)
   - It shows your initial or a user icon

2. From the dropdown, click **"Settings"**

3. You're now in Fastmail Settings

## Step 3: Navigate to Passwords

In the Settings sidebar (left side):

1. Look for **"Passwords"** section
2. Click **"Passwords"** 
   - Full path: **Settings → Passwords**
   - If you don't see a sidebar, click the **hamburger menu** (≡)

## Step 4: View App Passwords

You should now be on the Passwords page.

Look for the section: **"App passwords"** (usually below your main password)

If you don't see it:
- Scroll down
- Or look under a **"Security"** or **"Advanced"** section

## Step 5: Create New App Password

1. Look for a **"+"** button or **"Add password"** / **"Generate app password"** button

2. Click it

3. A dialog appears asking for the **application type**:
   - In the dropdown, select: **"CalDAV"** or **"Other (specify below)"**
   - If you select "Other", enter: `Gmail Calendar Sync Script`

4. Click **"Generate"** or **"Create"**

5. **IMPORTANT - SAVE THIS NOW**:
   - A password appears (usually a long string like `abcd efgh ijkl`)
   - **Copy it immediately** and save it somewhere safe (notepad, password manager, etc.)
   - **⚠️ This password won't be shown again** if you close the dialog
   - If you miss it, you'll need to delete and create a new one

6. Note what you see:
   - Your **Fastmail email address** (e.g., `you@fastmail.com`)
   - The **app password** (the long string)

## Step 6: Verify Your Fastmail Email

You need your full Fastmail email address for the config. This should be visible:

1. In Settings, click **"Account"** (if in sidebar) or your profile
2. Look for your **primary email address**
   - It should look like: `yourname@fastmail.com` or `yourname@yourdomainname.com`

Copy this email address.

## Step 7: Update Your Configuration

Now you have the information needed for config.json:

```bash
cat > ~/.config/calendar-sync/config.json << 'EOF'
{
  "google_credentials_path": "~/.config/calendar-sync/google_credentials.json",
  "fastmail_caldav_url": "https://caldav.fastmail.com/",
  "fastmail_username": "your-email@fastmail.com",
  "fastmail_password": "the-app-password-you-generated",
  "fastmail_calendar_name": "Calendar",
  "sync_interval_hours": 8,
  "days_back_sync": 30
}
EOF
```

Replace:
- `your-email@fastmail.com` — your actual Fastmail email
- `the-app-password-you-generated` — the password from Step 5 (remove any spaces)

Example (fake credentials):
```json
{
  "google_credentials_path": "~/.config/calendar-sync/google_credentials.json",
  "fastmail_caldav_url": "https://caldav.fastmail.com/",
  "fastmail_username": "john.doe@fastmail.com",
  "fastmail_password": "abcdefghijklmnopqrst",
  "fastmail_calendar_name": "Calendar",
  "sync_interval_hours": 8,
  "days_back_sync": 30
}
EOF
```

## Step 8: Verify Your Calendar Name

By default, Fastmail calendars are named "Calendar", but yours might be different.

To find your exact calendar name:

```bash
# First, install dependencies if you haven't already
cd /Users/mstahl/Projects/gmail-fastmail-calendar-sync
python3 -m venv venv
source venv/bin/activate
pip install caldav

# Then run this Python script
python3 << 'EOF'
import caldav

# Replace with your actual email and app password
email = "your-email@fastmail.com"
password = "your-app-password"

try:
    client = caldav.DAVClient(
        url="https://caldav.fastmail.com/",
        username=email,
        password=password
    )
    
    principal = client.principal()
    calendars = principal.calendars()
    
    print("Available calendars:")
    for cal in calendars:
        print(f"  - {cal.name}")
        
except Exception as e:
    print(f"Error: {e}")
    print("Check your email and password")

EOF
```

The output shows all your calendars. Use the exact name (case-sensitive) in your config.json.

For example, if output shows:
```
Available calendars:
  - Calendar
  - Work Events
  - Personal
```

You might use `"Calendar"` or `"Work Events"` depending on where you want to sync.

## Step 9: Secure Your Config File

Once config.json has both credentials:

```bash
# Restrict permissions (only you can read)
chmod 600 ~/.config/calendar-sync/config.json

# Verify it's secure
ls -la ~/.config/calendar-sync/config.json
# Should show: -rw------- (600 permissions)
```

## Testing Your Credentials

Before running the full setup, test your Fastmail connection:

```bash
cd /Users/mstahl/Projects/gmail-fastmail-calendar-sync
source venv/bin/activate

python3 << 'EOF'
import caldav
import json

# Load your config
with open("~/.config/calendar-sync/config.json".replace("~", os.path.expanduser("~"))) as f:
    config = json.load(f)

try:
    client = caldav.DAVClient(
        url=config["fastmail_caldav_url"],
        username=config["fastmail_username"],
        password=config["fastmail_password"]
    )
    
    principal = client.principal()
    calendars = principal.calendars()
    
    print("✓ Fastmail connection successful!")
    print(f"Found {len(calendars)} calendar(s)")
    
    for cal in calendars:
        print(f"  - {cal.name}")
    
except Exception as e:
    print(f"✗ Connection failed: {e}")

EOF
```

If successful, you'll see your calendars listed.

## Common Issues

### "Authentication failed" or "401 Unauthorized"

**Possible causes:**
1. Wrong email address
2. Wrong app password
3. Copied password with extra spaces
4. App password expired (if old)

**Fix:**
- Go back to Fastmail Settings → Passwords
- Generate a NEW app password (app passwords don't have expiration by default, but sometimes Fastmail revokes them)
- Update config.json with the new password
- Try again

### "Calendar not found"

**Cause**: The calendar name in config doesn't exactly match Fastmail

**Fix:**
- Run the test script above (Step 8)
- Copy the exact calendar name from the output
- Update `fastmail_calendar_name` in config.json to match exactly (case-sensitive)

### "Connection timeout"

**Cause**: Network issue or CalDAV URL is wrong

**Fix:**
- Verify: `fastmail_caldav_url` is exactly: `https://caldav.fastmail.com/`
- Check your internet connection
- Try again

### Password is blank or missing after closing dialog

**Fix:**
- Delete the app password you just created
- Generate a new one
- Copy it immediately before closing the dialog
- To delete: In Passwords section, find the app password you created and click the trash/delete icon

## What You've Done

✅ Created a Fastmail app password  
✅ Located your Fastmail email address  
✅ Found your calendar name  
✅ Updated config.json with credentials  
✅ Verified the connection works  

## Next Steps

1. Verify your Google Cloud setup is complete (see GOOGLE_CLOUD_SETUP.md)
2. Run the main setup script:
   ```bash
   cd /Users/mstahl/Projects/gmail-fastmail-calendar-sync
   ./setup.sh
   ```
3. Start the sync service:
   ```bash
   launchctl load ~/Library/LaunchAgents/com.user.calendar-sync.plist
   ```

## Security Notes

- App passwords are specific to this script—delete if you no longer use it
- App passwords only have CalDAV access (can't access email)
- Never commit config.json to git or share it
- Keep file permissions restrictive: `chmod 600`
- You can delete the app password anytime from Fastmail settings

## Revoking Access

To stop the sync script's access:

1. Go to Fastmail Settings → Passwords
2. Find your calendar sync app password
3. Click the **delete/trash icon** next to it
4. The script won't be able to sync anymore (but can be re-enabled by creating a new password)

---

**All set with Fastmail!** You're ready to run the full setup.
