## ADDED Requirements

### Requirement: Framework dependencies are loaded with clear error diagnostics

The daemon SHALL attempt to load required PyObjC and CoreBrightness framework dependencies. If loading fails, it SHALL provide detailed diagnostic information to help users resolve dependency issues.

#### Scenario: Successful framework load
- **WHEN** all PyObjC modules and CoreBrightness framework are available in the Python environment
- **THEN** the daemon SHALL log "CoreBrightness framework loaded successfully" and continue to the event loop

#### Scenario: Missing pyobjc-framework-Cocoa
- **WHEN** the pyobjc-framework-Cocoa package is not installed
- **THEN** the daemon SHALL log specific error message including the exact pip install command needed
- **AND** it SHALL not attempt startup operations

#### Scenario: Framework load failure with diagnostics
- **WHEN** CoreBrightness framework file exists but cannot be loaded (e.g., permission issues)
- **THEN** the daemon SHALL log the underlying error and the Python environment details
- **AND** it SHALL include system path information to aid debugging

### Requirement: Imports are organized by initialization phase

The daemon SHALL separate imports into distinct phases to enable early error detection and clear debugging.

#### Scenario: Phase 1 (logging setup) executes first
- **WHEN** daemon starts
- **THEN** it SHALL set up logging before attempting any framework imports
- **AND** subsequent errors can be properly logged

#### Scenario: Phase 2 (dependency validation) runs before startup operations
- **WHEN** logging is ready
- **THEN** daemon SHALL validate all framework dependencies are importable
- **AND** if validation fails, it SHALL NOT execute the startup True Tone toggle

#### Scenario: Phase 3 (event loop) starts only after validation
- **WHEN** all dependencies are validated successfully
- **THEN** daemon SHALL enter the event loop for system notifications
- **AND** event handlers can safely use framework features
