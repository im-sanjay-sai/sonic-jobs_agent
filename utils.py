#!/usr/bin/env python3
"""
Utility functions for the Job Application Agent
"""

import re
import json
import time
from typing import Dict, List, Any, Tuple, Optional
from datetime import datetime
import difflib


def clean_text(text: str) -> str:
    """Clean and normalize text for better matching"""
    if not text:
        return ""
    # Remove extra whitespace, normalize case
    text = re.sub(r'\s+', ' ', text.strip().lower())
    # Remove special characters but keep basic punctuation
    text = re.sub(r'[^\w\s\-\.\,\?\!\:]', ' ', text)
    return text


def extract_field_label(text: str) -> str:
    """Extract meaningful label from field text"""
    # Remove common form indicators
    text = re.sub(r'\*\s*$', '', text)  # Remove required asterisks
    text = re.sub(r'\s*\(required\)\s*$', '', text, flags=re.IGNORECASE)
    text = re.sub(r'\s*\(optional\)\s*$', '', text, flags=re.IGNORECASE)
    return text.strip()


def fuzzy_match_field(field_label: str, patterns: List[str], threshold: float = 0.6) -> Tuple[str, float]:
    """
    Use fuzzy matching to find the best pattern match for a field label
    
    Args:
        field_label: The field label to match
        patterns: List of patterns to match against
        threshold: Minimum similarity threshold
    
    Returns:
        Tuple of (best_match, confidence_score)
    """
    field_label = clean_text(field_label)
    best_match = ""
    best_score = 0.0
    
    for pattern in patterns:
        pattern_clean = clean_text(pattern)
        
        # Try exact substring match first
        if pattern_clean in field_label or field_label in pattern_clean:
            score = 0.9
        else:
            # Use difflib for fuzzy matching
            score = difflib.SequenceMatcher(None, field_label, pattern_clean).ratio()
        
        if score > best_score and score >= threshold:
            best_score = score
            best_match = pattern
    
    return best_match, best_score


def detect_field_type(field_info: Dict) -> str:
    """
    Detect the probable field type based on label and context
    
    Args:
        field_info: Dictionary containing field information
        
    Returns:
        Estimated field type
    """
    label = clean_text(field_info.get('label', ''))
    
    # Email detection
    if any(keyword in label for keyword in ['email', 'e-mail']):
        return 'email'
    
    # Phone detection
    if any(keyword in label for keyword in ['phone', 'telephone', 'mobile', 'cell']):
        return 'phone'
    
    # Date detection
    if any(keyword in label for keyword in ['date', 'birth', 'dob', 'born']):
        return 'date'
    
    # Dropdown/select detection
    if any(keyword in label for keyword in ['select', 'choose', 'pick', 'option']):
        return 'dropdown'
    
    # File upload detection
    if any(keyword in label for keyword in ['upload', 'attach', 'file', 'resume', 'cv']):
        return 'file'
    
    # Checkbox/radio detection patterns
    if any(keyword in label for keyword in ['agree', 'accept', 'confirm', 'yes', 'no']):
        if 'yes' in label and 'no' in label:
            return 'radio'
        return 'checkbox'
    
    # Default to text
    return 'text'


def format_phone_number(phone: str) -> str:
    """Format phone number for better compatibility"""
    if not phone:
        return ""
    
    # Remove all non-numeric characters
    digits = re.sub(r'\D', '', phone)
    
    # Format based on length
    if len(digits) == 10:
        return f"({digits[:3]}) {digits[3:6]}-{digits[6:]}"
    elif len(digits) == 11 and digits[0] == '1':
        return f"+1 ({digits[1:4]}) {digits[4:7]}-{digits[7:]}"
    else:
        return phone  # Return original if can't format


def format_date(date_str: str, target_format: str = "MM/dd/yyyy") -> str:
    """
    Format date string to target format
    
    Args:
        date_str: Input date string
        target_format: Target date format
        
    Returns:
        Formatted date string
    """
    if not date_str:
        return ""
    
    # Common date patterns
    patterns = [
        r'(\d{2})-(\d{2})-(\d{4})',  # MM-DD-YYYY
        r'(\d{2})/(\d{2})/(\d{4})',  # MM/DD/YYYY
        r'(\d{4})-(\d{2})-(\d{2})',  # YYYY-MM-DD
        r'(\d{1,2})-(\d{1,2})-(\d{4})',  # M-D-YYYY
    ]
    
    for pattern in patterns:
        match = re.match(pattern, date_str)
        if match:
            groups = match.groups()
            if len(groups) == 3:
                if target_format == "MM/dd/yyyy":
                    # Assume first two patterns are MM-DD-YYYY
                    if pattern.startswith(r'(\d{4})'):  # YYYY-MM-DD
                        return f"{groups[1]}/{groups[2]}/{groups[0]}"
                    else:  # MM-DD-YYYY or similar
                        return f"{groups[0]}/{groups[1]}/{groups[2]}"
    
    return date_str  # Return original if can't parse


def extract_salary_range(text: str, salary_options: List[str]) -> str:
    """
    Extract or match salary range from text
    
    Args:
        text: Text that might contain salary information
        salary_options: List of available salary options
        
    Returns:
        Best matching salary range
    """
    if not text:
        return "$30,000 - $44,999"  # Default fallback
    
    text_clean = clean_text(text)
    
    # Direct match in options
    for option in salary_options:
        if clean_text(option) == text_clean:
            return option
    
    # Extract numbers and try to match range
    numbers = re.findall(r'\d{1,3}(?:,\d{3})*', text)
    if len(numbers) >= 2:
        try:
            low = int(numbers[0].replace(',', ''))
            high = int(numbers[1].replace(',', ''))
            
            # Find closest matching range
            for option in salary_options:
                option_numbers = re.findall(r'\d{1,3}(?:,\d{3})*', option)
                if len(option_numbers) >= 2:
                    option_low = int(option_numbers[0].replace(',', ''))
                    option_high = int(option_numbers[1].replace(',', ''))
                    
                    # Check if input range overlaps with option range
                    if not (high < option_low or low > option_high):
                        return option
        except ValueError:
            pass
    
    # Return default if no match found
    return "$30,000 - $44,999"


def validate_email(email: str) -> bool:
    """Validate email format"""
    if not email:
        return False
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return bool(re.match(pattern, email))


def validate_phone(phone: str) -> bool:
    """Validate phone number format"""
    if not phone:
        return False
    digits = re.sub(r'\D', '', phone)
    return len(digits) >= 10


def save_json_result(data: Dict, filename: str, output_dir: str = "./results") -> str:
    """
    Save dictionary data as JSON file
    
    Args:
        data: Data to save
        filename: Output filename
        output_dir: Output directory
        
    Returns:
        Full path to saved file
    """
    import os
    os.makedirs(output_dir, exist_ok=True)
    
    filepath = os.path.join(output_dir, filename)
    with open(filepath, 'w') as f:
        json.dump(data, f, indent=2, default=str)
    
    return filepath


def log_action(action_type: str, details: Dict, log_file: str = "agent.log"):
    """
    Log agent actions with timestamp
    
    Args:
        action_type: Type of action performed
        details: Action details dictionary
        log_file: Log file path
    """
    import os
    
    log_entry = {
        "timestamp": datetime.now().isoformat(),
        "action_type": action_type,
        "details": details
    }
    
    # Append to log file
    with open(log_file, 'a') as f:
        f.write(json.dumps(log_entry) + '\n')


def find_best_button(buttons: List[Dict], preferred_texts: List[str] = None) -> Optional[Dict]:
    """
    Find the best navigation button from a list of buttons
    
    Args:
        buttons: List of button dictionaries
        preferred_texts: List of preferred button texts in order of preference
        
    Returns:
        Best button dictionary or None
    """
    if not buttons:
        return None
    
    if not preferred_texts:
        preferred_texts = ['next', 'continue', 'submit', 'proceed', 'apply']
    
    # First, look for exact matches
    for preferred in preferred_texts:
        for button in buttons:
            button_text = clean_text(button.get('text', ''))
            if preferred in button_text:
                return button
    
    # If no exact matches, return the first button marked as primary
    for button in buttons:
        if button.get('type') == 'primary':
            return button
    
    # Last resort: return first button
    return buttons[0] if buttons else None


def calculate_form_completion_score(filled_fields: int, total_fields: int, required_fields: int = None) -> float:
    """
    Calculate a completion score for form filling
    
    Args:
        filled_fields: Number of fields successfully filled
        total_fields: Total number of fields on the form
        required_fields: Number of required fields (if known)
        
    Returns:
        Completion score between 0 and 1
    """
    if total_fields == 0:
        return 1.0
    
    base_score = filled_fields / total_fields
    
    # Bonus for filling required fields if known
    if required_fields and required_fields > 0:
        required_score = min(filled_fields, required_fields) / required_fields
        # Weight required fields more heavily
        return (base_score * 0.4) + (required_score * 0.6)
    
    return base_score


def escape_special_chars(text: str) -> str:
    """Escape special characters for safe text input"""
    if not text:
        return ""
    
    # Replace problematic characters that might cause issues in form inputs
    replacements = {
        '"': "'",
        '\n': ' ',
        '\r': ' ',
        '\t': ' '
    }
    
    for old, new in replacements.items():
        text = text.replace(old, new)
    
    # Normalize whitespace
    text = re.sub(r'\s+', ' ', text).strip()
    return text

