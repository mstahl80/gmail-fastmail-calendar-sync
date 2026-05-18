#!/bin/bash
set -e

SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
CONFIG_DIR="$HOME/.config/calendar-sync"
CACHE_DIR="$HOME/.cache/gmail-fastmail-sync"
VENV_DIR="$SCRIPT_DIR/venv"

echo "📅 Gmail-Fastmail Calendar Sync Setup"
echo "======================================"
echo ""

# Create directories
echo "Creating directories..."
mkdir -p "$CONFIG_DIR"
mkdir -p "$CACHE_DIR"

# Create Python virtual environment
echo "Setting up Python virtual environment..."
if [ ! -d "$VENV_DIR" ]; then
    python3 -m venv "$VENV_DIR"
    source "$VENV_DIR/bin/activate"
    pip install --upgrade pip setuptools
    pip install -r "$SCRIPT_DIR/requirements.txt"
    echo "✓ Virtual environment created"
else
    echo "✓ Virtual environment already exists"
fi

# Check if config exists
if [ ! -f "$CONFIG_DIR/config.json" ]; then
    echo ""
    echo "⚠️  Configuration file needed"
    echo "Please create: $CONFIG_DIR/config.json"
    echo ""
    echo "Use this as a template:"
    cat "$SCRIPT_DIR/config.example.json"
    echo ""
    echo "You need:"
    echo "  1. Google OAuth credentials (from Google Cloud Console)"
    echo "  2. Fastmail CalDAV credentials (enable in Fastmail settings)"
    echo ""
    exit 1
else
    echo "✓ Configuration file found"
fi

# Check Google credentials
GOOGLE_CREDS=$(grep -o '"google_credentials_path": "[^"]*"' "$CONFIG_DIR/config.json" | sed 's/"google_credentials_path": "//;s/"$//')
GOOGLE_CREDS="${GOOGLE_CREDS/#\~/$HOME}"

if [ ! -f "$GOOGLE_CREDS" ]; then
    echo ""
    echo "⚠️  Google credentials file not found at: $GOOGLE_CREDS"
    echo "You need to:"
    echo "  1. Go to Google Cloud Console"
    echo "  2. Create OAuth credentials (Desktop app)"
    echo "  3. Download the JSON and save to: $GOOGLE_CREDS"
    exit 1
else
    echo "✓ Google credentials found"
fi

# Make script executable
chmod +x "$SCRIPT_DIR/sync_calendars.py"

# Install launchd service
echo ""
echo "Installing launchd service..."
PLIST_PATH="$HOME/Library/LaunchAgents/com.user.calendar-sync.plist"
cp "$SCRIPT_DIR/com.user.calendar-sync.plist" "$PLIST_PATH"
chmod 644 "$PLIST_PATH"

echo "✓ Launchd plist installed to: $PLIST_PATH"

echo ""
echo "✅ Setup complete!"
echo ""
echo "Next steps:"
echo "  1. Ensure your config.json is properly set up with Fastmail credentials"
echo "  2. Load the launchd service:"
echo "     launchctl load ~/Library/LaunchAgents/com.user.calendar-sync.plist"
echo ""
echo "To check the status:"
echo "     launchctl list | grep calendar-sync"
echo ""
echo "To view logs:"
echo "     tail -f ~/.cache/gmail-fastmail-sync/sync.log"
echo ""
echo "To test the sync manually:"
echo "     source $VENV_DIR/bin/activate"
echo "     python3 $SCRIPT_DIR/sync_calendars.py"
