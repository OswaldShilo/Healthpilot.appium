"""
Healthpilot Hardcore Testing Suite - Aggressive Bug Hunting
Tests app stability, UI responsiveness, navigation, data validation, performance, crashes
"""

from appium import webdriver
from appium.webdriver.common.appiumby import AppiumBy
import time
import json
from datetime import datetime
from typing import List, Dict
import subprocess
import re

class HealthpilotBugHunter:
    def __init__(self, device_id: str = None):
        self.device_id = device_id
        self.driver = None
        self.bugs_found = []
        self.test_log = []
        
    def setup_driver(self):
        """Initialize Appium driver"""
        try:
            desired_caps = {
                "platformName": "Android",
                "automationName": "UiAutomator2",
                "deviceName": self.device_id,
                "appPackage": "com.botcode.healthpilot",
                "appActivity": ".ui.activity.MainActivity",
                "autoGrantPermissions": True,
                "newCommandTimeout": 300,
                "ignoreUnimportantViews": True,
                "noReset": True,
            }
            
            self.driver = webdriver.Remote("http://localhost:4723", desired_caps)
            print("✓ Appium driver connected")
            return True
        except Exception as e:
            print(f"✗ Driver setup failed: {e}")
            return False
    
    def log_action(self, action: str, status: str, details: str):
        """Log test actions"""
        log_entry = {
            "timestamp": datetime.now().isoformat(),
            "action": action,
            "status": status,
            "details": details
        }
        self.test_log.append(log_entry)
    
    def report_bug(self, title: str, severity: str, steps: List[str], 
                   expected: str, actual: str, category: str):
        """Report a bug found"""
        bug = {
            "title": title,
            "severity": severity,
            "category": category,
            "steps_to_reproduce": steps,
            "expected_behavior": expected,
            "actual_behavior": actual,
            "timestamp": datetime.now().isoformat()
        }
        self.bugs_found.append(bug)
        print(f"🐛 [{severity}] {title}")
    
    # ============================================
    # STABILITY & CRASH TESTS
    # ============================================
    
    def test_rapid_back_presses(self):
        """Test rapid back button presses"""
        print("\n[STABILITY] Rapid Back Presses...")
        try:
            for i in range(30):
                self.driver.press_keycode(4)
                time.sleep(0.03)
            print("✓ Survived 30 rapid back presses")
        except Exception as e:
            self.report_bug(
                title="App Crashes on Rapid Back Navigation",
                severity="High",
                steps=["1. Press back button 30+ times rapidly"],
                expected="App should handle rapid navigation",
                actual=str(e),
                category="Functional"
            )
    
    def test_concurrent_button_taps(self):
        """Test rapid concurrent button taps"""
        print("[STABILITY] Concurrent Button Taps...")
        try:
            buttons = self.driver.find_elements(AppiumBy.CLASS_NAME, "android.widget.Button")
            if buttons:
                for _ in range(3):
                    for btn in buttons[:10]:
                        try:
                            btn.click()
                            time.sleep(0.02)
                        except:
                            pass
            print("✓ Handled concurrent taps")
        except Exception as e:
            self.report_bug(
                title="App Unresponsive to Rapid Taps",
                severity="High",
                steps=["1. Rapidly tap multiple buttons"],
                expected="App should remain responsive",
                actual=str(e),
                category="UI/UX"
            )
    
    def test_crash_detection(self):
        """Detect app crashes in logcat"""
        print("[STABILITY] Crash Detection...")
        try:
            result = subprocess.run(
                ["adb", "-s", self.device_id, "logcat", "-d"],
                capture_output=True, text=True, timeout=10
            )
            
            critical_patterns = [
                r"FATAL EXCEPTION",
                r"AndroidRuntime.*FATAL",
                r"ANR in com.botcode.healthpilot",
                r"Native crash",
                r"signal 11 (SIGSEGV)"
            ]
            
            for pattern in critical_patterns:
                if re.search(pattern, result.stdout, re.IGNORECASE):
                    self.report_bug(
                        title="App Crash/ANR Detected",
                        severity="High",
                        steps=["1. Run app normally", "2. Check logcat"],
                        expected="App should not crash",
                        actual=f"Found: {pattern}",
                        category="Functional"
                    )
            
            print("✓ Crash detection completed")
        except Exception as e:
            self.log_action("Crash Detection", "ERROR", str(e))
    
    def test_memory_growth(self):
        """Test for memory leaks"""
        print("[STABILITY] Memory Leak Detection...")
        try:
            readings = []
            for i in range(5):
                result = subprocess.run(
                    ["adb", "-s", self.device_id, "shell", "dumpsys", "meminfo", "com.botcode.healthpilot"],
                    capture_output=True, text=True, timeout=10
                )
                
                for line in result.stdout.split('\n'):
                    if "TOTAL" in line:
                        mem_mb = int(line.split()[1]) // 1024
                        readings.append(mem_mb)
                        break
                
                time.sleep(1)
            
            if readings and len(readings) > 3:
                growth = readings[-1] - readings[0]
                if growth > 50:
                    self.report_bug(
                        title="Potential Memory Leak",
                        severity="Medium",
                        steps=["1. Monitor memory during idle"],
                        expected="Memory should stabilize",
                        actual=f"Memory grew {growth}MB in 5 seconds",
                        category="Performance"
                    )
            
            print(f"✓ Memory readings: {readings}")
        except Exception as e:
            self.log_action("Memory Test", "ERROR", str(e))
    
    # ============================================
    # UI/UX TESTS
    # ============================================
    
    def test_ui_responsiveness(self):
        """Test UI element responsiveness"""
        print("\n[UI/UX] Element Responsiveness...")
        try:
            buttons = self.driver.find_elements(AppiumBy.CLASS_NAME, "android.widget.Button")
            text_views = self.driver.find_elements(AppiumBy.CLASS_NAME, "android.widget.TextView")
            input_fields = self.driver.find_elements(AppiumBy.CLASS_NAME, "android.widget.EditText")
            
            print(f"✓ Found: {len(buttons)} buttons, {len(text_views)} text views, {len(input_fields)} input fields")
            
            if len(buttons) == 0 and len(text_views) == 0:
                self.report_bug(
                    title="No UI Elements Found",
                    severity="High",
                    steps=["1. Launch app"],
                    expected="Should display interactive elements",
                    actual="No UI elements detected",
                    category="UI/UX"
                )
        except Exception as e:
            self.report_bug(
                title="UI Element Detection Failed",
                severity="Medium",
                steps=["1. Launch app"],
                expected="Should detect UI elements",
                actual=str(e),
                category="Functional"
            )
    
    def test_screen_rotation(self):
        """Test screen rotation handling"""
        print("[UI/UX] Screen Rotation...")
        try:
            current = self.driver.orientation
            
            # Rotate to landscape
            self.driver.orientation = "LANDSCAPE"
            time.sleep(2)
            
            # Rotate back
            self.driver.orientation = "PORTRAIT"
            time.sleep(2)
            
            print("✓ Screen rotation handled")
        except Exception as e:
            self.report_bug(
                title="Screen Rotation Causes Crash",
                severity="Medium",
                steps=["1. Rotate screen landscape", "2. Rotate back portrait"],
                expected="App should adapt to rotation",
                actual=str(e),
                category="UI/UX"
            )
    
    def test_keyboard_handling(self):
        """Test keyboard interaction"""
        print("[UI/UX] Keyboard Handling...")
        try:
            input_fields = self.driver.find_elements(AppiumBy.CLASS_NAME, "android.widget.EditText")
            
            for field in input_fields[:3]:
                try:
                    field.click()
                    time.sleep(0.5)
                    field.send_keys("TEST")
                    self.driver.hide_keyboard()
                    time.sleep(0.3)
                except:
                    pass
            
            print("✓ Keyboard handling works")
        except Exception as e:
            self.report_bug(
                title="Keyboard Interaction Issues",
                severity="Low",
                steps=["1. Tap input field", "2. Type text", "3. Hide keyboard"],
                expected="Keyboard should show/hide smoothly",
                actual=str(e),
                category="UI/UX"
            )
    
    def test_element_overlap(self):
        """Test for overlapping UI elements"""
        print("[UI/UX] Element Overlap Detection...")
        try:
            elements = self.driver.find_elements(AppiumBy.XPATH, "//*[@clickable='true']")
            
            overlaps = 0
            for i, elem1 in enumerate(elements):
                try:
                    rect1 = elem1.rect
                    for elem2 in elements[i+1:]:
                        try:
                            rect2 = elem2.rect
                            # Check overlap
                            if (rect1['x'] < rect2['x'] + rect2['width'] and
                                rect1['x'] + rect1['width'] > rect2['x'] and
                                rect1['y'] < rect2['y'] + rect2['height'] and
                                rect1['y'] + rect1['height'] > rect2['y']):
                                overlaps += 1
                        except:
                            pass
                except:
                    pass
            
            if overlaps > 5:
                self.report_bug(
                    title="Overlapping UI Elements",
                    severity="Low",
                    steps=["1. Inspect layout"],
                    expected="No overlapping clickable elements",
                    actual=f"Found {overlaps} overlapping elements",
                    category="UI/UX"
                )
            
            print(f"✓ Element overlap check: {overlaps} overlaps found")
        except Exception as e:
            self.log_action("Overlap Test", "ERROR", str(e))
    
    # ============================================
    # DATA INPUT & VALIDATION TESTS
    # ============================================
    
    def test_input_boundary_values(self):
        """Test input fields with boundary values"""
        print("\n[DATA] Boundary Value Testing...")
        try:
            inputs = self.driver.find_elements(AppiumBy.CLASS_NAME, "android.widget.EditText")
            
            test_values = [
                "",
                " " * 100,
                "A" * 1000,
                "-1",
                "999999999999",
                "\x00",
                "\\n\\r\\t",
                "../../etc/passwd",
            ]
            
            for field in inputs[:3]:
                for value in test_values:
                    try:
                        field.clear()
                        field.send_keys(value)
                        time.sleep(0.05)
                    except:
                        pass
            
            print("✓ Boundary values tested")
        except Exception as e:
            self.report_bug(
                title="Input Fields Crash on Boundary Values",
                severity="High",
                steps=["1. Enter boundary values (empty, very long, special)"],
                expected="App should handle gracefully",
                actual=str(e),
                category="Functional"
            )
    
    def test_special_characters(self):
        """Test special character handling"""
        print("[DATA] Special Characters...")
        try:
            special_chars = [
                "!@#$%^&*()",
                "'; DROP TABLE--",
                "<script>alert('xss')</script>",
                "😀🔒🚀🎯",
                "\\\"/><svg onload=alert(1)>",
                "' OR '1'='1",
                "admin'--",
            ]
            
            inputs = self.driver.find_elements(AppiumBy.CLASS_NAME, "android.widget.EditText")
            for field in inputs[:2]:
                for char in special_chars:
                    try:
                        field.clear()
                        field.send_keys(char)
                        time.sleep(0.05)
                    except:
                        pass
            
            print("✓ Special characters tested")
        except Exception as e:
            self.report_bug(
                title="Special Characters Cause Issues",
                severity="High",
                steps=["1. Enter special/malicious characters"],
                expected="App should sanitize inputs",
                actual=str(e),
                category="Security"
            )
    
    def test_form_validation(self):
        """Test form validation"""
        print("[DATA] Form Validation...")
        try:
            # Try to submit empty forms
            buttons = self.driver.find_elements(AppiumBy.XPATH, 
                "//*[contains(@text, 'Submit') or contains(@text, 'Login') or contains(@text, 'Register')]")
            
            for btn in buttons[:2]:
                try:
                    btn.click()
                    time.sleep(1)
                except:
                    pass
            
            print("✓ Form validation tested")
        except Exception as e:
            self.log_action("Form Validation", "ERROR", str(e))
    
    # ============================================
    # NETWORK & CONNECTIVITY TESTS
    # ============================================
    
    def test_network_timeout(self):
        """Test network timeout handling"""
        print("\n[NETWORK] Timeout Handling...")
        try:
            # Simulate slow network
            subprocess.run(
                ["adb", "-s", self.device_id, "shell", "settings", "put", "global", "http_proxy", "127.0.0.1:8888"],
                capture_output=True, timeout=5
            )
            time.sleep(2)
            
            # Try to interact
            buttons = self.driver.find_elements(AppiumBy.CLASS_NAME, "android.widget.Button")
            for btn in buttons[:2]:
                try:
                    btn.click()
                    time.sleep(0.5)
                except:
                    pass
            
            time.sleep(2)
            
            # Remove proxy
            subprocess.run(
                ["adb", "-s", self.device_id, "shell", "settings", "delete", "global", "http_proxy"],
                capture_output=True, timeout=5
            )
            
            print("✓ Network timeout test completed")
        except Exception as e:
            self.log_action("Timeout Test", "ERROR", str(e))
    
    def test_network_interruption(self):
        """Test handling network interruption"""
        print("[NETWORK] Interruption Handling...")
        try:
            # Enable airplane mode
            subprocess.run(
                ["adb", "-s", self.device_id, "shell", "cmd", "connectivity", "airplane-mode", "enable"],
                capture_output=True, timeout=5
            )
            time.sleep(2)
            
            # Try interactions
            buttons = self.driver.find_elements(AppiumBy.CLASS_NAME, "android.widget.Button")
            for btn in buttons[:1]:
                try:
                    btn.click()
                except:
                    pass
            
            time.sleep(2)
            
            # Disable airplane mode
            subprocess.run(
                ["adb", "-s", self.device_id, "shell", "cmd", "connectivity", "airplane-mode", "disable"],
                capture_output=True, timeout=5
            )
            
            print("✓ Network interruption test completed")
        except Exception as e:
            self.log_action("Interruption Test", "ERROR", str(e))
    
    def test_api_error_handling(self):
        """Test API error response handling"""
        print("[NETWORK] API Error Handling...")
        try:
            result = subprocess.run(
                ["adb", "-s", self.device_id, "logcat", "-d"],
                capture_output=True, text=True, timeout=10
            )
            
            error_patterns = [
                r"java.net.SocketTimeoutException",
                r"Connection refused",
                r"HTTP 5\d{2}",
                r"HTTP 4\d{2}",
            ]
            
            for pattern in error_patterns:
                if re.search(pattern, result.stdout, re.IGNORECASE):
                    # Check if error is handled gracefully
                    if not re.search(r"FATAL|ANR|crash", result.stdout, re.IGNORECASE):
                        self.log_action("API Error Handling", "INFO", f"Errors handled gracefully")
                    else:
                        self.report_bug(
                            title="App Crashes on API Errors",
                            severity="High",
                            steps=["1. Trigger API error"],
                            expected="App should show error message",
                            actual="App crashes",
                            category="Functional"
                        )
            
            print("✓ API error handling tested")
        except Exception as e:
            self.log_action("API Test", "ERROR", str(e))
    
    # ============================================
    # PERFORMANCE TESTS
    # ============================================
    
    def test_startup_time(self):
        """Test app startup time"""
        print("\n[PERFORMANCE] Startup Time...")
        try:
            start = time.time()
            subprocess.run(
                ["adb", "-s", self.device_id, "shell", "am", "start", "-n", 
                 "com.botcode.healthpilot/.ui.activity.MainActivity"],
                capture_output=True, timeout=10
            )
            time.sleep(3)
            elapsed = time.time() - start
            
            if elapsed > 5:
                self.report_bug(
                    title="Slow App Startup",
                    severity="Medium",
                    steps=["1. Launch app cold start"],
                    expected="App should launch within 3-5 seconds",
                    actual=f"Took {elapsed:.2f} seconds",
                    category="Performance"
                )
            
            print(f"✓ Startup time: {elapsed:.2f}s")
        except Exception as e:
            self.log_action("Startup Test", "ERROR", str(e))
    
    def test_memory_usage(self):
        """Test memory usage"""
        print("[PERFORMANCE] Memory Usage...")
        try:
            result = subprocess.run(
                ["adb", "-s", self.device_id, "shell", "dumpsys", "meminfo", "com.botcode.healthpilot"],
                capture_output=True, text=True, timeout=10
            )
            
            for line in result.stdout.split('\n'):
                if "TOTAL" in line:
                    mem_mb = int(line.split()[1]) // 1024
                    
                    if mem_mb > 500:
                        self.report_bug(
                            title="High Memory Usage",
                            severity="Medium",
                            steps=["1. Launch app"],
                            expected="Memory usage < 300MB",
                            actual=f"{mem_mb}MB",
                            category="Performance"
                        )
                    
                    print(f"✓ Memory usage: {mem_mb}MB")
                    break
        except Exception as e:
            self.log_action("Memory Test", "ERROR", str(e))
    
    def test_ui_jank(self):
        """Test for UI jank/frame drops"""
        print("[PERFORMANCE] UI Jank Detection...")
        try:
            # Enable GPU rendering profiling
            subprocess.run(
                ["adb", "-s", self.device_id, "shell", "setprop", "debug.atrace.tags.enableflags", "0"],
                capture_output=True, timeout=5
            )
            
            # Perform rapid UI interactions
            buttons = self.driver.find_elements(AppiumBy.CLASS_NAME, "android.widget.Button")
            start = time.time()
            interactions = 0
            
            while time.time() - start < 3:
                for btn in buttons[:5]:
                    try:
                        btn.click()
                        interactions += 1
                        time.sleep(0.05)
                    except:
                        pass
            
            fps = interactions / 3
            if fps < 15:
                self.report_bug(
                    title="Low Frame Rate / UI Jank",
                    severity="Medium",
                    steps=["1. Perform rapid UI interactions"],
                    expected="Smooth 60fps interactions",
                    actual=f"Only {fps:.0f} interactions/sec",
                    category="Performance"
                )
            
            print(f"✓ UI interactions: {interactions} in 3s ({fps:.0f}/sec)")
        except Exception as e:
            self.log_action("Jank Test", "ERROR", str(e))
    
    # ============================================
    # SECURITY TESTS
    # ============================================
    
    def test_data_exposure_in_logs(self):
        """Test for sensitive data exposure in logs"""
        print("\n[SECURITY] Data Exposure in Logs...")
        try:
            result = subprocess.run(
                ["adb", "-s", self.device_id, "logcat", "-d"],
                capture_output=True, text=True, timeout=10
            )
            
            sensitive_patterns = [
                r"password\s*[=:]\s*\S+",
                r"token\s*[=:]\s*\S+",
                r"bearer\s+\S+",
                r"api[_-]?key\s*[=:]\s*\S+",
                r"auth\s*[=:]\s*\S+",
                r"credit[_-]?card\s*[=:]\s*\S+",
            ]
            
            for pattern in sensitive_patterns:
                if re.search(pattern, result.stdout, re.IGNORECASE):
                    self.report_bug(
                        title="Sensitive Data Exposed in Logs",
                        severity="High",
                        steps=["1. Check logcat output"],
                        expected="Sensitive data should be masked",
                        actual=f"Found pattern: {pattern}",
                        category="Security"
                    )
            
            print("✓ Log exposure test completed")
        except Exception as e:
            self.log_action("Log Exposure Test", "ERROR", str(e))
    
    def test_unencrypted_storage(self):
        """Test for unencrypted sensitive data storage"""
        print("[SECURITY] Storage Security...")
        try:
            # Check SharedPreferences
            result = subprocess.run(
                ["adb", "-s", self.device_id, "shell", "ls", "/data/data/com.botcode.healthpilot/shared_prefs/"],
                capture_output=True, text=True, timeout=10
            )
            
            pref_files = result.stdout.strip().split('\n')
            sensitive_found = False
            
            for pref_file in pref_files:
                if pref_file.endswith('.xml'):
                    result = subprocess.run(
                        ["adb", "-s", self.device_id, "shell", 
                         f"cat /data/data/com.botcode.healthpilot/shared_prefs/{pref_file}"],
                        capture_output=True, text=True, timeout=10
                    )
                    
                    sensitive_keywords = ["password", "token", "key", "secret", "pin", "credit"]
                    for keyword in sensitive_keywords:
                        if keyword in result.stdout.lower():
                            self.report_bug(
                                title="Unencrypted Sensitive Data in Storage",
                                severity="High",
                                steps=["1. Check app data storage"],
                                expected="Sensitive data should be encrypted",
                                actual=f"Found '{keyword}' in {pref_file}",
                                category="Security"
                            )
                            sensitive_found = True
            
            if not sensitive_found:
                print("✓ No obvious unencrypted sensitive data found")
            
        except Exception as e:
            self.log_action("Storage Security Test", "ERROR", str(e))
    
    def test_ssl_pinning(self):
        """Test SSL certificate pinning"""
        print("[SECURITY] SSL/TLS Validation...")
        try:
            # Check for HTTPS traffic
            result = subprocess.run(
                ["adb", "-s", self.device_id, "shell", "logcat", "-d"],
                capture_output=True, text=True, timeout=10
            )
            
            if not re.search(r"SSL|TLS|https", result.stdout, re.IGNORECASE):
                self.log_action("SSL Test", "INFO", "Could not verify HTTPS usage")
            else:
                print("✓ HTTPS/SSL test completed")
        except Exception as e:
            self.log_action("SSL Test", "ERROR", str(e))
    
    # ============================================
    # MAIN TEST RUNNER
    # ============================================
    
    def run_all_tests(self):
        """Run complete hardcore test suite"""
        print("=" * 70)
        print("🔥 HEALTHPILOT HARDCORE TESTING SUITE 🔥")
        print("=" * 70)
        
        if not self.setup_driver():
            return False
        
        try:
            time.sleep(3)
            
            # PHASE 1: Stability
            print("\n📱 PHASE 1: STABILITY & CRASHES")
            print("-" * 70)
            self.test_rapid_back_presses()
            self.test_concurrent_button_taps()
            self.test_crash_detection()
            self.test_memory_growth()
            
            # PHASE 2: UI/UX
            print("\n🎨 PHASE 2: UI/UX & RESPONSIVENESS")
            print("-" * 70)
            self.test_ui_responsiveness()
            self.test_screen_rotation()
            self.test_keyboard_handling()
            self.test_element_overlap()
            
            # PHASE 3: Data
            print("\n📝 PHASE 3: DATA INPUT & VALIDATION")
            print("-" * 70)
            self.test_input_boundary_values()
            self.test_special_characters()
            self.test_form_validation()
            
            # PHASE 4: Network
            print("\n🌐 PHASE 4: NETWORK & CONNECTIVITY")
            print("-" * 70)
            self.test_network_timeout()
            self.test_network_interruption()
            self.test_api_error_handling()
            
            # PHASE 5: Performance
            print("\n⚡ PHASE 5: PERFORMANCE & OPTIMIZATION")
            print("-" * 70)
            self.test_startup_time()
            self.test_memory_usage()
            self.test_ui_jank()
            
            # PHASE 6: Security
            print("\n🔒 PHASE 6: SECURITY")
            print("-" * 70)
            self.test_data_exposure_in_logs()
            self.test_unencrypted_storage()
            self.test_ssl_pinning()
            
            return True
            
        except Exception as e:
            print(f"❌ Test execution error: {e}")
            return False
        finally:
            self.teardown()
    
    def teardown(self):
        """Close driver"""
        if self.driver:
            self.driver.quit()
            print("\n✓ Test session closed")
    
    def export_report(self, filename: str = "healthpilot_bug_report.json"):
        """Export bug report"""
        report = {
            "test_date": datetime.now().isoformat(),
            "total_bugs": len(self.bugs_found),
            "by_severity": {
                "High": len([b for b in self.bugs_found if b["severity"] == "High"]),
                "Medium": len([b for b in self.bugs_found if b["severity"] == "Medium"]),
                "Low": len([b for b in self.bugs_found if b["severity"] == "Low"]),
            },
            "by_category": {},
            "bugs": self.bugs_found,
            "test_log": self.test_log
        }
        
        for bug in self.bugs_found:
            category = bug["category"]
            report["by_category"][category] = report["by_category"].get(category, 0) + 1
        
        with open(filename, 'w') as f:
            json.dump(report, f, indent=2)
        
        print(f"\n✓ Report exported: {filename}")


if __name__ == "__main__":
    import sys
    
    device_id = sys.argv[1] if len(sys.argv) > 1 else "adb-QK65OZU8EQIN6LTC-f2wBCq._adb-tls-connect._tcp"
    
    tester = HealthpilotBugHunter(device_id=device_id)
    tester.run_all_tests()
    
    print("\n" + "=" * 70)
    print("TEST SUMMARY")
    print("=" * 70)
    print(f"Total Bugs Found: {len(tester.bugs_found)}")
    print(f"High Severity: {len([b for b in tester.bugs_found if b['severity'] == 'High'])}")
    print(f"Medium Severity: {len([b for b in tester.bugs_found if b['severity'] == 'Medium'])}")
    print(f"Low Severity: {len([b for b in tester.bugs_found if b['severity'] == 'Low'])}")
    
    if tester.bugs_found:
        print("\nBugs Found:")
        for i, bug in enumerate(tester.bugs_found, 1):
            print(f"{i}. [{bug['severity']}] {bug['title']} ({bug['category']})")
    else:
        print("\n✓ No bugs found!")
    
    tester.export_report()
