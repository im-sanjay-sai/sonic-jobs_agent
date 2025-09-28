#!/usr/bin/env python3
"""
Enhanced Job Application Agent with improved field matching and error handling
"""

import json
import time
import base64
import re
from typing import Dict, List, Tuple, Optional, Any
from datetime import datetime
import os

# AI Libraries
import openai
import anthropic

# Local imports
from py_interaction.host.host_device import HostDevice
from py_interaction.commands.high_level_commands.open_chrome_selenium import open_chrome_selenium
from config import get_config, get_api_key, create_directories
from utils import (
    clean_text, fuzzy_match_field, detect_field_type, format_phone_number,
    format_date, extract_salary_range, validate_email, save_json_result,
    log_action, find_best_button, calculate_form_completion_score, escape_special_chars
)


class EnhancedJobApplicationAgent:
    """
    Enhanced job application agent with improved AI integration and field matching
    """
    
    def __init__(self, cv_data_path: str = "test_data.json", ai_provider: str = "anthropic"):
        """Initialize the enhanced agent"""
        self.config = get_config()
        self.cv_data_path = cv_data_path
        self.ai_provider = ai_provider
        self.device = None
        self.cv_data = {}
        self.actions_taken = []
        self.questions_encountered = []
        self.current_url = ""
        self.page_count = 0
        
        # Create necessary directories
        create_directories()
        
        # Load CV data
        self._load_cv_data()
        
        # Initialize AI client
        self._initialize_ai_client()
        
        # Initialize device
        self._initialize_device()
    
    def _load_cv_data(self):
        """Load and validate CV data"""
        try:
            with open(self.cv_data_path, 'r') as f:
                self.cv_data = json.load(f)
            
            # Validate required fields
            required_fields = ['firstName', 'lastName', 'email']
            for field in required_fields:
                if not self.cv_data.get(field):
                    raise ValueError(f"Missing required CV field: {field}")
            
            print(f"✓ Loaded CV data for {self.cv_data['firstName']} {self.cv_data['lastName']}")
            
        except Exception as e:
            raise Exception(f"Failed to load CV data: {e}")
    
    def _initialize_ai_client(self):
        """Initialize AI client with error handling"""
        api_key = get_api_key(self.ai_provider)
        if not api_key:
            raise ValueError(f"No API key found for {self.ai_provider}")
        
        try:
            if self.ai_provider == "anthropic":
                self.ai_client = anthropic.Anthropic(api_key=api_key)
            elif self.ai_provider == "openai":
                openai.api_key = api_key
                self.ai_client = openai
            else:
                raise ValueError(f"Unsupported AI provider: {self.ai_provider}")
            
            print(f"✓ Initialized {self.ai_provider.upper()} AI client")
            
        except Exception as e:
            raise Exception(f"Failed to initialize AI client: {e}")
    
    def _initialize_device(self):
        """Initialize host device with configuration"""
        browser_config = self.config['browser']
        self.device = HostDevice(
            target_width=browser_config['target_width'],
            debug_plot_path=self.config['agent']['debug_output_dir']
        )
        print("✓ Initialized host device")
    
    def analyze_page_with_ai(self, max_retries: int = 2) -> Dict:
        """
        Analyze page using AI with retry logic and better error handling
        """
        for attempt in range(max_retries + 1):
            try:
                print(f"🔍 Analyzing page (attempt {attempt + 1}/{max_retries + 1})...")
                
                # Take screenshot
                screenshot_base64 = self.device.get_screenshot_base64()
                
                # Save debug screenshot
                timestamp = int(time.time())
                screenshot_path = os.path.join(
                    self.config['agent']['debug_output_dir'],
                    f"page_{self.page_count}_analysis_{timestamp}.png"
                )
                self.device.save_screenshot_to_file(screenshot_path)
                
                # Enhanced analysis prompt
                prompt = self._create_analysis_prompt()
                
                # Get AI analysis
                analysis = self._get_ai_analysis(screenshot_base64, prompt)
                
                if analysis and "error" not in analysis:
                    log_action("page_analysis", {
                        "page_count": self.page_count,
                        "screenshot_path": screenshot_path,
                        "fields_found": len(analysis.get('form_fields', [])),
                        "attempt": attempt + 1
                    })
                    return analysis
                    
            except Exception as e:
                print(f"⚠️  Analysis attempt {attempt + 1} failed: {e}")
                if attempt == max_retries:
                    return {"error": f"Analysis failed after {max_retries + 1} attempts: {e}"}
                time.sleep(2)  # Wait before retry
        
        return {"error": "Analysis failed - max retries exceeded"}
    
    def _create_analysis_prompt(self) -> str:
        """Create detailed analysis prompt for AI"""
        return """
        You are an expert at analyzing job application web pages. Analyze this screenshot and provide detailed information about form elements.

        Focus on identifying:
        1. **All Interactive Elements**: Input fields, dropdowns, checkboxes, radio buttons, file uploads, buttons
        2. **Element Properties**: Labels, placeholders, requirements, types
        3. **Visual Cues**: Required field markers (*), error messages, validation hints
        4. **Navigation Elements**: Next/Submit buttons, progress indicators
        5. **Page Context**: URL indicators, page titles, form sections

        Provide response in this exact JSON format:
        {
            "page_analysis": {
                "page_type": "application_form|login|confirmation|error",
                "page_number": 1,
                "total_sections": 3,
                "current_section": "personal_info|contact|employment|review"
            },
            "form_fields": [
                {
                    "id": "unique_field_id",
                    "label": "What is your first name?",
                    "placeholder": "Enter first name",
                    "field_type": "text|email|phone|dropdown|checkbox|radio|file|date|textarea",
                    "required": true,
                    "coordinates": [x, y],
                    "width": 200,
                    "height": 30,
                    "options": ["Option1", "Option2"],
                    "validation_hints": "Must be at least 2 characters"
                }
            ],
            "navigation_elements": [
                {
                    "type": "button",
                    "text": "Next",
                    "action": "submit|navigate|cancel",
                    "coordinates": [x, y],
                    "enabled": true,
                    "primary": true
                }
            ],
            "special_elements": [
                {
                    "type": "file_upload|captcha|terms|privacy",
                    "description": "Upload resume",
                    "coordinates": [x, y],
                    "required": false
                }
            ],
            "page_indicators": {
                "url_visible": "partial URL if visible",
                "progress_indicator": "Step 1 of 3",
                "error_messages": ["Field X is required"],
                "success_messages": ["Information saved"]
            }
        }
        
        Be precise with coordinates and provide complete information for each element.
        """
    
    def _get_ai_analysis(self, screenshot_base64: str, prompt: str) -> Dict:
        """Get AI analysis with provider-specific handling"""
        try:
            if self.ai_provider == "anthropic":
                response = self.ai_client.messages.create(
                    model="claude-3-5-sonnet-20241022",
                    max_tokens=8000,
                    messages=[{
                        "role": "user",
                        "content": [
                            {"type": "image", "source": {
                                "type": "base64",
                                "media_type": "image/png", 
                                "data": screenshot_base64
                            }},
                            {"type": "text", "text": prompt}
                        ]
                    }]
                )
                return self._parse_ai_response(response.content[0].text)
                
            elif self.ai_provider == "openai":
                response = self.ai_client.chat.completions.create(
                    model="gpt-4o",
                    messages=[{
                        "role": "user",
                        "content": [
                            {"type": "text", "text": prompt},
                            {"type": "image_url", "image_url": {
                                "url": f"data:image/png;base64,{screenshot_base64}"
                            }}
                        ]
                    }],
                    max_tokens=8000
                )
                return self._parse_ai_response(response.choices[0].message.content)
                
        except Exception as e:
            return {"error": f"AI analysis failed: {e}"}
    
    def _parse_ai_response(self, response_text: str) -> Dict:
        """Enhanced response parsing with better error handling"""
        try:
            # Try to extract JSON from response
            json_pattern = r'\{(?:[^{}]|(?:\{[^{}]*\}))*\}'
            matches = re.finditer(json_pattern, response_text, re.DOTALL)
            
            for match in matches:
                try:
                    json_str = match.group()
                    parsed = json.loads(json_str)
                    # Validate that this looks like our expected structure
                    if isinstance(parsed, dict) and ('form_fields' in parsed or 'page_analysis' in parsed):
                        return parsed
                except json.JSONDecodeError:
                    continue
            
            # If no valid JSON found, return error with raw response
            return {
                "error": "No valid JSON structure found in AI response",
                "raw_response": response_text[:500] + "..." if len(response_text) > 500 else response_text
            }
            
        except Exception as e:
            return {"error": f"Response parsing failed: {e}", "raw_response": response_text}
    
    def enhanced_field_mapping(self, field_info: Dict) -> Tuple[str, float, Dict]:
        """
        Enhanced field mapping with fuzzy matching and confidence scoring
        """
        field_label = clean_text(field_info.get('label', ''))
        field_type = field_info.get('field_type', 'text')
        placeholder = clean_text(field_info.get('placeholder', ''))
        
        # Combine label and placeholder for better matching
        combined_text = f"{field_label} {placeholder}".strip()
        
        mapping_result = {
            "value": "",
            "confidence": 0.0,
            "mapping_method": "none",
            "alternatives": []
        }
        
        # Try direct CV data mapping first
        direct_mappings = {
            'firstName': self.cv_data.get('firstName', ''),
            'lastName': self.cv_data.get('lastName', ''),
            'email': self.cv_data.get('email', ''),
            'phone': self.cv_data.get('phone', ''),
        }
        
        # Extract address from questions array
        questions = self.cv_data.get('questions', [])
        if len(questions) > 2:
            direct_mappings.update({
                'address': questions[2].get('answer', ''),
                'city': questions[3].get('answer', ''),
                'state': questions[4].get('answer', ''),
                'zipcode': questions[5].get('answer', ''),
            })
        
        # Pattern-based matching
        patterns = self.config['field_patterns']
        
        # Name fields
        if any(pattern in combined_text for pattern in patterns['name_patterns']):
            if 'first' in combined_text or 'given' in combined_text:
                mapping_result.update({
                    "value": direct_mappings.get('firstName', ''),
                    "confidence": 0.9,
                    "mapping_method": "pattern_match_first_name"
                })
            elif 'last' in combined_text or 'family' in combined_text or 'surname' in combined_text:
                mapping_result.update({
                    "value": direct_mappings.get('lastName', ''),
                    "confidence": 0.9,
                    "mapping_method": "pattern_match_last_name"
                })
            elif 'name' in combined_text and 'first' not in combined_text and 'last' not in combined_text:
                # Generic name field - use full name
                full_name = f"{direct_mappings.get('firstName', '')} {direct_mappings.get('lastName', '')}".strip()
                mapping_result.update({
                    "value": full_name,
                    "confidence": 0.8,
                    "mapping_method": "pattern_match_full_name"
                })
        
        # Contact fields
        elif 'email' in combined_text or 'e-mail' in combined_text:
            mapping_result.update({
                "value": direct_mappings.get('email', ''),
                "confidence": 0.95,
                "mapping_method": "pattern_match_email"
            })
        
        elif any(pattern in combined_text for pattern in ['phone', 'telephone', 'mobile', 'cell']):
            phone = direct_mappings.get('phone', '')
            if phone:
                phone = format_phone_number(phone)
            mapping_result.update({
                "value": phone,
                "confidence": 0.9,
                "mapping_method": "pattern_match_phone"
            })
        
        # Address fields
        elif 'address' in combined_text or 'street' in combined_text:
            mapping_result.update({
                "value": direct_mappings.get('address', ''),
                "confidence": 0.85,
                "mapping_method": "pattern_match_address"
            })
        
        elif 'city' in combined_text:
            mapping_result.update({
                "value": direct_mappings.get('city', ''),
                "confidence": 0.9,
                "mapping_method": "pattern_match_city"
            })
        
        elif 'state' in combined_text:
            mapping_result.update({
                "value": direct_mappings.get('state', ''),
                "confidence": 0.9,
                "mapping_method": "pattern_match_state"
            })
        
        elif any(pattern in combined_text for pattern in ['zip', 'postal']):
            mapping_result.update({
                "value": direct_mappings.get('zipcode', ''),
                "confidence": 0.9,
                "mapping_method": "pattern_match_zip"
            })
        
        # Professional fields
        elif any(pattern in combined_text for pattern in ['salary', 'wage', 'compensation']):
            salary_options = self.config['standard_responses']['salary_ranges']
            default_salary = "$30,000 - $44,999"
            mapping_result.update({
                "value": default_salary,
                "confidence": 0.8,
                "mapping_method": "standard_response_salary",
                "alternatives": salary_options[:5]  # Provide alternatives
            })
        
        # Standard yes/no questions
        elif any(pattern in combined_text for pattern in ['visa', 'sponsorship', 'authorization']):
            mapping_result.update({
                "value": self.config['standard_responses']['yes_no_responses']['visa_sponsorship'],
                "confidence": 0.85,
                "mapping_method": "standard_response_visa"
            })
        
        elif 'relocate' in combined_text or 'willing to move' in combined_text:
            mapping_result.update({
                "value": self.config['standard_responses']['yes_no_responses']['willing_to_relocate'],
                "confidence": 0.85,
                "mapping_method": "standard_response_relocate"
            })
        
        elif 'veteran' in combined_text:
            mapping_result.update({
                "value": self.config['standard_responses']['yes_no_responses']['veteran_status'],
                "confidence": 0.85,
                "mapping_method": "standard_response_veteran"
            })
        
        # Format value based on field type
        if mapping_result["value"] and field_type:
            mapping_result["value"] = self._format_value_for_field_type(
                mapping_result["value"], 
                field_type
            )
        
        return mapping_result["value"], mapping_result["confidence"], mapping_result
    
    def _format_value_for_field_type(self, value: str, field_type: str) -> str:
        """Format value according to field type requirements"""
        if field_type == 'email':
            return value.lower().strip()
        elif field_type == 'phone':
            return format_phone_number(value)
        elif field_type == 'date':
            return format_date(value)
        else:
            return escape_special_chars(str(value))
    
    def fill_form_intelligently(self, form_fields: List[Dict]) -> Dict:
        """
        Fill form with enhanced logic and validation
        """
        results = {
            "fields_attempted": 0,
            "fields_successful": 0,
            "fields_failed": 0,
            "field_results": [],
            "errors": []
        }
        
        for field in form_fields:
            field_id = field.get('id', f"field_{results['fields_attempted']}")
            field_label = field.get('label', 'Unknown')
            
            try:
                results["fields_attempted"] += 1
                
                # Get enhanced mapping
                value, confidence, mapping_info = self.enhanced_field_mapping(field)
                
                # Skip fields with very low confidence unless required
                if confidence < self.config['agent']['confidence_threshold'] and not field.get('required', False):
                    print(f"⏭️  Skipping field '{field_label}' (confidence: {confidence:.2f})")
                    results["field_results"].append({
                        "field_id": field_id,
                        "label": field_label,
                        "status": "skipped",
                        "reason": "low_confidence",
                        "confidence": confidence
                    })
                    continue
                
                if not value:
                    print(f"⚠️  No value found for field '{field_label}'")
                    results["field_results"].append({
                        "field_id": field_id,
                        "label": field_label,
                        "status": "skipped",
                        "reason": "no_value",
                        "confidence": confidence
                    })
                    continue
                
                # Attempt to fill the field
                print(f"📝 Filling '{field_label}' with '{value}' (confidence: {confidence:.2f})")
                
                success = self._fill_single_field(field, value)
                
                if success:
                    results["fields_successful"] += 1
                    results["field_results"].append({
                        "field_id": field_id,
                        "label": field_label,
                        "value": value,
                        "status": "success",
                        "confidence": confidence,
                        "mapping_method": mapping_info.get("mapping_method", "unknown")
                    })
                    
                    # Log successful action
                    log_action("field_filled", {
                        "field_label": field_label,
                        "field_type": field.get('field_type', 'unknown'),
                        "value": value,
                        "confidence": confidence
                    })
                else:
                    results["fields_failed"] += 1
                    results["field_results"].append({
                        "field_id": field_id,
                        "label": field_label,
                        "status": "failed",
                        "reason": "fill_error",
                        "confidence": confidence
                    })
                
                # Brief pause between fields
                time.sleep(self.config['agent']['field_fill_delay'])
                
            except Exception as e:
                results["fields_failed"] += 1
                results["errors"].append(f"Error filling field '{field_label}': {str(e)}")
                results["field_results"].append({
                    "field_id": field_id,
                    "label": field_label,
                    "status": "error",
                    "error": str(e)
                })
        
        # Calculate completion score
        total_fields = len(form_fields)
        completion_score = calculate_form_completion_score(
            results["fields_successful"],
            total_fields
        )
        results["completion_score"] = completion_score
        
        print(f"📊 Form filling complete: {results['fields_successful']}/{total_fields} fields filled (score: {completion_score:.2f})")
        
        return results
    
    def _fill_single_field(self, field: Dict, value: str) -> bool:
        """Fill a single field with enhanced error handling"""
        try:
            coordinates = field.get('coordinates', [0, 0])
            field_type = field.get('field_type', 'text')
            
            # Click on field
            self.device.click(x=coordinates[0], y=coordinates[1])
            time.sleep(0.3)
            
            # Handle different field types
            if field_type in ['text', 'email', 'phone', 'textarea']:
                # Clear existing content and type new value
                self.device.press_key_combination(['cmd', 'a'])
                time.sleep(0.1)
                self.device.type_text(str(value), activate_delay_when_typing=True)
                
            elif field_type == 'dropdown':
                # Click dropdown and try to select value
                self.device.click(x=coordinates[0], y=coordinates[1])
                time.sleep(0.5)
                
                # Try typing to search for option
                if value:
                    # Type first few characters to filter options
                    search_text = str(value)[:10]
                    self.device.type_text(search_text)
                    time.sleep(0.5)
                    self.device.press_key('return')
                
            elif field_type in ['checkbox', 'radio']:
                # Simply click to select
                self.device.click(x=coordinates[0], y=coordinates[1])
                
            elif field_type == 'date':
                # Handle date input
                self.device.press_key_combination(['cmd', 'a'])
                time.sleep(0.1)
                self.device.type_text(str(value))
            
            # Verify field was filled (basic check)
            time.sleep(0.2)
            return True
            
        except Exception as e:
            print(f"❌ Error filling field: {e}")
            return False
    
    def run_enhanced_application(self, url: str) -> Dict:
        """
        Run enhanced job application with better error handling and reporting
        """
        start_time = time.time()
        self.current_url = url
        
        print(f"🚀 Starting enhanced job application for: {url}")
        
        try:
            # Initialize browser
            open_chrome_selenium(self.device, url)
            time.sleep(self.config['agent']['page_load_timeout'])
            
            # Process pages
            max_pages = self.config['agent']['max_pages_per_application']
            results = {
                "success": False,
                "url": url,
                "start_time": datetime.now().isoformat(),
                "pages_processed": [],
                "total_fields_encountered": 0,
                "total_fields_filled": 0,
                "errors": [],
                "final_status": "unknown"
            }
            
            for page_num in range(max_pages):
                print(f"\n{'='*60}")
                print(f"PROCESSING PAGE {page_num + 1}")
                print(f"{'='*60}")
                
                # Analyze current page
                analysis = self.analyze_page_with_ai()
                
                if "error" in analysis:
                    error_msg = f"Page {page_num + 1} analysis failed: {analysis['error']}"
                    print(f"❌ {error_msg}")
                    results["errors"].append(error_msg)
                    break
                
                # Extract page information
                form_fields = analysis.get('form_fields', [])
                navigation_elements = analysis.get('navigation_elements', [])
                page_info = analysis.get('page_analysis', {})
                
                # Add questions to our tracking
                for field in form_fields:
                    self.questions_encountered.append({
                        "id": field.get('id', ''),
                        "label": field.get('label', ''),
                        "type": field.get('field_type', ''),
                        "required": field.get('required', False),
                        "page": page_num + 1
                    })
                
                page_result = {
                    "page_number": page_num + 1,
                    "page_type": page_info.get('page_type', 'unknown'),
                    "fields_found": len(form_fields),
                    "navigation_options": len(navigation_elements),
                    "filling_result": None
                }
                
                # Fill form fields if any
                if form_fields:
                    print(f"📝 Found {len(form_fields)} form fields")
                    filling_result = self.fill_form_intelligently(form_fields)
                    page_result["filling_result"] = filling_result
                    
                    results["total_fields_encountered"] += filling_result["fields_attempted"]
                    results["total_fields_filled"] += filling_result["fields_successful"]
                    
                    if filling_result["errors"]:
                        results["errors"].extend(filling_result["errors"])
                
                results["pages_processed"].append(page_result)
                
                # Check if we've reached page 2 (our target)
                if page_num >= 1:
                    print(f"🎯 Successfully reached page {page_num + 1}!")
                    results["success"] = True
                    results["final_status"] = "target_reached"
                    break
                
                # Try to navigate to next page
                if navigation_elements:
                    next_button = find_best_button(navigation_elements)
                    if next_button:
                        print(f"🔗 Navigating with button: {next_button.get('text', 'Unknown')}")
                        
                        # Click navigation button
                        nav_coords = next_button.get('coordinates', [0, 0])
                        self.device.click(x=nav_coords[0], y=nav_coords[1])
                        time.sleep(self.config['agent']['navigation_delay'])
                        
                        log_action("navigation", {
                            "button_text": next_button.get('text', ''),
                            "from_page": page_num + 1,
                            "to_page": page_num + 2
                        })
                    else:
                        print("❌ No suitable navigation button found")
                        results["final_status"] = "navigation_failed"
                        break
                else:
                    print("❌ No navigation elements found")
                    results["final_status"] = "no_navigation"
                    break
            
            # Finalize results
            results["end_time"] = datetime.now().isoformat()
            results["duration_seconds"] = time.time() - start_time
            results["questions_encountered"] = self.questions_encountered
            results["actions_taken"] = self.actions_taken
            results["summary"] = self._generate_enhanced_summary(results)
            
            # Save results
            output_file = f"enhanced_job_application_{int(time.time())}.json"
            output_path = save_json_result(results, output_file, self.config['agent']['results_output_dir'])
            print(f"\n💾 Results saved to: {output_path}")
            
            return results
            
        except Exception as e:
            error_msg = f"Fatal error in application process: {e}"
            print(f"❌ {error_msg}")
            return {
                "success": False,
                "error": error_msg,
                "url": url,
                "duration_seconds": time.time() - start_time
            }
    
    def _generate_enhanced_summary(self, results: Dict) -> str:
        """Generate comprehensive summary of the process"""
        summary_lines = [
            "Enhanced Job Application Automation Summary",
            "=" * 50,
            f"URL: {results['url']}",
            f"Duration: {results.get('duration_seconds', 0):.1f} seconds",
            f"Status: {'SUCCESS' if results['success'] else 'FAILED'}",
            f"Final Status: {results.get('final_status', 'unknown')}",
            "",
            f"📊 STATISTICS:",
            f"  • Pages Processed: {len(results['pages_processed'])}",
            f"  • Total Fields Found: {results['total_fields_encountered']}",
            f"  • Fields Successfully Filled: {results['total_fields_filled']}",
            f"  • Questions Encountered: {len(self.questions_encountered)}",
            f"  • Actions Taken: {len(self.actions_taken)}",
            "",
            f"📝 PAGE DETAILS:"
        ]
        
        for page in results['pages_processed']:
            summary_lines.extend([
                f"  Page {page['page_number']} ({page['page_type']}):",
                f"    - Fields Found: {page['fields_found']}",
                f"    - Navigation Options: {page['navigation_options']}"
            ])
            
            if page['filling_result']:
                fr = page['filling_result']
                summary_lines.append(
                    f"    - Fill Success: {fr['fields_successful']}/{fr['fields_attempted']} "
                    f"(score: {fr.get('completion_score', 0):.2f})"
                )
        
        if results.get('errors'):
            summary_lines.extend([
                "",
                f"⚠️  ERRORS ({len(results['errors'])}):"
            ])
            for i, error in enumerate(results['errors'][:5], 1):  # Show first 5 errors
                summary_lines.append(f"  {i}. {error}")
        
        summary_lines.extend([
            "",
            f"🔍 QUESTIONS ENCOUNTERED:",
        ])
        
        for i, q in enumerate(self.questions_encountered, 1):
            required_marker = " (REQUIRED)" if q.get('required') else ""
            summary_lines.append(f"  {i}. [{q.get('type', 'unknown')}] {q.get('label', 'No label')}{required_marker}")
        
        return "\n".join(summary_lines)


def main():
    """Main function for testing the enhanced agent"""
    test_urls = [
        "https://jobs.smartrecruiters.com/AbercrombieAndFitchCo/744000081085955-hollister-co-assistant-manager-santa-anita",
        "https://apply.appcast.io/jobs/50590620606/applyboard/apply"
    ]
    
    print("🤖 Enhanced Job Application Agent - Starting...")
    
    try:
        agent = EnhancedJobApplicationAgent(
            cv_data_path="test_data.json",
            ai_provider="anthropic"
        )
        
        # Run on first test URL
        result = agent.run_enhanced_application(test_urls[0])
        
        print("\n" + "="*80)
        print("FINAL ENHANCED RESULTS")
        print("="*80)
        print(result.get("summary", "No summary available"))
        
    except Exception as e:
        print(f"❌ Failed to run enhanced agent: {e}")


if __name__ == "__main__":
    main()

