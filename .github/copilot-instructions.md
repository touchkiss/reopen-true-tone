# Copilot Instructions for reopen-true-tone

## Project Overview

A macOS daemon that automatically resets the True Tone display setting after wake-from-sleep and screen unlock events. The problem it solves: True Tone appears enabled in System Preferences but the hardware fails to reflect the setting after unlock.

## Architecture

The project consists of three core components:

1. **daemon.py** — Main event listener and True Tone controller
   - Uses PyObjC to monitor macOS NSWorkspace notifications (zero polling, zero CPU overhead)
   - Leverages CoreBrightness private framework's `CBTrueToneClient` class
   - Runs as a background daemon with structured logging
   - On startup, performs immediate True Tone reset; on each unlock/wake event, toggles True Tone off → wait 1.5s → on

2. **install.sh** — Installation automation
   - Validates Python 3 and `pyobjc-framework-Cocoa` availability
   - Verifies CoreBrightness API support via inline Python check
   - Generates plist from template with system-specific paths
   - Loads LaunchAgent for automatic startup and restart-on-crash

3. **com.user.reopen-true-tone.plist** — LaunchAgent template
   - Placeholder substitution for daemon path and log paths
   - Configured with `RunAtLoad=true` and `KeepAlive=true` for auto-restart
   - Sets ProcessType to Background and ThrottleInterval to 10 seconds

## Key Implementation Details

### True Tone Hardware Control
- **Framework**: `/System/Library/PrivateFrameworks/CoreBrightness.framework/CoreBrightness`
- **Class**: `CBTrueToneClient`
- **Key methods**: `supported()`, `available()`, `enabled()`, `setEnabled_(bool)`
- Create new client instance per operation (lightweight, disposable)

### Event Handling
- Listen to two NSWorkspace notifications:
  - `NSWorkspaceDidWakeNotification` — wake from sleep/hibernation
  - `NSWorkspaceScreensDidUnlockNotification` — screen unlock
- NSRunLoop blocks indefinitely, woken periodically to process events
- Event handler calls `toggle_true_tone(delay=1.5)` on notification

### Logging
- Location: `~/Library/Logs/reopen-true-tone/daemon.log`
- Format: `YYYY-MM-DD HH:MM:SS [LEVEL] message`
- Both file and stdout handlers enabled
- UTF-8 encoding

### Paths and Substitutions
- `DAEMON_PATH_PLACEHOLDER` → actual daemon.py path
- `STDOUT_PATH_PLACEHOLDER` → `$LOG_DIR/stdout.log`
- `STDERR_PATH_PLACEHOLDER` → `$LOG_DIR/stderr.log`
- `/usr/bin/python3` → actual `python3` path from `which python3`

## Development & Deployment

### Install
```bash
bash install.sh
```
The script is idempotent; running twice will replace the old LaunchAgent.

### Test Manually
```bash
python3 daemon.py
# Ctrl+C to stop, check logs:
tail -f ~/Library/Logs/reopen-true-tone/daemon.log
```

### Uninstall
```bash
bash uninstall.sh
```
Removes LaunchAgent but preserves logs.

### LaunchAgent Management
```bash
# View status
launchctl list | grep reopen-true-tone

# Stop
launchctl unload ~/Library/LaunchAgents/com.user.reopen-true-tone.plist

# Start
launchctl load -w ~/Library/LaunchAgents/com.user.reopen-true-tone.plist

# Force restart
launchctl kickstart -k "gui/$(id -u)/com.user.reopen-true-tone"
```

## Important Conventions

1. **Error Handling**: Return `None` or `False` on framework unavailability; log the error and continue gracefully
2. **Delays**: Startup toggle uses 2.0s delay; event-triggered toggles use 1.5s (configurable)
3. **Bash Script Style**: Use `set -euo pipefail`; favor helper functions for colored output (info, success, warn, error)
4. **Python**: Support Python 3 (no Python 2); use absolute paths via `os.path.expanduser()`
5. **LaunchAgent Lifecycle**: Always unload old version before loading new one; 10-second throttle prevents rapid restart loops

## System Requirements

- macOS 11+ (BigSur+) with True Tone support
- Python 3 (system default)
- `pyobjc-framework-Cocoa` (auto-installed via install.sh)
