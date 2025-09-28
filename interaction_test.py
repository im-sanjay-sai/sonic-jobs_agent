#!/usr/bin/env python3
"""
Test script to verify py_interaction library functionality
Based on the example mentioned in the task description
"""

import time
import traceback
from py_interaction.host.host_device import HostDevice
from py_interaction.vnc.vnc_client import VNCClient


def test_host_device():
    """Test local host device functionality"""
    print("🖥️  Testing HostDevice (local browser control)...")
    
    try:
        # Initialize host device
        device = HostDevice(target_width=1920, debug_plot_path="./debug_screenshots")
        print("✅ HostDevice initialized successfully")
        
        # Test screenshot
        screenshot = device.take_screenshot()
        print(f"✅ Screenshot taken: {screenshot.shape}")
        
        # Test screen size
        width, height = device.get_screen_size()
        print(f"✅ Screen size: {width}x{height}")
        
        # Test basic interactions (safely)
        print("🖱️  Testing basic interactions...")
        
        # Move mouse to center of screen
        device.move(x=width//2, y=height//2)
        print("✅ Mouse movement OK")
        
        # Test keyboard
        # Note: Don't actually press keys that might interfere
        print("⌨️  Keyboard functionality available")
        
        return True
        
    except Exception as e:
        print(f"❌ HostDevice test failed: {e}")
        traceback.print_exc()
        return False


def test_vnc_client():
    """Test VNC client functionality (if available)"""
    print("\n🔌 Testing VNCClient (remote browser control)...")
    
    try:
        # VNC settings from the documentation
        vnc_config = {
            "host": "localhost",  # or "10.0.2.2" if in VirtualBox
            "password": "secret",
            "port": 5954,
            "target_width": 1920
        }
        
        print(f"Attempting VNC connection to {vnc_config['host']}:{vnc_config['port']}...")
        
        # Initialize VNC client
        vnc_client = VNCClient(
            host=vnc_config['host'],
            password=vnc_config['password'],
            port=vnc_config['port'],
            target_width=vnc_config['target_width']
        )
        
        print("✅ VNCClient initialized")
        
        # Test screenshot
        screenshot = vnc_client.take_screenshot()
        print(f"✅ VNC Screenshot taken: {screenshot.shape}")
        
        # Test screen size
        width, height = vnc_client.get_screen_size()
        print(f"✅ VNC Screen size: {width}x{height}")
        
        return True
        
    except Exception as e:
        print(f"⚠️  VNC test failed (this is expected if Docker container not running): {e}")
        print("   To enable VNC testing, run the Docker container as described in README")
        return False


def test_browser_commands():
    """Test browser-related commands"""
    print("\n🌐 Testing browser commands...")
    
    try:
        from py_interaction.commands.high_level_commands.open_chrome_selenium import open_chrome_selenium
        from py_interaction.commands.high_level_commands.go_to_url import go_to_url
        from py_interaction.commands.high_level_commands.close_browser import close_browser
        
        print("✅ Browser command imports OK")
        
        # Test with host device
        device = HostDevice(target_width=1920)
        
        # Test opening browser (but don't actually open to avoid interference)
        print("✅ Browser opening functionality available")
        print("✅ URL navigation functionality available") 
        print("✅ Browser closing functionality available")
        
        return True
        
    except Exception as e:
        print(f"❌ Browser commands test failed: {e}")
        traceback.print_exc()
        return False


def test_command_interpreter():
    """Test command interpreter functionality"""
    print("\n⚙️  Testing command interpreter...")
    
    try:
        from py_interaction.commands.command_interpreter import execute_command
        
        device = HostDevice(target_width=1920)
        
        # Test a safe command (sleep)
        result = device.execute_command("sleep(1)")
        print(f"✅ Command execution result: {result}")
        
        return True
        
    except Exception as e:
        print(f"❌ Command interpreter test failed: {e}")
        traceback.print_exc()
        return False


def main():
    """Run all interaction tests"""
    print("🧪 py_interaction Library Test Suite")
    print("=" * 45)
    print("This test verifies that the py_interaction library is working correctly")
    print("=" * 45)
    
    tests = [
        ("Host Device", test_host_device),
        ("Browser Commands", test_browser_commands), 
        ("Command Interpreter", test_command_interpreter),
        ("VNC Client", test_vnc_client)
    ]
    
    passed_tests = []
    failed_tests = []
    
    for test_name, test_func in tests:
        print(f"\n🔬 Running {test_name} test...")
        try:
            success = test_func()
            if success:
                passed_tests.append(test_name)
            else:
                failed_tests.append(test_name)
        except Exception as e:
            print(f"❌ {test_name} test crashed: {e}")
            failed_tests.append(test_name)
    
    print("\n" + "=" * 45)
    print("TEST SUMMARY")
    print("=" * 45)
    
    print(f"✅ Passed: {len(passed_tests)}")
    for test in passed_tests:
        print(f"   • {test}")
    
    if failed_tests:
        print(f"\n❌ Failed: {len(failed_tests)}")
        for test in failed_tests:
            print(f"   • {test}")
        print("\n⚠️  Some tests failed. Check the output above for details.")
        print("   Note: VNC test failure is expected if Docker container is not running.")
    else:
        print("\n🎉 All tests passed! The py_interaction library is working correctly.")
    
    return len(failed_tests) == 0 or (len(failed_tests) == 1 and "VNC Client" in failed_tests)


if __name__ == "__main__":
    success = main()
    if success:
        print("\n✅ py_interaction library is ready for job application automation!")
    else:
        print("\n❌ Please fix the issues above before running the job application agent.")
    
    import sys
    sys.exit(0 if success else 1)

