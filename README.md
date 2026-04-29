# Healthpilot Appium Testing Suite

## Overview
This test suite uses **Appium**, an open-source test automation framework for mobile apps, to systematically identify and reproduce bugs in the Healthpilot Android application (com.botcode.healthpilot). Appium enables cross-platform automation using industry-standard tools like Selenium and WebDriver protocols.

## What is Appium?
Appium is a server that translates Selenium commands into native Android/iOS actions via UiAutomator2 (Android) or XCUITest (iOS). It inspects app UI hierarchy (accessibility tree), finds elements by ID/XPath/text, and simulates user interactions like taps, text input, navigation, and system events. No app modification needed—it's a black-box testing tool.

## Test Suite Structure
This suite tests **8 critical bugs**:

1. **BUG-01**: Notification denial freezes app
2. **BUG-02**: Rapid taps stack duplicate screens
3. **BUG-03**: Missing phone number validation in OTP flow
4. **BUG-04**: No loading indicator during AI photo analysis
5. **BUG-05**: Missing confirmation screen after appointment booking
6. **BUG-06**: Offline data not synced on reconnect
7. **BUG-07**: Back button exits app instead of navigating
8. **BUG-08**: No session timeout for sensitive health data

## Installation & Setup
```bash
# Install dependencies
pip install appium-python-client selenium pytest

# Start Appium server (separate terminal)
appium

# Run tests
pytest healthpilot_bug_tests.py -v
```

## Key Files
- `healthpilot_bug_tests.py`: Main test suite with all 8 bug test cases
- `healthpilot_bug_hunter.py`: Hardcore automated stress/security testing
- `requirements.txt`: Python dependencies
- `.gitignore`: Excludes venv, logs, and test artifacts

## Helper Functions
- `wait_for()`: Waits for element presence with timeout
- `tap_if_present()`: Attempts click; returns True/False
- `is_element_present()`: Checks if UI element exists
- `get_activity()`: Gets current Android activity name
- `get_driver()`: Initializes Appium WebDriver with capabilities

## Report Generation
Both test suites generate JSON reports (`healthpilot_bug_report.json`) containing bug severity, category, reproduction steps, and expected vs. actual behavior for developer reference.
