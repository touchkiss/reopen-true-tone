## Context

The daemon uses PyObjC to interact with macOS CoreBrightness framework and NSWorkspace notifications. The current implementation:

1. Attempts to import objc and load CoreBrightness at module load time (succeeds)
2. Registers event listeners in `run_event_loop()` which requires importing Cocoa/Foundation (fails with ImportError)
3. On import failure, logs error and calls `sys.exit(1)`, crashing the daemon
4. LaunchAgent restarts the daemon after 10 seconds (throttle interval) due to `KeepAlive=true`
5. Results in infinite restart loop toggling True Tone on/off

Root causes identified from logs:
- Import timing: Framework dependencies are imported late in `run_event_loop()`, after startup operations have already begun
- Error isolation: Early import failures (in initial setup) don't prevent startup toggle, but late failures (in event loop setup) cause crashes
- No retry strategy: Single import failure immediately terminates the process with no recovery attempt

## Goals / Non-Goals

**Goals:**
- Prevent daemon crash loop by detecting framework dependency issues early
- Validate all required dependencies before entering the event loop
- Add error recovery and retry logic for transient import failures
- Improve logging to help diagnose framework initialization issues
- Ensure daemon doesn't repeatedly restart even if dependencies are missing

**Non-Goals:**
- Replace pyobjc with alternative framework libraries
- Add functionality beyond True Tone control
- Modify the True Tone toggle mechanism itself (focus is on daemon stability, not toggle behavior)

## Decisions

### 1. **Early Dependency Validation**
   
   **Decision**: Move all framework imports to a dedicated pre-flight check function that runs before startup operations.
   
   **Rationale**: 
   - Fail fast and gracefully rather than crashing mid-operation
   - Detect import issues before daemon enters unrecoverable state
   - Allows us to skip startup toggle if dependencies aren't available
   
   **Alternatives Considered**:
   - Keep late imports but wrap in try-catch → Still allows daemon to start with broken state
   - Use dynamic imports throughout → Harder to diagnose issues, scattered error handling

### 2. **Structured Import Phases**
   
   **Decision**: Separate imports into two phases:
   - Phase 1 (early): Core logging, paths - required for any diagnostic output
   - Phase 2 (pre-flight): objc, Cocoa/Foundation, CoreBrightness - validate before startup operations
   - Phase 3 (runtime): Framework operations within properly set up context
   
   **Rationale**:
   - Clear sequencing reduces ambiguity about what's available when
   - Enables per-phase error handling strategies
   - Makes future maintenance easier
   
   **Alternatives Considered**:
   - Single validation pass → Harder to understand which imports failed
   - Progressive imports as needed → Can lead to runtime crashes

### 3. **Graceful Degradation Strategy**
   
   **Decision**: If dependencies fail to load:
   - Log detailed diagnostic information
   - Exit cleanly with code 1 (not success, but not a crash)
   - Provide actionable error message to user
   - Do NOT attempt startup toggle if dependencies are unavailable
   
   **Rationale**:
   - Prevents partial operations on broken state
   - Ensures LaunchAgent won't restart on clean exit
   - User can see clear error message without daemon repeatedly restarting
   
   **Alternatives Considered**:
   - Retry loop with exponential backoff → Might delay user feedback, adds complexity
   - Attempt degraded operation → Could leave system in inconsistent state

### 4. **Enhanced Diagnostics**
   
   **Decision**: Add Python path and site-packages inspection to error messages when imports fail.
   
   **Rationale**:
   - User's environment might have installed pyobjc in non-standard location or different Python version
   - Help distinguish between "package not installed" vs "package installed but not importable"
   - Facilitate better bug reports
   
   **Alternatives Considered**:
   - Just log raw ImportError → User doesn't know how to fix "not found" errors
   - Try to fix it automatically → Could break other dependencies

## Risks / Trade-offs

**[Risk]** Daemon exits immediately if dependencies missing, no automatic recovery
→ **Mitigation**: Clear error message tells user exactly what to do. Install script enhanced to verify dependencies before marking installation complete.

**[Risk]** User runs daemon before dependencies are installed (e.g., manual daemon.py run before install.sh completes)
→ **Mitigation**: Error message includes installation command. Documentation clarified to emphasize running through install.sh.

**[Risk]** LaunchAgent continues to restart daemon even on graceful exit
→ **Mitigation**: Review and adjust LaunchAgent ThrottleInterval settings if needed. Consider exit code handling in plist.

**[Trade-off]** More verbose startup logging vs cleaner logs
→ **Decision**: More verbose during dependency check phase, concise during steady-state operation.

## Migration Plan

1. **Update daemon.py**:
   - Extract import logic into `validate_dependencies()` function
   - Call before any startup operations
   - Move event loop imports into `run_event_loop()` (already happens, but make explicit)

2. **Testing**:
   - Test with dependencies installed → Should work normally
   - Test with missing pyobjc → Should show clear error, not restart loop
   - Test with partial imports failing → Should show diagnostic info

3. **Rollback**: 
   - Previous version runs with crash loop on dependency failure
   - New version exits cleanly with informative message
   - No data loss or system state corruption possible

## Open Questions

- Should we add retry logic with delays before giving up? (Current decision: No, fail fast)
- Should install.sh verify pyobjc is importable, or just check if pip package exists? (To be decided in implementation)
- Should we log full Python path and sys.path during diagnostics? (Likely yes, but confirm in implementation)
