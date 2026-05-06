## 1. Refactor daemon.py for early dependency validation

- [x] 1.1 Create `validate_dependencies()` function that checks objc, Cocoa/Foundation, and CoreBrightness imports
- [x] 1.2 Move PyObjC/CoreBrightness imports to the validation function
- [x] 1.3 Call validate_dependencies() before any framework operations in __main__ section
- [x] 1.4 Exit cleanly with sys.exit(1) if validation fails, without attempting startup toggle
- [x] 1.5 Move Cocoa/Foundation imports into run_event_loop() (already done, but make explicit with try-except at function entry)

## 2. Enhance error messages and diagnostics

- [x] 2.1 Add Python version and executable path to validation failure messages
- [x] 2.2 Include sys.path information in error output when imports fail
- [x] 2.3 Provide specific pip install command in error message for missing pyobjc-framework-Cocoa
- [x] 2.4 Add "All dependencies validated successfully" message on successful validation
- [x] 2.5 Log Python environment details (version, executable) at startup for debugging

## 3. Implement three-phase initialization

- [x] 3.1 Phase 1: Set up logging (happens before any framework imports)
- [x] 3.2 Phase 2: Call validate_dependencies() before startup operations
- [x] 3.3 Phase 3: If validation passes, execute startup True Tone toggle and enter event loop
- [x] 3.4 Ensure no framework operations occur if dependency validation fails

## 4. Testing and validation

- [x] 4.1 Test with dependencies installed - daemon should start and run normally
- [x] 4.2 Test with missing pyobjc - daemon should exit cleanly with helpful error message
- [x] 4.3 Test with missing CoreBrightness (simulate by removing framework) - proper error diagnostics
- [x] 4.4 Verify LaunchAgent does not restart daemon in a loop when dependencies are missing
- [x] 4.5 Verify startup True Tone toggle does not execute if validation fails
- [x] 4.6 Check logs for clear error messages and Python environment details

## 5. Update documentation and scripts

- [x] 5.1 Update README.md to clarify daemon dependency requirements
- [x] 5.2 Add troubleshooting section mentioning "ImportError despite pip install" scenarios
- [x] 5.3 Consider enhancing install.sh to verify pyobjc is importable (not just installed)
- [x] 5.4 Add note in CONTRIBUTING or docs about running daemon.py directly vs via LaunchAgent

## 6. Verify fix addresses the original issue

- [x] 6.1 Reproduce original bug scenario - run install.sh and trigger unlock/wake events
- [x] 6.2 Confirm daemon does not restart in a loop
- [x] 6.3 Confirm error message is clear and provides remediation steps
- [x] 6.4 Verify system logs do not show repeated daemon restarts
