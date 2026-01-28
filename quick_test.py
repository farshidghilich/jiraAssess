#!/usr/bin/env python3
"""
Quick test - just check a few issues from PLT project
"""

import asyncio
from issue_quality_checker import IssueQualityChecker
from report_sender import ReportSender

async def main():
    print("Testing PLT project issues...")
    
    checker = IssueQualityChecker()
    
    # Check just a few specific issues from PLT
    test_issues = ["PLT-1", "PLT-2", "PLT-3", "PLT-4", "PLT-5"]
    
    print(f"\nChecking {len(test_issues)} issues from PLT project...")
    
    results = []
    for issue_key in test_issues:
        print(f"Checking {issue_key}...")
        try:
            result = await checker.check_issue_quality(issue_key)
            if result:
                results.append(result)
                print(f"  ✓ Quality Score: {result.quality_score:.0f}%")
        except Exception as e:
            print(f"  ✗ Error: {e}")
    
    if results:
        print(f"\n✓ Found {len(results)} issues")
        
        # Generate reports
        sender = ReportSender()
        user_reports = checker.generate_user_reports(results)
        
        # Display summary
        sender.display_summary(user_reports)
        
        # Save reports
        sender.export_to_csv(user_reports)
        sender.save_all_reports(user_reports)
    else:
        print("\n✗ No issues found")

if __name__ == "__main__":
    asyncio.run(main())

