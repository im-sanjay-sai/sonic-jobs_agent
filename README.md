# Autonomous Job Application Agent 🤖

An intelligent agent system that autonomously fills out job application forms using multimodal AI and browser automation.

## Overview

This system uses computer vision and natural language processing to:
- Analyze job application web pages using AI vision models
- Identify form fields and their requirements
- Map form fields to candidate CV data
- Automatically fill out applications
- Navigate through multi-page application processes
- Generate comprehensive reports and traces

## Features

- **Multi-AI Support**: Works with Anthropic Claude, OpenAI GPT-4V, and Google Gemini
- **Intelligent Field Mapping**: Advanced fuzzy matching for form fields
- **Robust Error Handling**: Retry logic and fallback strategies
- **Comprehensive Logging**: Detailed action traces and debugging information
- **Flexible Configuration**: Easily adjustable settings and parameters
- **Ubuntu/Linux Ready**: Designed to work in VirtualBox Ubuntu environment

## Quick Start

### Prerequisites

1. **Ubuntu 24 LTS** (recommended) or macOS/Windows with VirtualBox
2. **Python 3.11-3.13**
3. Required system packages:
   ```bash
   sudo apt-get install python3-tk gnome-screenshot
   ```

### Installation

1. **Clone/Download** the project files
2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```
3. **Verify setup** (optional):
   ```bash
   python -c "import tkinter; print('tkinter OK')"
   ```

### Basic Usage

**Simple run with default settings:**
```bash
python main.py
```

**Run with specific URL:**
```bash
python main.py "https://jobs.smartrecruiters.com/AbercrombieAndFitchCo/744000081085955-hollister-co-assistant-manager-santa-anita"
```

**Use different AI provider:**
```bash
python main.py --ai-provider openai
python main.py --ai-provider gemini
```

**Use enhanced agent (recommended):**
```bash
python enhanced_agent.py
```

## Project Structure

```
sonic_jobs_0/
├── README.md                    # This file
├── requirements.txt            # Python dependencies
├── test_data.json             # Sample CV data (DO NOT MODIFY)
├── config.py                  # Configuration settings
├── utils.py                   # Utility functions
├── job_application_agent.py   # Basic agent implementation
├── enhanced_agent.py          # Enhanced agent with better features
├── main.py                    # Main entry point
└── py_interaction/            # Browser automation library (DO NOT MODIFY)
    ├── host/
    │   └── host_device.py     # Local browser control
    ├── vnc/
    │   └── vnc_client.py      # Remote browser control
    └── commands/              # High-level commands
```

## Configuration

### API Keys
The system includes pre-configured API keys for the hackathon. You can also set environment variables:
```bash
export OPENAI_API_KEY="your-key-here"
export ANTHROPIC_API_KEY="your-key-here"  
export GOOGLE_API_KEY="your-key-here"
```

### Agent Settings
Modify `config.py` to adjust:
- Browser resolution and settings
- Field matching confidence thresholds
- Retry attempts and timeouts
- Debug output locations

## Test URLs

The system is designed to work with these job application URLs:
1. **Hollister Assistant Manager**: `https://jobs.smartrecruiters.com/AbercrombieAndFitchCo/744000081085955-hollister-co-assistant-manager-santa-anita`
2. **ApplyBoard Application**: `https://apply.appcast.io/jobs/50590620606/applyboard/apply`

## How It Works

### 1. Page Analysis
- Takes screenshot of current page
- Sends to AI vision model (Claude/GPT-4V/Gemini)
- Identifies form fields, buttons, and navigation elements
- Extracts field labels, types, and requirements

### 2. Field Mapping  
- Maps detected fields to CV data using:
  - Direct pattern matching
  - Fuzzy string matching
  - Field type inference
  - Confidence scoring

### 3. Form Filling
- Fills fields with appropriate CV data
- Handles different input types (text, dropdown, radio, etc.)
- Validates and formats data as needed
- Skips low-confidence matches for optional fields

### 4. Navigation
- Finds "Next" or "Continue" buttons
- Navigates to subsequent pages
- Stops when reaching the second page (as required)

### 5. Reporting
- Generates human-readable summary
- Lists all questions encountered
- Provides action traces for debugging
- Saves results to JSON files

## Output Files

The agent generates several output files:
- `job_application_result_[timestamp].json` - Basic results
- `enhanced_job_application_[timestamp].json` - Enhanced results
- `agent.log` - Action log file
- `debug_screenshots/` - Page screenshots for debugging
- `results/` - JSON result files

## CV Data Format

The agent uses `test_data.json` which contains:
- Personal information (name, email, phone, address)
- Professional details (current job, experience)
- Pre-answered questions for common application fields
- Demographic information for EEO forms

**Important**: Do not modify `test_data.json` as per competition rules.

## Troubleshooting

### Common Issues

**Import Error for tkinter**:
```bash
sudo apt-get install python3-tk
```

**Screenshot Permission Issues (macOS)**:
- Go to System Preferences → Security & Privacy → Privacy → Screen Recording
- Add your terminal application

**Browser Not Opening**:
- Ensure X server is running (Linux)
- Check that Chrome/Chromium is installed
- Verify display environment is set correctly

**AI API Errors**:
- Check internet connection
- Verify API keys are valid
- Try switching AI providers with `--ai-provider` flag

### Debug Mode

Enable debug mode by setting in `config.py`:
```python
AGENT_CONFIG["screenshot_debug"] = True
```

This saves screenshots at each step to help diagnose issues.

## VirtualBox Setup (Windows/Mac)

If running on Windows/Mac, set up Ubuntu in VirtualBox:

1. **Install VirtualBox** and create Ubuntu 24 LTS VM
2. **Configure VM** with:
   - At least 4GB RAM
   - Enable 3D acceleration
   - Install Guest Additions
3. **Install dependencies** in Ubuntu guest
4. **Copy project files** to Ubuntu VM
5. **Run agent** from within Ubuntu

## Limitations

- Requires GUI environment (X11/Wayland)
- Works with specific job sites tested
- May need manual CAPTCHA solving
- File upload simulation (no actual file transfer)
- Best effort field mapping (not 100% accurate)

## Performance Tips

- Use `enhanced_agent.py` for better accuracy
- Run on 1920x1080 resolution for optimal results
- Ensure stable internet connection for AI API calls
- Close other applications to reduce interference

## Support

For issues related to the `py_interaction` library, contact the hackathon organizers as per the rules.

For other issues, check:
1. Console output for error messages
2. Debug screenshots in `debug_screenshots/`
3. Log files for detailed action traces
4. Try different AI providers if one fails

## License

Hackathon project - all rights reserved.

