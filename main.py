#!/usr/bin/env python3
"""
Main entry point for the Job Application Automation System

Usage:
    python main.py [URL]

If no URL is provided, it will use the default test URLs.
"""

import sys
import argparse
from pathlib import Path

from job_application_agent import JobApplicationAgent


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(description='Autonomous Job Application Agent')
    parser.add_argument('url', nargs='?', help='Job application URL to process')
    parser.add_argument('--ai-provider', choices=['anthropic', 'openai', 'gemini'], 
                       default='anthropic', help='AI provider to use')
    parser.add_argument('--cv-data', default='test_data.json', 
                       help='Path to CV data JSON file')
    
    args = parser.parse_args()
    
    # Default test URLs if none provided
    test_urls = [
        "https://jobs.smartrecruiters.com/AbercrombieAndFitchCo/744000081085955-hollister-co-assistant-manager-santa-anita",
        "https://apply.appcast.io/jobs/50590620606/applyboard/apply"
    ]
    
    url_to_process = args.url if args.url else test_urls[0]
    
    print("🤖 Job Application Agent - Starting...")
    print(f"📋 CV Data: {args.cv_data}")
    print(f"🧠 AI Provider: {args.ai_provider}")
    print(f"🔗 URL: {url_to_process}")
    print("-" * 80)
    
    # Check if CV data file exists
    if not Path(args.cv_data).exists():
        print(f"❌ Error: CV data file '{args.cv_data}' not found!")
        print("Please ensure the test_data.json file is in the same directory.")
        sys.exit(1)
    
    try:
        # Initialize and run agent
        agent = JobApplicationAgent(
            cv_data_path=args.cv_data,
            ai_provider=args.ai_provider
        )
        
        result = agent.run_job_application(url_to_process)
        
        # Print results
        print("\n" + "="*80)
        print("FINAL RESULTS")
        print("="*80)
        print(result.get("summary", "No summary available"))
        
        # Save detailed results
        output_file = f"job_application_result_{int(time.time())}.json"
        import json, time
        with open(output_file, 'w') as f:
            json.dump(result, f, indent=2)
        print(f"\n💾 Detailed results saved to: {output_file}")
        
        # Exit with appropriate code
        sys.exit(0 if result.get("success", False) else 1)
        
    except KeyboardInterrupt:
        print("\n⚠️  Process interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Fatal error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()

