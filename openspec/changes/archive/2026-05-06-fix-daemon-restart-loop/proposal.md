## Why

After running `install.sh`, the daemon continuously restarts and toggles True Tone on/off in a loop. The logs show a "missing pyobjc" error even though the package is installed, causing the daemon process to crash and the LaunchAgent to immediately restart it due to `KeepAlive=true`, creating an infinite restart loop that makes the system unusable.

## What Changes

- **Fix pyobjc import/initialization**: Diagnose why the pyobjc framework error occurs despite the package being installed, and implement a robust fix
- **Prevent daemon crash loops**: Add error handling and graceful degradation so framework loading failures don't cause daemon process crashes
- **Improve startup validation**: Enhance pre-flight checks to detect framework issues before entering the event loop
- **Better error recovery**: Add retry logic or alternate initialization paths for framework loading

## Capabilities

### New Capabilities

- `robust-framework-initialization`: Ensure pyobjc and CoreBrightness framework dependencies are properly loaded with fallback strategies
- `daemon-crash-prevention`: Add error handling to prevent daemon crashes from causing LaunchAgent restart loops
- `startup-validation`: Pre-flight checks that verify all dependencies are available before running the main event loop

### Modified Capabilities

<!-- None - this is a bug fix for core daemon functionality -->

## Impact

**Affected Code**:
- `daemon.py` - Main daemon implementation (framework initialization, error handling)
- `install.sh` - Installation script may need to add additional dependency checks

**Dependencies**:
- PyObjC framework (existing)
- CoreBrightness private framework (existing)

**Systems**:
- LaunchAgent auto-restart behavior on crash
- System logs and diagnostic output
