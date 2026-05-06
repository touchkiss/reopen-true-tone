## ADDED Requirements

### Requirement: Pre-flight validation confirms readiness before startup operations

The daemon SHALL validate that all dependencies are available and usable before performing any framework operations or entering the event loop.

#### Scenario: Validation checks all required imports
- **WHEN** daemon starts
- **THEN** it SHALL verify objc module can be imported
- **AND** it SHALL verify Cocoa and Foundation modules can be imported
- **AND** it SHALL verify CoreBrightness framework can be loaded
- **AND** it SHALL verify CBTrueToneClient class can be instantiated

#### Scenario: Validation fails with specific error message
- **WHEN** any single dependency cannot be loaded
- **THEN** the validation SHALL fail immediately
- **AND** it SHALL log which specific dependency failed
- **AND** it SHALL include the pip install command or troubleshooting steps
- **AND** it SHALL exit before any True Tone operations

#### Scenario: Hardware support check happens after validation
- **WHEN** all dependencies are validated successfully
- **THEN** daemon SHALL check if current hardware supports True Tone (is_supported() call)
- **AND** if hardware doesn't support True Tone, daemon logs warning but continues
- **AND** the absence of True Tone support is not a fatal error

### Requirement: Validation output aids debugging

The validation phase SHALL provide sufficient logging to help users diagnose issues.

#### Scenario: Success message confirms readiness
- **WHEN** validation completes successfully
- **THEN** daemon SHALL log "All dependencies validated successfully"
- **AND** log Python version and location for reference
- **AND** log "Proceeding with startup True Tone toggle"

#### Scenario: Failure includes environment information
- **WHEN** validation fails due to missing dependency
- **THEN** error log SHALL include Python executable path
- **AND** it SHALL suggest checking sys.path and site-packages
- **AND** it SHALL recommend running install.sh to set up environment correctly
