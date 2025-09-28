#!/usr/bin/env python3
"""
Configuration module for the Job Application Agent
"""

import os
from typing import Dict, Any

# AI Provider API Keys (from environment variables)
API_KEYS = {
    "openai": os.getenv("OPENAI_API_KEY", ""),
    "anthropic": os.getenv("ANTHROPIC_API_KEY", ""),
    "gemini": os.getenv("GOOGLE_API_KEY", "")
}

# Agent Configuration
AGENT_CONFIG = {
    "max_pages_per_application": 10,
    "max_retry_attempts": 3,
    "screenshot_debug": True,
    "debug_output_dir": "./debug_screenshots",
    "results_output_dir": "./results",
    "page_load_timeout": 5,
    "field_fill_delay": 0.5,
    "navigation_delay": 2,
    "confidence_threshold": 0.5
}

# Browser Configuration
BROWSER_CONFIG = {
    "target_width": 1920,
    "target_height": 1080,
    "headless": False,
    "user_agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
}

# Field Mapping Patterns
FIELD_PATTERNS = {
    "name_patterns": [
        "first name", "firstname", "given name", "name",
        "last name", "lastname", "surname", "family name"
    ],
    "contact_patterns": [
        "email", "e-mail", "phone", "telephone", "mobile", "cell",
        "address", "street", "city", "state", "zip", "postal", "country"
    ],
    "professional_patterns": [
        "job title", "position", "company", "employer", "experience",
        "salary", "wage", "compensation", "resume", "cv", "upload"
    ],
    "eligibility_patterns": [
        "authorization", "visa", "sponsorship", "eligible", "relocate",
        "veteran", "disability", "gender", "race", "ethnicity"
    ]
}

# Common field values for standardized responses
STANDARD_RESPONSES = {
    "salary_ranges": [
        "$100,000 - $124,999", "$125,000 - $149,999", "$15,000 - $29,999",
        "$150,000 - $174,999", "$175,000 - $224,999", "$225,000 - $275,000",
        "$30,000 - $44,999", "$45,000 - $59,999", "$60,000 - $79,999",
        "$80,000 - $99,999", "0 - $14,999", "more than $275,000"
    ],
    "yes_no_responses": {
        "visa_sponsorship": "No",
        "non_compete": "No",
        "veteran_status": "I am not a veteran",
        "disability_status": "No, I do not have a disability and have not had one in the past",
        "willing_to_relocate": "No, I am not willing to relocate at my own expense and I am not within a commutable distance.",
        "work_authorization": "Yes"
    },
    "demographic_responses": {
        "gender": "Female",
        "race_ethnicity": "4-Black or African American (Not Hispanic or Latino) (United States of America)",
    }
}

def get_config() -> Dict[str, Any]:
    """Get complete configuration dictionary"""
    return {
        "api_keys": API_KEYS,
        "agent": AGENT_CONFIG,
        "browser": BROWSER_CONFIG,
        "field_patterns": FIELD_PATTERNS,
        "standard_responses": STANDARD_RESPONSES
    }

def get_api_key(provider: str) -> str:
    """Get API key for specific provider"""
    return API_KEYS.get(provider, "")

def create_directories():
    """Create necessary directories for the agent"""
    import os
    os.makedirs(AGENT_CONFIG["debug_output_dir"], exist_ok=True)
    os.makedirs(AGENT_CONFIG["results_output_dir"], exist_ok=True)

