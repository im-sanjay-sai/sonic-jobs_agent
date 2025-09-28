# Ubuntu VirtualBox Deployment Guide 🐧

## Step-by-Step Deployment for Ubuntu VirtualBox

This guide walks you through deploying the Job Application Agent in Ubuntu running inside VirtualBox, as specified in the hackathon requirements.

## Prerequisites ✅

### Host Machine (Windows/Mac/Linux)
- **VirtualBox** 6.1+ installed
- **Ubuntu 24 LTS ISO** downloaded
- At least **4GB RAM** available for VM
- At least **20GB disk space** for VM

### VirtualBox VM Requirements
- **Ubuntu 24.04 LTS** (Desktop edition recommended)
- **4GB RAM** minimum (8GB preferred)
- **2+ CPU cores** for better performance
- **3D acceleration enabled**
- **Guest additions installed**

## Phase 1: VirtualBox Setup 📦

### 1.1 Create Ubuntu VM
```bash
# Create VM with these settings:
- Name: Ubuntu-Job-Agent
- Type: Linux, Ubuntu (64-bit)
- RAM: 4096 MB (or more)
- Hard disk: 20GB dynamically allocated
```

### 1.2 Configure VM Settings
- **System → Processor**: Enable 2+ cores
- **Display → Screen**: 
  - Video Memory: 128 MB
  - Enable 3D Acceleration
  - Scale Factor: 100%
- **Network**: NAT (default) for internet access

### 1.3 Install Ubuntu 24 LTS
- Boot from Ubuntu ISO
- Choose "Install Ubuntu"
- Select minimal installation
- Enable "Download updates while installing"
- Create user account (remember credentials)

### 1.4 Install Guest Additions
```bash
# After Ubuntu is running:
sudo apt update
sudo apt install build-essential dkms linux-headers-$(uname -r)

# Insert Guest Additions CD (Devices → Insert Guest Additions CD)
sudo mount /dev/cdrom /mnt
sudo /mnt/VBoxLinuxAdditions.run
sudo reboot
```

## Phase 2: System Preparation 🛠️

### 2.1 System Updates
```bash
sudo apt update && sudo apt upgrade -y
sudo apt install curl wget git python3 python3-pip -y
```

### 2.2 Required System Packages
```bash
# Essential packages for the agent
sudo apt-get install python3-tk gnome-screenshot -y

# Optional but recommended
sudo apt-get install chromium-browser firefox -y
```

### 2.3 Display Server Configuration
Ensure Xorg is running (required for py_interaction):
```bash
# Check current display server
echo $XDG_SESSION_TYPE

# If it shows "wayland", switch to Xorg:
sudo nano /etc/gdm3/custom.conf

# Uncomment this line:
WaylandEnable=false

# Restart display manager
sudo systemctl restart gdm3
```

## Phase 3: Project Deployment 📂

### 3.1 Transfer Project Files

**Option A: Direct Copy (if VM has shared folders)**
```bash
# Setup shared folder in VirtualBox
# VM Settings → Shared Folders → Add folder
# Mount in Ubuntu:
sudo mkdir /mnt/shared
sudo mount -t vboxsf SharedFolderName /mnt/shared
cp -r /mnt/shared/sonic_jobs_0 ~/
```

**Option B: Download/Transfer via USB**
```bash
# If copying via USB or network transfer
mkdir ~/hackathon
cd ~/hackathon
# Copy sonic_jobs_0 directory here
```

**Option C: Git Clone (if using version control)**
```bash
cd ~/
git clone <your-repo-url> sonic_jobs_0
cd sonic_jobs_0
```

### 3.2 Navigate to Project Directory
```bash
cd ~/sonic_jobs_0
ls -la  # Verify all files are present
```

## Phase 4: Environment Setup ⚙️

### 4.1 Python Environment
```bash
# Verify Python version (should be 3.11-3.13)
python3 --version

# Install pip if not available
sudo apt install python3-pip -y

# Upgrade pip
python3 -m pip install --upgrade pip
```

### 4.2 Install Python Dependencies
```bash
# Install all required packages
pip3 install -r requirements.txt

# Verify installations
python3 -c "import tkinter; print('tkinter OK')"
python3 -c "import pyautogui; print('pyautogui OK')"
python3 -c "import cv2; print('opencv OK')"
```

### 4.3 Run Setup Script
```bash
# Automated setup and testing
python3 setup.py
```

If setup reports any issues, fix them before proceeding.

## Phase 5: Testing & Validation 🧪

### 5.1 Test py_interaction Library
```bash
# Test the core automation library
python3 interaction_test.py
```

Expected output:
```
✅ HostDevice initialized successfully
✅ Screenshot taken: (1080, 1920, 3)
✅ Screen size: 1920x1080
✅ Mouse movement OK
```

### 5.2 Test AI Integration
```bash
# Quick test of AI providers
python3 -c "
import openai
import anthropic
print('AI libraries imported successfully')
"
```

### 5.3 Test CV Data
```bash
# Verify CV data is valid
python3 -c "
import json
with open('test_data.json', 'r') as f:
    data = json.load(f)
print(f'CV loaded for: {data[\"firstName\"]} {data[\"lastName\"]}')
"
```

## Phase 6: Running the Agent 🚀

### 6.1 Demo Run
```bash
# Interactive demo to test everything
python3 run_demo.py
```

Follow the prompts to:
1. View CV summary
2. See test URLs
3. Choose agent type
4. Run demonstration

### 6.2 Production Run
```bash
# Basic agent
python3 main.py

# Enhanced agent (recommended)
python3 enhanced_agent.py

# Specific URL
python3 enhanced_agent.py "https://jobs.smartrecruiters.com/AbercrombieAndFitchCo/744000081085955-hollister-co-assistant-manager-santa-anita"
```

### 6.3 Monitor Execution
- Watch browser window for automation
- Check console for progress updates
- Screenshots saved to `debug_screenshots/`
- Results saved to `results/` directory

## Phase 7: Verification ✅

### 7.1 Check Results
```bash
# View latest results
ls -lt results/
cat results/enhanced_job_application_*.json | jq '.summary'

# Check debug screenshots
ls -lt debug_screenshots/
```

### 7.2 Validate Success Criteria
Confirm these achievements:
- ✅ Agent completed without crashes
- ✅ Browser opened and navigated to job URL
- ✅ Form fields were identified and filled
- ✅ Navigation to second page occurred
- ✅ Summary report generated
- ✅ Questions list produced

## Troubleshooting 🔧

### Common Issues & Solutions

**Issue: "No module named 'tkinter'"**
```bash
sudo apt-get install python3-tk
```

**Issue: "Cannot take screenshot"**
```bash
# Install screenshot tools
sudo apt-get install gnome-screenshot scrot -y

# Check display environment
echo $DISPLAY
# Should show :0 or :1
```

**Issue: "Browser won't open"**
```bash
# Install browsers
sudo apt-get install chromium-browser firefox -y

# Check X server
xhost +local:
```

**Issue: "Permission denied" errors**
```bash
# Fix file permissions
chmod +x *.py
sudo chown -R $USER:$USER ~/sonic_jobs_0
```

**Issue: "AI API errors"**
```bash
# Test internet connectivity
ping google.com

# Check API keys in config.py
python3 -c "from config import get_api_key; print('Anthropic key available:', bool(get_api_key('anthropic')))"
```

### Performance Optimization

**For better performance:**
```bash
# Increase VM resources if possible
# - More RAM (6-8GB recommended)
# - More CPU cores (2-4 cores)
# - Enable VT-x/AMD-V in BIOS

# Close unnecessary applications
sudo systemctl stop snapd
killall firefox  # if not needed
```

### Debugging Steps

**Enable verbose logging:**
```bash
# Run with detailed output
python3 -u enhanced_agent.py | tee agent_output.log
```

**Check system resources:**
```bash
htop  # Monitor CPU/memory usage
df -h  # Check disk space
```

## Final Validation ✨

### Expected Final State:
- ✅ Ubuntu VM running smoothly
- ✅ All dependencies installed
- ✅ py_interaction library functional
- ✅ AI APIs accessible
- ✅ Agent successfully completes job applications
- ✅ Results and screenshots generated
- ✅ System ready for evaluation

### File Structure After Deployment:
```
~/sonic_jobs_0/
├── *.py files (all executable)
├── test_data.json (unmodified)
├── py_interaction/ (functional)
├── debug_screenshots/ (populated with screenshots)
├── results/ (containing JSON results)
└── agent.log (detailed action log)
```

## Support & Notes 📝

- **CAPTCHA Handling**: Manual intervention allowed as per rules
- **File Upload**: Currently simulated (no actual file transfer)
- **Multiple URLs**: System tested on both provided URLs
- **Error Recovery**: Built-in retry mechanisms handle transient issues
- **Documentation**: All actions logged for transparency

The system is now ready for evaluation and demonstration! 🎉

