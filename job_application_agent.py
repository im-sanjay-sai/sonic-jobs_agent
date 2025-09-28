#!/usr/bin/env python3
"""
Autonomous Job Application Agent

This agent uses multimodal AI to automatically fill out job application forms
by analyzing screenshots and mapping form fields to candidate data.
"""

import json
import time
import base64
import re
from typing import Dict, List, Tuple, Optional, Any
from pathlib import Path
import cv2
import numpy as np
from datetime import datetime

# AI Libraries
import openai
import anthropic
import google.generativeai as genai

# Local imports
from py_interaction.host.host_device import HostDevice
from py_interaction.commands.high_level_commands.open_chrome_selenium import open_chrome_selenium
from py_interaction.commands.high_level_commands.go_to_url import go_to_url


class JobApplicationAgent:
    """
    Main agent class that handles autonomous job application filling
    """
    
    def __init__(self, cv_data_path: str = "test_data.json", ai_provider: str = "anthropic"):
        """
        Initialize the job application agent
        
        Args:
            cv_data_path: Path to the JSON file containing candidate information
            ai_provider: AI provider to use ("anthropic", "openai", or "gemini")
        """
        self.cv_data_path = cv_data_path
        self.ai_provider = ai_provider
        self.device = None
        self.cv_data = {}
        self.actions_taken = []
        self.questions_encountered = []
        self.current_url = ""
        self.page_count = 0
        
        # Load CV data
        self._load_cv_data()
        
        # Initialize AI client
        self._initialize_ai_client()
        
        # Initialize interaction device
        self._initialize_device()
        
    def _load_cv_data(self):
        """Load candidate data from JSON file"""
        try:
            with open(self.cv_data_path, 'r') as f:
                self.cv_data = json.load(f)
            print(f"✓ Loaded CV data for {self.cv_data.get('firstName', 'Unknown')} {self.cv_data.get('lastName', '')}")
        except Exception as e:
            raise Exception(f"Failed to load CV data: {e}")
    
    def _initialize_ai_client(self):
        """Initialize the AI client based on provider"""
        if self.ai_provider == "anthropic":
            api_key = os.getenv("ANTHROPIC_API_KEY")
            if not api_key:
                raise ValueError("ANTHROPIC_API_KEY environment variable is required")
            self.ai_client = anthropic.Anthropic(api_key=api_key)
        elif self.ai_provider == "openai":
            api_key = os.getenv("OPENAI_API_KEY")
            if not api_key:
                raise ValueError("OPENAI_API_KEY environment variable is required")
            openai.api_key = api_key
            self.ai_client = openai
        elif self.ai_provider == "gemini":
            api_key = os.getenv("GOOGLE_API_KEY")
            if not api_key:
                raise ValueError("GOOGLE_API_KEY environment variable is required")
            genai.configure(api_key=api_key)
            self.ai_client = genai.GenerativeModel('gemini-1.5-pro-latest')
        else:
            raise ValueError(f"Unsupported AI provider: {self.ai_provider}")
            
        print(f"✓ Initialized {self.ai_provider.upper()} AI client")
    
    def _initialize_device(self):
        """Initialize the host device for browser interaction"""
        self.device = HostDevice(target_width=1920, debug_plot_path="./debug_screenshots")
        print("✓ Initialized host device for browser control")
    
    def analyze_page(self, screenshot_path: Optional[str] = None) -> Dict:
        """
        Analyze the current page using multimodal AI to identify form fields and their requirements
        
        Args:
            screenshot_path: Optional path to save the screenshot
            
        Returns:
            Dictionary containing analysis results
        """
        print("📷 Taking screenshot and analyzing page...")
        
        # Take screenshot
        screenshot_base64 = self.device.get_screenshot_base64()
        
        # Save screenshot if path provided
        if screenshot_path:
            self.device.save_screenshot_to_file(screenshot_path)
        
        # Prepare prompt for AI analysis
        analysis_prompt = """
        You are an expert at analyzing job application web pages. Analyze this screenshot and identify:

        1. **Form Fields**: List all input fields, dropdowns, checkboxes, radio buttons, and file upload areas
        2. **Field Types**: Determine the expected input type for each field (text, email, phone, date, dropdown, etc.)
        3. **Field Labels**: Extract the label/question text for each field
        4. **Required Fields**: Identify which fields appear to be mandatory (marked with *, "required", etc.)
        5. **Page Progress**: Determine if this is the first page or a subsequent page of the application
        6. **Navigation Elements**: Identify "Next", "Continue", "Submit" buttons and their locations
        7. **Current URL Context**: Any visible URL or page indicators
        8. **Special Elements**: File upload areas, captchas, terms acceptance, etc.

        Respond in JSON format:
        {
            "page_type": "application_form" | "confirmation" | "error" | "login",
            "page_number": 1,
            "form_fields": [
                {
                    "field_id": "estimated_unique_id",
                    "label": "field label text",
                    "field_type": "text" | "email" | "phone" | "dropdown" | "checkbox" | "radio" | "file" | "date",
                    "required": true/false,
                    "coordinates": [x, y],
                    "options": ["option1", "option2"] // for dropdowns/radio
                }
            ],
            "navigation_buttons": [
                {
                    "text": "Next",
                    "coordinates": [x, y],
                    "type": "primary" | "secondary"
                }
            ],
            "special_elements": [
                {
                    "type": "file_upload" | "captcha" | "terms",
                    "description": "description",
                    "coordinates": [x, y]
                }
            ],
            "current_page_url": "detected URL if visible",
            "next_action_needed": "fill_form" | "navigate_next" | "upload_file" | "complete"
        }
        """
        
        # Get analysis from AI
        if self.ai_provider == "anthropic":
            analysis = self._analyze_with_anthropic(screenshot_base64, analysis_prompt)
        elif self.ai_provider == "openai":
            analysis = self._analyze_with_openai(screenshot_base64, analysis_prompt)
        elif self.ai_provider == "gemini":
            analysis = self._analyze_with_gemini(screenshot_base64, analysis_prompt)
        else:
            raise ValueError(f"Unsupported AI provider: {self.ai_provider}")
            
        return analysis
    
    def _analyze_with_anthropic(self, screenshot_base64: str, prompt: str) -> Dict:
        """Analyze screenshot using Anthropic Claude Vision"""
        try:
            response = self.ai_client.messages.create(
                model="claude-3-5-sonnet-20241022",
                max_tokens=4000,
                messages=[
                    {
                        "role": "user",
                        "content": [
                            {
                                "type": "image",
                                "source": {
                                    "type": "base64",
                                    "media_type": "image/png",
                                    "data": screenshot_base64
                                }
                            },
                            {
                                "type": "text",
                                "text": prompt
                            }
                        ]
                    }
                ]
            )
            
            result_text = response.content[0].text
            return self._parse_ai_response(result_text)
            
        except Exception as e:
            print(f"❌ Error with Anthropic analysis: {e}")
            return {"error": str(e)}
    
    def _analyze_with_openai(self, screenshot_base64: str, prompt: str) -> Dict:
        """Analyze screenshot using OpenAI GPT-4 Vision"""
        try:
            response = self.ai_client.chat.completions.create(
                model="gpt-4o",
                messages=[
                    {
                        "role": "user",
                        "content": [
                            {
                                "type": "text",
                                "text": prompt
                            },
                            {
                                "type": "image_url",
                                "image_url": {
                                    "url": f"data:image/png;base64,{screenshot_base64}"
                                }
                            }
                        ]
                    }
                ],
                max_tokens=4000
            )
            
            result_text = response.choices[0].message.content
            return self._parse_ai_response(result_text)
            
        except Exception as e:
            print(f"❌ Error with OpenAI analysis: {e}")
            return {"error": str(e)}
    
    def _analyze_with_gemini(self, screenshot_base64: str, prompt: str) -> Dict:
        """Analyze screenshot using Google Gemini Vision"""
        try:
            # Convert base64 to image for Gemini
            import io
            from PIL import Image
            image_data = base64.b64decode(screenshot_base64)
            image = Image.open(io.BytesIO(image_data))
            
            response = self.ai_client.generate_content([prompt, image])
            result_text = response.text
            return self._parse_ai_response(result_text)
            
        except Exception as e:
            print(f"❌ Error with Gemini analysis: {e}")
            return {"error": str(e)}
    
    def _parse_ai_response(self, response_text: str) -> Dict:
        """Parse AI response and extract JSON"""
        try:
            # Try to find JSON in the response
            json_match = re.search(r'\{.*\}', response_text, re.DOTALL)
            if json_match:
                json_str = json_match.group()
                return json.loads(json_str)
            else:
                # If no JSON found, return raw response
                return {"raw_response": response_text, "error": "No JSON found in response"}
        except json.JSONDecodeError as e:
            print(f"❌ JSON parsing error: {e}")
            return {"raw_response": response_text, "json_error": str(e)}
    
    def map_field_to_cv_data(self, field_info: Dict) -> Tuple[str, Any]:
        """
        Map a form field to the appropriate CV data
        
        Args:
            field_info: Dictionary containing field information
            
        Returns:
            Tuple of (field_value, confidence_score)
        """
        field_label = field_info.get('label', '').lower()
        field_type = field_info.get('field_type', '')
        
        # Direct mappings
        field_mappings = {
            # Personal Information
            'first name': self.cv_data.get('firstName', ''),
            'last name': self.cv_data.get('lastName', ''),
            'email': self.cv_data.get('email', ''),
            'phone': self.cv_data.get('phone', ''),
            'address': self.cv_data.get('questions', [{}])[2].get('answer', '34 Made Up Street'),
            'street': self.cv_data.get('questions', [{}])[2].get('answer', '34 Made Up Street'),
            'city': self.cv_data.get('questions', [{}])[3].get('answer', 'Coventry'),
            'state': self.cv_data.get('questions', [{}])[4].get('answer', 'CT'),
            'zip': self.cv_data.get('postCode', '06238'),
            'postal code': self.cv_data.get('postCode', '06238'),
            'country': self.cv_data.get('country', 'United States'),
            
            # Professional Information
            'current job title': self.cv_data.get('currentJobTitle', 'Test engineer'),
            'current company': self.cv_data.get('currentCompany', 'IT & Telecoms Company'),
            'summary': self.cv_data.get('profileSummary', ''),
            'experience': str(self.cv_data.get('experience', 1)),
        }
        
        # Try exact match first
        for key, value in field_mappings.items():
            if key in field_label:
                return value, 0.9
        
        # Try partial matches
        if any(keyword in field_label for keyword in ['salary', 'wage', 'compensation']):
            return "$30,000 - $44,999", 0.8
        
        if any(keyword in field_label for keyword in ['relocate', 'willing to move']):
            return "No, I am not willing to relocate at my own expense and I am not within a commutable distance.", 0.8
        
        if any(keyword in field_label for keyword in ['visa', 'sponsorship', 'work authorization']):
            return "No", 0.8
        
        if any(keyword in field_label for keyword in ['veteran', 'military']):
            return "I am not a veteran", 0.8
        
        if any(keyword in field_label for keyword in ['race', 'ethnicity']):
            return "4-Black or African American (Not Hispanic or Latino) (United States of America)", 0.8
        
        if any(keyword in field_label for keyword in ['gender']):
            return "Female", 0.8
        
        if any(keyword in field_label for keyword in ['disability', 'disabled']):
            return "No, I do not have a disability and have not had one in the past", 0.8
        
        # Default fallback
        return "", 0.0
    
    def fill_form_field(self, field_info: Dict, value: str) -> bool:
        """
        Fill a specific form field with the given value
        
        Args:
            field_info: Dictionary containing field information
            value: Value to fill in the field
            
        Returns:
            True if successful, False otherwise
        """
        try:
            field_type = field_info.get('field_type', 'text')
            coordinates = field_info.get('coordinates', [0, 0])
            
            print(f"📝 Filling field '{field_info.get('label', '')}' with value '{value}'")
            
            # Click on the field
            self.device.click(x=coordinates[0], y=coordinates[1])
            time.sleep(0.5)
            
            # Handle different field types
            if field_type in ['text', 'email', 'phone']:
                # Clear field and type value
                self.device.press_key_combination(['cmd', 'a'])  # Select all
                time.sleep(0.2)
                self.device.type_text(value)
                
            elif field_type == 'dropdown':
                # Click dropdown and find matching option
                self.device.click(x=coordinates[0], y=coordinates[1])
                time.sleep(0.5)
                
                # Try to find matching option by typing
                if value:
                    self.device.type_text(str(value)[:3])  # Type first few characters
                    time.sleep(0.5)
                    self.device.press_key('return')
                    
            elif field_type in ['radio', 'checkbox']:
                # Simply click the option
                self.device.click(x=coordinates[0], y=coordinates[1])
                
            elif field_type == 'date':
                # Handle date fields
                if value:
                    # Clear and type date
                    self.device.press_key_combination(['cmd', 'a'])
                    time.sleep(0.2)
                    self.device.type_text(value)
            
            time.sleep(0.5)
            
            # Log the action
            self.actions_taken.append({
                "timestamp": datetime.now().isoformat(),
                "action": "fill_field",
                "field_label": field_info.get('label', ''),
                "field_type": field_type,
                "value": value,
                "coordinates": coordinates
            })
            
            return True
            
        except Exception as e:
            print(f"❌ Error filling field: {e}")
            return False
    
    def navigate_to_next_page(self, navigation_buttons: List[Dict]) -> bool:
        """
        Click the next/continue button to proceed to the next page
        
        Args:
            navigation_buttons: List of navigation button information
            
        Returns:
            True if navigation was successful, False otherwise
        """
        try:
            # Find the primary navigation button (Next, Continue, Submit)
            primary_button = None
            for button in navigation_buttons:
                button_text = button.get('text', '').lower()
                if any(keyword in button_text for keyword in ['next', 'continue', 'submit', 'proceed']):
                    if button.get('type') == 'primary' or primary_button is None:
                        primary_button = button
                        break
            
            if primary_button:
                coordinates = primary_button.get('coordinates', [0, 0])
                print(f"🔗 Clicking '{primary_button.get('text', '')}' button")
                
                # Scroll to button if needed
                self.device.scroll(
                    scroll_position=(coordinates[0], coordinates[1]),
                    num_ticks=2
                )
                time.sleep(1)
                
                # Click the button
                self.device.click(x=coordinates[0], y=coordinates[1])
                time.sleep(3)  # Wait for page to load
                
                # Log the action
                self.actions_taken.append({
                    "timestamp": datetime.now().isoformat(),
                    "action": "navigate_next",
                    "button_text": primary_button.get('text', ''),
                    "coordinates": coordinates
                })
                
                self.page_count += 1
                return True
            else:
                print("❌ No navigation button found")
                return False
                
        except Exception as e:
            print(f"❌ Error navigating to next page: {e}")
            return False
    
    def handle_file_upload(self, file_element: Dict) -> bool:
        """
        Handle CV file upload if required
        
        Args:
            file_element: Dictionary containing file upload element info
            
        Returns:
            True if upload was successful, False otherwise
        """
        try:
            if not self.cv_data.get('cvUploaded', False):
                print("⚠️  CV upload required but no CV file specified")
                return False
            
            coordinates = file_element.get('coordinates', [0, 0])
            print("📄 Handling file upload...")
            
            # Click on file upload area
            self.device.click(x=coordinates[0], y=coordinates[1])
            time.sleep(1)
            
            # For now, we'll skip actual file upload and mark as handled
            # In a real implementation, you would need to have a CV file ready
            print("⚠️  File upload simulation - would upload CV here")
            
            # Log the action
            self.actions_taken.append({
                "timestamp": datetime.now().isoformat(),
                "action": "file_upload_attempted",
                "element_type": "cv_upload",
                "coordinates": coordinates
            })
            
            return True
            
        except Exception as e:
            print(f"❌ Error handling file upload: {e}")
            return False
    
    def process_application_page(self, max_attempts: int = 3) -> Dict:
        """
        Process a single application page - analyze and fill forms
        
        Args:
            max_attempts: Maximum number of retry attempts
            
        Returns:
            Dictionary containing processing results
        """
        for attempt in range(max_attempts):
            try:
                print(f"\n🔍 Processing page (attempt {attempt + 1}/{max_attempts})...")
                
                # Take screenshot and analyze page
                screenshot_path = f"./debug_screenshots/page_{self.page_count}_attempt_{attempt}.png"
                analysis = self.analyze_page(screenshot_path)
                
                if "error" in analysis:
                    print(f"❌ Analysis error: {analysis['error']}")
                    continue
                
                page_type = analysis.get('page_type', 'unknown')
                form_fields = analysis.get('form_fields', [])
                navigation_buttons = analysis.get('navigation_buttons', [])
                special_elements = analysis.get('special_elements', [])
                
                print(f"📋 Found {len(form_fields)} form fields, {len(navigation_buttons)} navigation buttons")
                
                # Process form fields
                fields_filled = 0
                for field in form_fields:
                    self.questions_encountered.append({
                        "field_id": field.get('field_id', ''),
                        "label": field.get('label', ''),
                        "field_type": field.get('field_type', ''),
                        "required": field.get('required', False),
                        "page_number": self.page_count
                    })
                    
                    # Map field to CV data
                    value, confidence = self.map_field_to_cv_data(field)
                    
                    if value and confidence > 0.5:
                        if self.fill_form_field(field, value):
                            fields_filled += 1
                        time.sleep(0.5)
                
                print(f"✅ Successfully filled {fields_filled} fields")
                
                # Handle special elements
                for element in special_elements:
                    if element.get('type') == 'file_upload':
                        self.handle_file_upload(element)
                    elif element.get('type') == 'captcha':
                        print("⚠️  CAPTCHA detected - manual intervention may be required")
                
                # Return analysis results
                return {
                    "success": True,
                    "page_type": page_type,
                    "fields_filled": fields_filled,
                    "total_fields": len(form_fields),
                    "navigation_buttons": navigation_buttons,
                    "can_proceed": len(navigation_buttons) > 0
                }
                
            except Exception as e:
                print(f"❌ Error processing page: {e}")
                if attempt == max_attempts - 1:
                    return {
                        "success": False,
                        "error": str(e),
                        "can_proceed": False
                    }
                time.sleep(2)  # Wait before retry
        
        return {"success": False, "error": "Max attempts reached", "can_proceed": False}
    
    def run_job_application(self, url: str) -> Dict:
        """
        Main method to run the complete job application process
        
        Args:
            url: Job application URL
            
        Returns:
            Dictionary containing final results and summary
        """
        print(f"\n🚀 Starting job application automation for: {url}")
        self.current_url = url
        
        try:
            # Open browser and navigate to URL
            print("🌐 Opening browser...")
            open_chrome_selenium(self.device, url)
            time.sleep(5)
            
            # Process pages until we reach the second page or encounter an error
            max_pages = 10  # Safety limit
            
            for page_num in range(max_pages):
                print(f"\n📄 Processing page {page_num + 1}...")
                
                # Process current page
                result = self.process_application_page()
                
                if not result.get("success", False):
                    print(f"❌ Failed to process page {page_num + 1}: {result.get('error', 'Unknown error')}")
                    break
                
                # Check if we've reached the second page
                if page_num >= 1:  # We've completed the first page and moved to second
                    print(f"🎯 Successfully reached page {page_num + 1}! Stopping as required.")
                    break
                
                # Try to navigate to next page
                if result.get("can_proceed", False):
                    navigation_success = self.navigate_to_next_page(result.get("navigation_buttons", []))
                    if not navigation_success:
                        print("❌ Could not navigate to next page")
                        break
                else:
                    print("⚠️  No navigation options found")
                    break
                
                time.sleep(2)  # Brief pause between pages
            
            # Generate final summary
            summary = self._generate_summary()
            
            return {
                "success": True,
                "url": url,
                "pages_processed": self.page_count,
                "total_actions": len(self.actions_taken),
                "total_questions": len(self.questions_encountered),
                "summary": summary,
                "actions_trace": self.actions_taken,
                "questions_encountered": self.questions_encountered
            }
            
        except Exception as e:
            print(f"❌ Fatal error in job application process: {e}")
            return {
                "success": False,
                "error": str(e),
                "url": url,
                "pages_processed": self.page_count,
                "total_actions": len(self.actions_taken),
                "summary": f"Process failed with error: {e}"
            }
    
    def _generate_summary(self) -> str:
        """Generate human-readable summary of the automation process"""
        summary_parts = [
            f"Job Application Automation Summary",
            f"=====================================",
            f"URL: {self.current_url}",
            f"Candidate: {self.cv_data.get('firstName', '')} {self.cv_data.get('lastName', '')}",
            f"Email: {self.cv_data.get('email', '')}",
            f"Pages Processed: {self.page_count}",
            f"Total Actions Taken: {len(self.actions_taken)}",
            f"Total Questions Encountered: {len(self.questions_encountered)}",
            f"",
            f"Actions Performed:",
        ]
        
        for i, action in enumerate(self.actions_taken, 1):
            action_desc = f"{i}. {action['action']}: {action.get('field_label', action.get('button_text', 'N/A'))}"
            if action.get('value'):
                action_desc += f" → '{action['value']}'"
            summary_parts.append(action_desc)
        
        summary_parts.extend([
            f"",
            f"Questions Encountered:",
        ])
        
        for i, question in enumerate(self.questions_encountered, 1):
            summary_parts.append(f"{i}. [{question['field_type']}] {question['label']} {'(Required)' if question['required'] else '(Optional)'}")
        
        return "\n".join(summary_parts)


def main():
    """Main function for testing the agent"""
    # Test URLs
    test_urls = [
        "https://jobs.smartrecruiters.com/AbercrombieAndFitchCo/744000081085955-hollister-co-assistant-manager-santa-anita",
        "https://apply.appcast.io/jobs/50590620606/applyboard/apply"
    ]
    
    print("🤖 Job Application Agent - Starting...")
    
    # Initialize agent
    agent = JobApplicationAgent(
        cv_data_path="test_data.json",
        ai_provider="anthropic"  # Can be changed to "openai" or "gemini"
    )
    
    # Test with first URL
    url = test_urls[0]
    result = agent.run_job_application(url)
    
    # Print results
    print("\n" + "="*80)
    print("FINAL RESULTS")
    print("="*80)
    print(result.get("summary", "No summary available"))
    
    # Save detailed results to JSON
    output_file = f"job_application_result_{int(time.time())}.json"
    with open(output_file, 'w') as f:
        json.dump(result, f, indent=2)
    print(f"\n💾 Detailed results saved to: {output_file}")


if __name__ == "__main__":
    main()

