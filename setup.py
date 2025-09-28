#!/usr/bin/env python3
"""
Setup script for Job Application Agent
"""

import os
import sys
import subprocess
import platform
from pathlib import Path


def check_python_version():
    """Check if Python version is compatible"""
    version = sys.version_info
    if not (3, 11) <= (version.major, version.minor) <= (3, 13):
        print(f"❌ Python {version.major}.{version.minor} detected")
        print("⚠️  This project requires Python 3.11-3.13")
        print("Please install a compatible Python version")
        return False
    
    print(f"✅ Python {version.major}.{version.minor}.{version.micro} OK")
    return True


def check_system_packages():
    """Check and install required system packages"""
    system = platform.system().lower()
    
    if system == "linux":
        print("🐧 Linux detected - checking system packages...")
        
        # Check if apt is available
        try:
            subprocess.run(["which", "apt-get"], check=True, capture_output=True)
        except subprocess.CalledProcessError:
            print("❌ apt-get not found - please install tkinter manually")
            return False
        
        # Install required packages
        packages = ["python3-tk", "gnome-screenshot"]
        for package in packages:
            try:
                print(f"  Installing {package}...")
                subprocess.run([
                    "sudo", "apt-get", "install", "-y", package
                ], check=True, capture_output=True)
                print(f"  ✅ {package} installed")
            except subprocess.CalledProcessError as e:
                print(f"  ⚠️  Failed to install {package}: {e}")
                print(f"  Please run manually: sudo apt-get install {package}")
        
    elif system == "darwin":
        print("🍎 macOS detected - tkinter should be available")
        print("  If issues occur, install Python via official installer")
        
    elif system == "windows":
        print("🪟 Windows detected - tkinter should be available")
        print("  Consider using Ubuntu in VirtualBox for best results")
    
    return True


def test_tkinter():
    """Test if tkinter is available"""
    try:
        import tkinter
        print("✅ tkinter import OK")
        
        # Test basic functionality
        root = tkinter.Tk()
        root.withdraw()  # Hide window
        root.destroy()
        print("✅ tkinter functionality OK")
        return True
        
    except ImportError:
        print("❌ tkinter not available")
        print("  Please install python3-tk package")
        return False
    except Exception as e:
        print(f"❌ tkinter test failed: {e}")
        return False


def install_python_packages():
    """Install Python package dependencies"""
    requirements_file = Path(__file__).parent / "requirements.txt"
    
    if not requirements_file.exists():
        print("❌ requirements.txt not found")
        return False
    
    print("📦 Installing Python packages...")
    try:
        subprocess.run([
            sys.executable, "-m", "pip", "install", "-r", str(requirements_file)
        ], check=True)
        print("✅ Python packages installed successfully")
        return True
        
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to install packages: {e}")
        print("  Try running manually: pip install -r requirements.txt")
        return False


def test_imports():
    """Test if all required imports work"""
    test_modules = [
        "pyautogui",
        "cv2",
        "numpy", 
        "openai",
        "anthropic",
        "google.generativeai"
    ]
    
    print("🧪 Testing imports...")
    failed_imports = []
    
    for module in test_modules:
        try:
            __import__(module)
            print(f"  ✅ {module}")
        except ImportError as e:
            print(f"  ❌ {module}: {e}")
            failed_imports.append(module)
    
    if failed_imports:
        print(f"\n⚠️  Failed imports: {', '.join(failed_imports)}")
        print("  Try running: pip install -r requirements.txt")
        return False
    
    print("✅ All imports successful")
    return True


def check_cv_data():
    """Check if CV data file exists and is valid"""
    cv_file = Path(__file__).parent / "test_data.json"
    
    if not cv_file.exists():
        print("❌ test_data.json not found")
        print("  This file contains the candidate CV data and is required")
        return False
    
    try:
        import json
        with open(cv_file, 'r') as f:
            data = json.load(f)
        
        required_fields = ['firstName', 'lastName', 'email']
        missing_fields = [f for f in required_fields if not data.get(f)]
        
        if missing_fields:
            print(f"❌ test_data.json missing required fields: {missing_fields}")
            return False
        
        print(f"✅ CV data OK for {data['firstName']} {data['lastName']}")
        return True
        
    except json.JSONDecodeError as e:
        print(f"❌ test_data.json is not valid JSON: {e}")
        return False
    except Exception as e:
        print(f"❌ Error reading test_data.json: {e}")
        return False


def create_directories():
    """Create necessary directories"""
    dirs = ["debug_screenshots", "results"]
    
    for dir_name in dirs:
        dir_path = Path(__file__).parent / dir_name
        dir_path.mkdir(exist_ok=True)
        print(f"✅ Directory created: {dir_name}")


def run_basic_test():
    """Run a basic functionality test"""
    print("🧪 Running basic functionality test...")
    
    try:
        # Test device initialization
        from py_interaction.host.host_device import HostDevice
        device = HostDevice(target_width=1920)
        print("  ✅ HostDevice initialization OK")
        
        # Test screenshot capability
        screenshot = device.get_screenshot_base64()
        if screenshot and len(screenshot) > 100:
            print("  ✅ Screenshot capability OK")
        else:
            print("  ❌ Screenshot test failed")
            return False
        
        print("✅ Basic functionality test passed")
        return True
        
    except Exception as e:
        print(f"❌ Basic test failed: {e}")
        return False


def main():
    """Main setup function"""
    print("🤖 Job Application Agent Setup")
    print("=" * 40)
    
    checks = [
        ("Python Version", check_python_version),
        ("System Packages", check_system_packages),
        ("Tkinter", test_tkinter),
        ("Python Packages", install_python_packages),
        ("Import Test", test_imports),
        ("CV Data", check_cv_data),
        ("Directories", create_directories),
        ("Basic Test", run_basic_test)
    ]
    
    failed_checks = []
    
    for check_name, check_func in checks:
        print(f"\n🔍 {check_name}...")
        try:
            if not check_func():
                failed_checks.append(check_name)
        except Exception as e:
            print(f"❌ {check_name} failed with error: {e}")
            failed_checks.append(check_name)
    
    print("\n" + "=" * 40)
    print("SETUP SUMMARY")
    print("=" * 40)
    
    if not failed_checks:
        print("🎉 All checks passed! Setup complete.")
        print("\nYou can now run the agent:")
        print("  python main.py")
        print("  python enhanced_agent.py")
        return True
    else:
        print(f"⚠️  {len(failed_checks)} checks failed:")
        for check in failed_checks:
            print(f"  • {check}")
        print("\nPlease fix the issues above before running the agent.")
        return False


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)

