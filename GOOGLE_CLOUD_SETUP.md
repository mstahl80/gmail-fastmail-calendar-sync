# Google Cloud Setup - Detailed Guide

This guide walks through creating OAuth credentials for Google Calendar API access.

## Overview

You need to create OAuth 2.0 credentials that allow the sync script to read your Gmail Calendar events. This is a one-time setup.

## Step 1: Access Google Cloud Console

1. Go to: https://console.cloud.google.com/
2. Sign in with your Google account (the one with the Gmail calendar you want to sync)
3. You should see the **Google Cloud Console** dashboard

## Step 2: Create a new project

### Option A: If you don't have a project yet

1. At the top of the page, click the **project dropdown** (it shows "Select a Project" or your current project name)
2. Click **"New Project"** button (top right of the dropdown)
3. In the dialog:
   - **Project name**: Enter `Gmail Calendar Sync` (or any name you prefer)
   - **Organization**: Leave as default (or your organization if applicable)
4. Click **"Create"**
5. Wait a few seconds for the project to be created
6. The project will be automatically selected

### Option B: If you already have a project
- Just select it from the project dropdown

## Step 3: Enable the Google Calendar API

1. In the left sidebar, find **"APIs & Services"** → click **"Library"**
   - If you don't see sidebar, click the **hamburger menu** (≡) top-left

2. You're now in the API Library

3. Search for **"Google Calendar API"**:
   - In the search box at the top, type: `Google Calendar API`
   - Press Enter or click search

4. Click on **"Google Calendar API"** from the results

5. Click the blue **"Enable"** button

6. Wait for the page to load (you'll see a message confirming it's enabled)

## Step 4: Create OAuth 2.0 Credentials

1. You should now be on the Google Calendar API page with an "Enable" button that's now grayed out

2. In the left sidebar, click **"Credentials"**

3. You're now in the Credentials section

4. Click the blue **"+ Create Credentials"** button (top of the page)

5. A dropdown appears. Choose: **"OAuth 2.0 Client IDs"**

6. If you see a dialog saying "You need to configure the OAuth consent screen first":
   - Click the blue **"Configure Consent Screen"** button
   - Go to **Step 5** below
   - Then come back to this step

## Step 5: Configure OAuth Consent Screen (if needed)

If you see "Configure the OAuth consent screen first":

1. Choose **User type**: Select **"External"** (unless you're in a Google Workspace)

2. Click **"Create"**

3. Fill in the OAuth consent screen:
   - **App name**: `Gmail Calendar Sync`
   - **User support email**: Your email address (auto-filled)
   - **Developer contact info**: Your email address
   - Click **"Save and Continue"**

4. **Scopes** page:
   - Click **"Add or Remove Scopes"**
   - Search for: `calendar.readonly`
   - Select: **`https://www.googleapis.com/auth/calendar.readonly`**
   - Click **"Update"**
   - Click **"Save and Continue"**

5. **Test users** page:
   - Click **"Add Users"**
   - Add your email address (the Gmail account you'll sync from)
   - Click **"Save and Continue"**

6. **Summary** page:
   - Review and click **"Back to Dashboard"**

Now go back to **Step 4** and continue with creating the credentials.

## Step 6: Create OAuth Client (continued)

Back to creating credentials:

1. Click **"+ Create Credentials"** again

2. Choose **"OAuth 2.0 Client IDs"**

3. Choose **Application type**:
   - Select: **"Desktop application"** (from the dropdown)
   - This is important—the script runs on your desktop/Mac

4. Give it a name (optional):
   - `Gmail Calendar Sync Script` (or anything descriptive)

5. Click **"Create"**

6. A dialog appears with your credentials. **IMPORTANT - DO THIS NOW**:
   - Click **"Download"** button (downloads a JSON file)
   - Save it with a recognizable name: `google_credentials.json`
   - **Keep this file safe—it grants calendar access**

   Alternatively, if you want to copy-paste:
   - Click **"Copy"** and save the JSON somewhere temporarily

7. Click **"OK"** to close the dialog

## Step 7: Save credentials to the right location

The script expects credentials at: `~/.config/calendar-sync/google_credentials.json`

### Using the downloaded file:

```bash
# Create the directory if it doesn't exist
mkdir -p ~/.config/calendar-sync

# Move your downloaded file (adjust filename if different)
mv ~/Downloads/google_credentials.json ~/.config/calendar-sync/

# Verify it's there
ls -la ~/.config/calendar-sync/google_credentials.json

# Secure the file (restrict permissions)
chmod 600 ~/.config/calendar-sync/google_credentials.json
```

### Using copy-paste:

If you copied the JSON instead:

```bash
# Create the directory
mkdir -p ~/.config/calendar-sync

# Create the file with the JSON you copied
cat > ~/.config/calendar-sync/google_credentials.json << 'EOF'
{paste your JSON here}
EOF

# Secure it
chmod 600 ~/.config/calendar-sync/google_credentials.json
```

## Step 8: Verify the credentials file

Check that your credentials file looks correct:

```bash
cat ~/.config/calendar-sync/google_credentials.json
```

You should see something like:
```json
{
  "type": "desktop",
  "client_id": "123456789-abcdef.apps.googleusercontent.com",
  "client_secret": "GOCSP...",
  "redirect_uris": ["http://localhost:..."],
  ...
}
```

If it's empty or shows an error, the file wasn't saved correctly.

## Common Issues

### "OAuth consent screen not configured"

**Fix**: Follow Step 5 above to configure it before creating credentials.

### "You don't have permission"

**Fix**: Make sure you're signed into Google Cloud Console with the same account that has the Gmail calendar.

### Credentials file is blank or missing

**Fix**: 
- Go back to https://console.cloud.google.com/
- Click the project dropdown and select your project
- Go to **APIs & Services** → **Credentials**
- Look for your desktop app credentials
- Click on it and download again

### "Invalid credentials" error when running sync

**Fix**: 
- Verify the file path: `~/.config/calendar-sync/google_credentials.json`
- Verify the file isn't corrupted: `cat ~/.config/calendar-sync/google_credentials.json`
- Make sure the credentials file has the right permissions: `chmod 600 ~/.config/calendar-sync/google_credentials.json`

## What you've done

✅ Created a Google Cloud project  
✅ Enabled Google Calendar API  
✅ Created OAuth 2.0 desktop credentials  
✅ Downloaded and saved credentials securely  

## Next steps

Once you have the credentials file in place:
1. Set up Fastmail credentials (see main README)
2. Create config.json with both sets of credentials
3. Run the setup.sh script
4. Test the sync manually before enabling launchd

## Security Notes

- The `google_credentials.json` file grants access to your calendar
- Never commit it to git or share it
- Keep permissions restrictive: `chmod 600`
- The script only uses `calendar.readonly` scope (read-only access)
- You can revoke access anytime in Google Cloud Console under Credentials

## How the authentication works

When you run the script for the first time with these credentials:

1. The script reads your `google_credentials.json`
2. It authenticates with Google's servers
3. Google verifies the credentials are valid
4. The script gets a token to access your calendar
5. The token is cached locally
6. Subsequent runs use the cached token (faster)

**The script never sees your Gmail password—it only uses these OAuth credentials.**

## Revoking Access

To revoke the script's access to your calendar anytime:

1. Go to https://myaccount.google.com/permissions
2. Find "Gmail Calendar Sync" 
3. Click and select "Remove Access"

Or in Google Cloud Console:
1. Go to https://console.cloud.google.com/
2. Select your project
3. Go to **APIs & Services** → **Credentials**
4. Find your desktop app OAuth client
5. Click the delete (trash) icon

---

**You're all set!** Proceed with the Fastmail setup next.
