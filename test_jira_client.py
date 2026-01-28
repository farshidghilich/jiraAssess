#!/usr/bin/env python3
"""Test Jira client connection after fixes"""

import asyncio
from jira_client import JiraClient

async def test():
    print("Testing Jira client with fixed httpx settings...")
    try:
        client = JiraClient(require_openai=False)
        projects = await client.get_all_projects()
        
        if projects:
            print(f"✅ SUCCESS! Found {len(projects)} projects")
            for p in projects[:3]:
                print(f"  - {p['key']}: {p.get('name', 'Unknown')}")
            return True
        else:
            print(f"⚠️ Connection works but no projects found")
            return True
    except Exception as e:
        print(f"❌ Error: {type(e).__name__}: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    result = asyncio.run(test())
    if result:
        print("\n✅ Jira client is working! You can now run the web app.")
    else:
        print("\n❌ Still having issues. Check the traceback above.")
