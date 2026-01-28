#!/usr/bin/env python3
"""
Final verification that everything is working
"""

import asyncio
import requests
from config import Config
from jira_client import JiraClient

def test_basic_auth():
    """Test that basic authentication works with requests"""
    print("1. Testing Basic Authentication with requests...")
    config = Config()
    
    try:
        response = requests.get(
            f"{config.JIRA_URL}/rest/api/2/myself",
            auth=(config.JIRA_USERNAME, config.JIRA_PASSWORD),
            verify=False,
            timeout=10
        )
        
        if response.status_code == 200:
            data = response.json()
            print(f"   ✅ Authenticated as: {data.get('displayName')}")
            print(f"   ✅ Email: {data.get('emailAddress')}")
            return True
        else:
            print(f"   ❌ Auth failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"   ❌ Error: {e}")
        return False

async def test_jira_client():
    """Test that JiraClient works"""
    print("\n2. Testing Jira Client...")
    
    try:
        client = JiraClient(require_openai=False)
        projects = await client.get_all_projects()
        
        if projects:
            print(f"   ✅ Found {len(projects)} projects")
            print(f"   ✅ Projects: {', '.join([p['key'] for p in projects[:5]])}")
            return True
        else:
            print(f"   ⚠️ No projects found")
            return False
    except Exception as e:
        print(f"   ❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    print("=" * 60)
    print("Final Verification of Jira App Fixes")
    print("=" * 60)
    
    # Test 1: Basic auth
    result1 = test_basic_auth()
    
    # Test 2: Jira Client
    result2 = asyncio.run(test_jira_client())
    
    # Summary
    print("\n" + "=" * 60)
    if result1 and result2:
        print("✅ ALL TESTS PASSED!")
        print("\nYour app is now fixed and ready to use:")
        print("  • Run: python web_app.py")
        print("  • Open: http://localhost:5000")
    else:
        print("❌ Some tests failed. Check the errors above.")
    print("=" * 60)

if __name__ == "__main__":
    main()
