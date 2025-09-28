#!/usr/bin/env python3
"""
Demo script to showcase the Job Application Agent
"""

import sys
import time
from pathlib import Path

def print_header():
    """Print demo header"""
    print("🤖 Job Application Agent - Demo Mode")
    print("=" * 60)
    print("This demo will show the autonomous job application process")
    print("using the provided test URLs and CV data.")
    print("=" * 60)

def show_cv_summary():
    """Display CV summary"""
    try:
        import json
        with open('test_data.json', 'r') as f:
            cv_data = json.load(f)
        
        print("\n👤 CANDIDATE INFORMATION")
        print("-" * 30)
        print(f"Name: {cv_data.get('firstName', '')} {cv_data.get('lastName', '')}")
        print(f"Email: {cv_data.get('email', '')}")
        print(f"Phone: {cv_data.get('phone', '')}")
        print(f"Current Job: {cv_data.get('currentJobTitle', '')} at {cv_data.get('currentCompany', '')}")
        print(f"Experience: {cv_data.get('experience', 0)} years")
        
        # Show some example questions
        questions = cv_data.get('questions', [])
        if questions:
            print(f"\n📋 SAMPLE PRE-ANSWERED QUESTIONS ({len(questions)} total)")
            print("-" * 40)
            for i, q in enumerate(questions[:3], 1):
                label = q.get('name', 'Unknown question')
                answer = q.get('answer', 'No answer')
                print(f"{i}. {label}")
                print(f"   → {answer}")
            if len(questions) > 3:
                print(f"   ... and {len(questions) - 3} more")
                
    except Exception as e:
        print(f"❌ Error reading CV data: {e}")

def show_test_urls():
    """Display test URLs"""
    urls = [
        "https://jobs.smartrecruiters.com/AbercrombieAndFitchCo/744000081085955-hollister-co-assistant-manager-santa-anita",
        "https://apply.appcast.io/jobs/50590620606/applyboard/apply"
    ]
    
    print("\n🎯 TARGET JOB APPLICATIONS")
    print("-" * 30)
    for i, url in enumerate(urls, 1):
        print(f"{i}. {url}")

def get_user_choice():
    """Get user's choice for demo"""
    print("\n🚀 DEMO OPTIONS")
    print("-" * 20)
    print("1. Run Basic Agent")
    print("2. Run Enhanced Agent (Recommended)")
    print("3. Show System Information")
    print("4. Exit")
    
    while True:
        try:
            choice = input("\nSelect option (1-4): ").strip()
            if choice in ['1', '2', '3', '4']:
                return int(choice)
            else:
                print("Please enter 1, 2, 3, or 4")
        except KeyboardInterrupt:
            print("\n👋 Demo cancelled by user")
            sys.exit(0)

def show_system_info():
    """Show system information"""
    import platform
    import sys
    
    print("\n💻 SYSTEM INFORMATION")
    print("-" * 25)
    print(f"OS: {platform.system()} {platform.release()}")
    print(f"Architecture: {platform.machine()}")
    print(f"Python: {sys.version.split()[0]}")
    
    # Test key imports
    print("\n📦 PACKAGE STATUS")
    print("-" * 20)
    
    packages = [
        ("pyautogui", "Browser automation"),
        ("cv2", "Computer vision"),
        ("openai", "OpenAI API"),
        ("anthropic", "Anthropic API"),
        ("google.generativeai", "Google Gemini API")
    ]
    
    for package, description in packages:
        try:
            __import__(package)
            print(f"✅ {package:<20} - {description}")
        except ImportError:
            print(f"❌ {package:<20} - {description} (NOT INSTALLED)")

def run_basic_agent():
    """Run the basic agent"""
    print("\n🤖 Running Basic Agent...")
    print("=" * 30)
    
    try:
        from job_application_agent import JobApplicationAgent
        
        # Test URLs
        test_url = "https://jobs.smartrecruiters.com/AbercrombieAndFitchCo/744000081085955-hollister-co-assistant-manager-santa-anita"
        
        print(f"Target URL: {test_url}")
        print("Initializing agent...")
        
        agent = JobApplicationAgent(
            cv_data_path="test_data.json",
            ai_provider="anthropic"
        )
        
        print("🚀 Starting job application process...")
        print("This may take several minutes...")
        print("Watch your browser window for the automation!")
        
        result = agent.run_job_application(test_url)
        
        print("\n" + "="*50)
        print("DEMO RESULTS")
        print("="*50)
        print(result.get("summary", "No summary available"))
        
    except Exception as e:
        print(f"❌ Demo failed: {e}")
        print("Make sure you've run setup.py first!")

def run_enhanced_agent():
    """Run the enhanced agent"""
    print("\n🚀 Running Enhanced Agent...")
    print("=" * 35)
    
    try:
        from enhanced_agent import EnhancedJobApplicationAgent
        
        # Test URLs
        test_url = "https://jobs.smartrecruiters.com/AbercrombieAndFitchCo/744000081085955-hollister-co-assistant-manager-santa-anita"
        
        print(f"Target URL: {test_url}")
        print("Initializing enhanced agent...")
        
        agent = EnhancedJobApplicationAgent(
            cv_data_path="test_data.json",
            ai_provider="anthropic"
        )
        
        print("🚀 Starting enhanced job application process...")
        print("This may take several minutes...")
        print("Watch your browser window for the automation!")
        print("Debug screenshots will be saved to debug_screenshots/")
        
        result = agent.run_enhanced_application(test_url)
        
        print("\n" + "="*60)
        print("ENHANCED DEMO RESULTS")
        print("="*60)
        print(result.get("summary", "No summary available"))
        
    except Exception as e:
        print(f"❌ Enhanced demo failed: {e}")
        print("Make sure you've run setup.py first!")

def main():
    """Main demo function"""
    print_header()
    show_cv_summary()
    show_test_urls()
    
    while True:
        choice = get_user_choice()
        
        if choice == 1:
            run_basic_agent()
            break
        elif choice == 2:
            run_enhanced_agent()
            break
        elif choice == 3:
            show_system_info()
            continue  # Show menu again
        elif choice == 4:
            print("\n👋 Demo cancelled by user")
            break
    
    print("\n📝 Check the results/ and debug_screenshots/ directories for output files")
    print("🎯 Demo complete!")

if __name__ == "__main__":
    main()

