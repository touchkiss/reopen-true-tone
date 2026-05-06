## ADDED Requirements

### Requirement: Daemon exits cleanly on dependency failures

The daemon SHALL exit gracefully with appropriate exit codes when critical dependencies are unavailable, preventing LaunchAgent restart loops.

#### Scenario: Graceful exit on import failure
- **WHEN** PyObjC or CoreBrightness dependencies cannot be loaded
- **THEN** daemon SHALL log the error with actionable remediation steps
- **AND** it SHALL call sys.exit(1) cleanly, not crash
- **AND** it SHALL NOT attempt to run the startup True Tone toggle if dependencies are invalid

#### Scenario: LaunchAgent does not restart on clean exit
- **WHEN** daemon exits with code 1 due to missing dependencies
- **THEN** the LaunchAgent SHALL respect the clean exit
- **AND** the system logs SHALL show a single failed startup, not a restart loop
- **AND** users can fix the environment and manually restart

#### Scenario: Successful startup continues normally
- **WHEN** all dependencies are available and the daemon starts successfully
- **THEN** it SHALL perform the startup True Tone toggle
- **AND** it SHALL enter the event loop for continuous operation

### Requirement: No partial operations on broken state

The daemon SHALL not attempt any framework operations if dependencies are unavailable.

#### Scenario: Skip startup toggle on validation failure
- **WHEN** dependency validation fails before the startup phase
- **THEN** daemon SHALL not execute the startup True Tone toggle
- **AND** it SHALL exit immediately after logging the error

#### Scenario: Prevent event loop entry with missing dependencies
- **WHEN** daemon reaches the event loop setup but dependencies are missing
- **THEN** daemon SHALL detect this and exit with error
- **AND** it SHALL never reach the NSRunLoop that would attempt to use unavailable frameworks
