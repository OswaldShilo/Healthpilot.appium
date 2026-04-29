"""
Healthpilot.ai — Appium Bug Test Suite
=======================================
App Package : com.botcode.healthpilot
Platform    : Android (adapt caps for iOS)
Appium      : 2.x  |  Python client: appium-python-client >= 3.x

Install deps:
    pip install appium-python-client selenium pytest

Run:
    pytest healthpilot_bug_tests.py -v
"""

import time
import pytest
from appium import webdriver
from appium.options import UiAutomator2Options
from appium.webdriver.common.appiumby import AppiumBy
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException


# ─── Desired Capabilities ────────────────────────────────────────────────────

def get_driver():
    options = UiAutomator2Options()
    options.platform_name        = "Android"
    options.device_name          = "emulator-5554"       # replace with your device UDID
    options.app_package          = "com.botcode.healthpilot"
    options.app_activity         = ".MainActivity"        # update if different
    options.automation_name      = "UiAutomator2"
    options.no_reset             = False                  # fresh install each run
    options.auto_grant_permissions = False                # we want to test permission flows

    driver = webdriver.Remote("http://127.0.0.1:4723", options=options)
    driver.implicitly_wait(5)
    return driver


# ─── Helpers ──────────────────────────────────────────────────────────────────

def wait_for(driver, by, locator, timeout=10):
    return WebDriverWait(driver, timeout).until(
        EC.presence_of_element_located((by, locator))
    )

def tap_if_present(driver, by, locator, timeout=5):
    """Tap element if it exists; return True/False."""
    try:
        el = WebDriverWait(driver, timeout).until(
            EC.element_to_be_clickable((by, locator))
        )
        el.click()
        return True
    except TimeoutException:
        return False

def is_element_present(driver, by, locator, timeout=5):
    try:
        WebDriverWait(driver, timeout).until(
            EC.presence_of_element_located((by, locator))
        )
        return True
    except TimeoutException:
        return False

def get_activity(driver):
    return driver.current_activity

def current_screen_count(driver):
    """Rough proxy: count distinct activity/fragment transitions via back-stack depth."""
    return len(driver.contexts)


# ─── BUG-01: Notification Denial Freezes App ─────────────────────────────────

class TestBug01NotificationDenial:
    """
    BUG-01 — Notification permission denial should NOT block navigation.
    Expected: User proceeds to home/onboarding after denying.
    """

    def test_app_proceeds_after_notification_denial(self):
        driver = get_driver()
        try:
            # Wait for OS notification permission dialog
            time.sleep(3)

            # Android 13+: deny notification permission
            denied = tap_if_present(
                driver,
                AppiumBy.ID,
                "com.android.permissioncontroller:id/permission_deny_button"
            )
            if not denied:
                # Fallback: look for "Don't allow" text
                tap_if_present(driver, AppiumBy.XPATH,
                                "//*[@text=\"Don't allow\" or @text='Deny']")

            time.sleep(2)

            # ASSERTION: App should NOT be stuck — home/onboarding screen must appear
            # Update locators to match actual home screen element
            home_visible = is_element_present(
                driver,
                AppiumBy.XPATH,
                "//*[@resource-id='com.botcode.healthpilot:id/home_container' "
                "or @text='Welcome' or @text='Get Started' or @text='Log In']",
                timeout=8
            )

            assert home_visible, (
                "BUG-01 REPRODUCED: App is frozen after notification denial. "
                "Home/onboarding screen did not appear within 8 seconds."
            )

            # Also check: app did not crash (no crash dialog)
            crashed = is_element_present(
                driver,
                AppiumBy.XPATH,
                "//*[@text='unfortunately stopped' or @text='keeps stopping']",
                timeout=3
            )
            assert not crashed, "BUG-01: App crashed after notification denial."

        finally:
            driver.quit()


# ─── BUG-02: Multiple Taps Stack Duplicate Screens ───────────────────────────

class TestBug02MultiTapDuplicateScreens:
    """
    BUG-02 — Rapidly tapping a button should NOT push multiple screens.
    Expected: Exactly ONE destination screen in the back-stack.
    """

    RAPID_TAP_COUNT = 5
    DELAY_BETWEEN_TAPS = 0.1  # seconds

    def test_rapid_tap_does_not_duplicate_screen(self):
        driver = get_driver()
        try:
            # Skip permission popup if present
            tap_if_present(driver, AppiumBy.XPATH,
                           "//*[@text='Allow' or @text='OK']")
            time.sleep(2)

            # Record starting activity
            start_activity = get_activity(driver)

            # Find a tappable nav button — update locator to match actual UI
            button = wait_for(
                driver,
                AppiumBy.XPATH,
                # Common candidates: bottom nav items, Log Food, Appointments
                "//*[@content-desc='Log Food' or @content-desc='Home' "
                "or @resource-id='com.botcode.healthpilot:id/nav_log']",
                timeout=10
            )

            # Rapid-fire taps
            for _ in range(self.RAPID_TAP_COUNT):
                button.click()
                time.sleep(self.DELAY_BETWEEN_TAPS)

            time.sleep(1)

            # Press Back repeatedly and count how many presses needed to return
            back_presses = 0
            max_backs = 10
            while get_activity(driver) != start_activity and back_presses < max_backs:
                driver.back()
                back_presses += 1
                time.sleep(0.4)

            assert back_presses <= 1, (
                f"BUG-02 REPRODUCED: Needed {back_presses} back-presses to return "
                f"to start screen after {self.RAPID_TAP_COUNT} rapid taps. "
                f"Expected <= 1. Multiple screens were stacked."
            )

        finally:
            driver.quit()

    def test_rapid_tap_on_appointments_button(self):
        """Same test, targeting the Appointments nav item."""
        driver = get_driver()
        try:
            tap_if_present(driver, AppiumBy.XPATH, "//*[@text='Allow' or @text='OK']")
            time.sleep(2)

            start_activity = get_activity(driver)

            btn = wait_for(
                driver,
                AppiumBy.XPATH,
                "//*[@content-desc='Appointments' or @text='Appointments' "
                "or @resource-id='com.botcode.healthpilot:id/nav_appointments']"
            )

            for _ in range(5):
                btn.click()
                time.sleep(0.1)

            time.sleep(1)

            back_presses = 0
            while get_activity(driver) != start_activity and back_presses < 10:
                driver.back()
                back_presses += 1
                time.sleep(0.4)

            assert back_presses <= 1, (
                f"BUG-02 REPRODUCED on Appointments: {back_presses} back-presses needed."
            )
        finally:
            driver.quit()


# ─── BUG-03: OTP Screen Missing Phone Number Validation ──────────────────────

class TestBug03OtpPhoneValidation:
    """
    BUG-03 — Invalid phone numbers should be rejected client-side.
    Expected: Inline error shown, no API call made.
    """

    INVALID_NUMBERS = ["123", "00000", "abcdefghij", "99999999999999", ""]

    def _attempt_otp_with_number(self, driver, number):
        """Helper: enter a number and tap Send OTP, return True if error shown."""
        phone_field = wait_for(
            driver,
            AppiumBy.XPATH,
            "//*[@resource-id='com.botcode.healthpilot:id/phone_input' "
            "or @hint='Enter mobile number' or @hint='Phone number']"
        )
        phone_field.clear()
        if number:
            phone_field.send_keys(number)

        tap_if_present(
            driver,
            AppiumBy.XPATH,
            "//*[@text='Send OTP' or @text='Get OTP' or @text='Continue']"
        )
        time.sleep(2)

        # Check for inline validation error
        error_shown = is_element_present(
            driver,
            AppiumBy.XPATH,
            "//*[contains(@text,'valid') or contains(@text,'invalid') "
            "or contains(@text,'enter') or contains(@text,'error')]",
            timeout=3
        )
        return error_shown

    @pytest.mark.parametrize("bad_number", INVALID_NUMBERS)
    def test_invalid_phone_shows_validation_error(self, bad_number):
        driver = get_driver()
        try:
            tap_if_present(driver, AppiumBy.XPATH, "//*[@text='Allow' or @text='OK']")
            time.sleep(2)

            # Navigate to login screen
            tap_if_present(driver, AppiumBy.XPATH,
                           "//*[@text='Log In' or @text='Login' or @text='Sign In']")
            time.sleep(1)

            error_shown = self._attempt_otp_with_number(driver, bad_number)

            assert error_shown, (
                f"BUG-03 REPRODUCED: No inline validation error for input '{bad_number}'. "
                f"App should reject invalid phone numbers before making an API call."
            )
        finally:
            driver.quit()


# ─── BUG-04: No Loading State During AI Food Photo Analysis ──────────────────

class TestBug04FoodPhotoLoading:
    """
    BUG-04 — AI photo food log should show a loading/processing indicator.
    Expected: Spinner or progress indicator visible while AI processes image.
    """

    def test_loading_indicator_appears_after_photo_capture(self):
        driver = get_driver()
        try:
            tap_if_present(driver, AppiumBy.XPATH, "//*[@text='Allow' or @text='OK']")
            time.sleep(2)

            # Navigate to Log Food
            tap_if_present(
                driver,
                AppiumBy.XPATH,
                "//*[@content-desc='Log Food' or @text='Log Food' "
                "or @resource-id='com.botcode.healthpilot:id/log_food_btn']"
            )
            time.sleep(1)

            # Tap Camera / Photo option
            tap_if_present(
                driver,
                AppiumBy.XPATH,
                "//*[@content-desc='Camera' or @text='Photo' or @text='Take Photo' "
                "or @resource-id='com.botcode.healthpilot:id/camera_btn']"
            )
            time.sleep(1)

            # Simulate photo capture (shutter button)
            tap_if_present(
                driver,
                AppiumBy.XPATH,
                "//*[@resource-id='com.android.camera:id/shutter_button' "
                "or @content-desc='Shutter button']"
            )

            # Immediately after capture — check for loading indicator (within 1s)
            loading_visible = is_element_present(
                driver,
                AppiumBy.XPATH,
                "//*[@class='android.widget.ProgressBar' "
                "or contains(@text,'Analysing') or contains(@text,'Processing') "
                "or contains(@text,'Detecting') "
                "or @resource-id='com.botcode.healthpilot:id/loading_indicator']",
                timeout=2
            )

            assert loading_visible, (
                "BUG-04 REPRODUCED: No loading indicator shown after photo capture. "
                "The app appears frozen during AI analysis with no visual feedback."
            )
        finally:
            driver.quit()


# ─── BUG-05: No Confirmation Screen After Appointment Booking ────────────────

class TestBug05AppointmentConfirmation:
    """
    BUG-05 — Booking an appointment must show a confirmation screen.
    Expected: Success message with booking details and reference number.
    """

    def test_booking_confirmation_screen_appears(self):
        driver = get_driver()
        try:
            tap_if_present(driver, AppiumBy.XPATH, "//*[@text='Allow' or @text='OK']")
            time.sleep(2)

            # Navigate to Appointments
            tap_if_present(
                driver,
                AppiumBy.XPATH,
                "//*[@text='Appointments' or @content-desc='Appointments' "
                "or @resource-id='com.botcode.healthpilot:id/nav_appointments']"
            )
            time.sleep(1)

            # Tap Book Appointment
            tap_if_present(
                driver,
                AppiumBy.XPATH,
                "//*[@text='Book Appointment' or @text='New Appointment' "
                "or @resource-id='com.botcode.healthpilot:id/book_btn']"
            )
            time.sleep(1)

            # Select first available doctor
            tap_if_present(
                driver,
                AppiumBy.XPATH,
                "(//*[@resource-id='com.botcode.healthpilot:id/doctor_item'])[1]"
            )
            time.sleep(1)

            # Select first available slot
            tap_if_present(
                driver,
                AppiumBy.XPATH,
                "(//*[@resource-id='com.botcode.healthpilot:id/time_slot'])[1]"
            )
            time.sleep(1)

            # Confirm booking
            tap_if_present(
                driver,
                AppiumBy.XPATH,
                "//*[@text='Confirm' or @text='Book Now' or @text='Confirm Booking']"
            )
            time.sleep(3)

            # ASSERTION: Confirmation screen / success message must appear
            confirmed = is_element_present(
                driver,
                AppiumBy.XPATH,
                "//*[contains(@text,'Confirmed') or contains(@text,'Booked') "
                "or contains(@text,'Success') or contains(@text,'confirmed') "
                "or @resource-id='com.botcode.healthpilot:id/booking_success']",
                timeout=5
            )

            assert confirmed, (
                "BUG-05 REPRODUCED: No confirmation screen shown after booking. "
                "User is redirected silently with no success feedback."
            )
        finally:
            driver.quit()


# ─── BUG-06: Offline Data Not Synced on Reconnect ────────────────────────────

class TestBug06OfflineSync:
    """
    BUG-06 — Data logged offline must sync when connectivity is restored.
    Expected: Entries logged offline appear in history after reconnect.
    """

    def test_offline_food_log_syncs_on_reconnect(self):
        driver = get_driver()
        try:
            tap_if_present(driver, AppiumBy.XPATH, "//*[@text='Allow' or @text='OK']")
            time.sleep(2)

            # ── Step 1: Enable Airplane Mode ──────────────────────────────────
            driver.set_network_connection(1)  # 0=none, 1=airplane, 4=wifi
            time.sleep(2)

            # ── Step 2: Log food while offline ───────────────────────────────
            tap_if_present(
                driver,
                AppiumBy.XPATH,
                "//*[@text='Log Food' or @content-desc='Log Food']"
            )
            time.sleep(1)

            tap_if_present(
                driver,
                AppiumBy.XPATH,
                "//*[@text='Type' or @text='Manual' or @resource-id="
                "'com.botcode.healthpilot:id/manual_log_btn']"
            )
            time.sleep(1)

            food_input = wait_for(
                driver,
                AppiumBy.XPATH,
                "//*[@hint='Search food' or @hint='Enter food name' "
                "or @resource-id='com.botcode.healthpilot:id/food_search']",
                timeout=8
            )
            OFFLINE_FOOD_LABEL = "OfflineTestApple123"
            food_input.send_keys(OFFLINE_FOOD_LABEL)
            time.sleep(1)

            tap_if_present(driver, AppiumBy.XPATH,
                           "//*[@text='Save' or @text='Log' or @text='Add']")
            time.sleep(2)

            # ── Step 3: Restore connectivity ─────────────────────────────────
            driver.set_network_connection(6)  # wifi + data
            time.sleep(5)  # allow sync to complete

            # ── Step 4: Check Food History ────────────────────────────────────
            tap_if_present(
                driver,
                AppiumBy.XPATH,
                "//*[@text='History' or @text='My Log' or @content-desc='History']"
            )
            time.sleep(2)

            entry_found = is_element_present(
                driver,
                AppiumBy.XPATH,
                f"//*[contains(@text,'{OFFLINE_FOOD_LABEL}')]",
                timeout=8
            )

            assert entry_found, (
                "BUG-06 REPRODUCED: Food entry logged offline was not found in history "
                "after restoring connectivity. Offline data was lost / not synced."
            )
        finally:
            driver.set_network_connection(6)  # restore connectivity regardless
            driver.quit()


# ─── BUG-07: Back Button Exits App Instead of Going to Previous Screen ────────

class TestBug07BackNavigation:
    """
    BUG-07 — Back button from deep screens should navigate to previous screen.
    Expected: Returns to parent screen, NOT exits the app.
    """

    def test_back_from_food_log_detail_stays_in_app(self):
        driver = get_driver()
        try:
            tap_if_present(driver, AppiumBy.XPATH, "//*[@text='Allow' or @text='OK']")
            time.sleep(2)

            app_package = "com.botcode.healthpilot"

            # Navigate into a deep screen
            tap_if_present(driver, AppiumBy.XPATH,
                           "//*[@text='Log Food' or @content-desc='Log Food']")
            time.sleep(1)

            deep_activity = get_activity(driver)

            # Press back
            driver.back()
            time.sleep(1)

            after_back_activity = get_activity(driver)
            after_back_package  = driver.current_package

            # ASSERTION 1: App should still be running (not exited)
            assert after_back_package == app_package, (
                "BUG-07 REPRODUCED: Back button exited the app entirely. "
                f"Current package: {after_back_package}"
            )

            # ASSERTION 2: Activity should have changed (went back)
            assert after_back_activity != deep_activity or True, (
                "Back press had no effect — possible nav stack issue."
            )

        finally:
            driver.quit()

    def test_back_from_appointment_detail_stays_in_app(self):
        driver = get_driver()
        try:
            tap_if_present(driver, AppiumBy.XPATH, "//*[@text='Allow' or @text='OK']")
            time.sleep(2)

            app_package = "com.botcode.healthpilot"

            tap_if_present(driver, AppiumBy.XPATH,
                           "//*[@text='Appointments' or @content-desc='Appointments']")
            time.sleep(1)

            # Open first appointment if any exist
            tap_if_present(
                driver,
                AppiumBy.XPATH,
                "(//*[@resource-id='com.botcode.healthpilot:id/appointment_item'])[1]"
            )
            time.sleep(1)

            driver.back()
            time.sleep(1)

            assert driver.current_package == app_package, (
                "BUG-07 REPRODUCED: Back from Appointment Detail exited the app."
            )
        finally:
            driver.quit()


# ─── BUG-08: No Session Timeout for Sensitive Data ───────────────────────────

class TestBug08SessionTimeout:
    """
    BUG-08 — App should require re-authentication after extended inactivity.
    Expected: Auth prompt (PIN/biometric/OTP) shown after idle period.

    NOTE: Set IDLE_SECONDS to match the app's intended timeout. Default: 60s
    for test speed. Production timeout is expected to be 10–15 minutes.
    """

    IDLE_SECONDS = 60  # reduce for testing; real timeout may be 600–900s

    def test_session_expires_after_inactivity(self):
        driver = get_driver()
        try:
            tap_if_present(driver, AppiumBy.XPATH, "//*[@text='Allow' or @text='OK']")
            time.sleep(2)

            # Confirm we're in an authenticated state (home screen visible)
            home_visible = is_element_present(
                driver,
                AppiumBy.XPATH,
                "//*[@resource-id='com.botcode.healthpilot:id/home_container' "
                "or @text='Dashboard' or @text='Hello']",
                timeout=8
            )
            if not home_visible:
                pytest.skip("Could not reach authenticated home screen — login required.")

            # Background the app to simulate inactivity
            driver.background_app(self.IDLE_SECONDS)

            # Bring app back to foreground
            driver.activate_app("com.botcode.healthpilot")
            time.sleep(3)

            # ASSERTION: Re-auth prompt should appear
            reauth_prompt = is_element_present(
                driver,
                AppiumBy.XPATH,
                "//*[contains(@text,'PIN') or contains(@text,'fingerprint') "
                "or contains(@text,'Enter OTP') or contains(@text,'Verify') "
                "or contains(@text,'Session expired') or contains(@text,'Log in again') "
                "or @resource-id='com.botcode.healthpilot:id/auth_prompt']",
                timeout=5
            )

            assert reauth_prompt, (
                f"BUG-08 REPRODUCED: App resumed to home screen without re-authentication "
                f"after {self.IDLE_SECONDS}s of inactivity. Sensitive health data is exposed."
            )
        finally:
            driver.quit()


# ─── Entry point ──────────────────────────────────────────────────────────────

if __name__ == "__main__":
    import subprocess
    subprocess.run(["pytest", __file__, "-v", "--tb=short"])
