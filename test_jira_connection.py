#!/usr/bin/env python3
"""
Simple Jira connection test
"""

import asyncio
import httpx
from config import Config

async def test():
    config = Config()
    
    print(f"Testing connection to: {config.JIRA_URL}")
    print(f"Token: {config.JIRA_PERSONAL_ACCESS_TOKEN[:20]}...")
    
    base_url = f"{config.JIRA_URL}/rest/api/2"
    headers = {
        'Authorization': f'Bearer {config.JIRA_PERSONAL_ACCESS_TOKEN}',
        'Content-Type': 'application/json'
    }
    
    # Test 1: Server info
    print("\n1. Testing server info...")
    try:
        async with httpx.AsyncClient(timeout=30) as client:
            response = await client.get(
                f"{base_url}/serverInfo",
                headers=headers
            )
            print(f"   Status: {response.status_code}")
            if response.status_code == 200:
                data = response.json()
                print(f"   Server: {data.get('serverTitle', 'Unknown')}")
                print(f"   Version: {data.get('version', 'Unknown')}")
            else:
                print(f"   Error: {response.text}")
    except Exception as e:
        import traceback
        print(f"   Exception: {e}")
        print(f"   Details: {traceback.format_exc()}")
    
    # Test 2: Current user
    print("\n2. Testing current user...")
    try:
        async with httpx.AsyncClient(timeout=30) as client:
            response = await client.get(
                f"{base_url}/myself",
                headers=headers
            )
            print(f"   Status: {response.status_code}")
            if response.status_code == 200:
                data = response.json()
                print(f"   User: {data.get('displayName', 'Unknown')}")
                print(f"   Email: {data.get('emailAddress', 'Unknown')}")
            else:
                print(f"   Error: {response.text}")
    except Exception as e:
        import traceback
        print(f"   Exception: {e}")
        print(f"   Details: {traceback.format_exc()}")
    
    # Test 3: Projects
    print("\n3. Testing projects...")
    try:
        async with httpx.AsyncClient(timeout=30) as client:
            response = await client.get(
                f"{base_url}/project",
                headers=headers
            )
            print(f"   Status: {response.status_code}")
            if response.status_code == 200:
                projects = response.json()
                print(f"   Found {len(projects)} projects")
                for p in projects[:3]:
                    print(f"     - {p['key']}: {p['name']}")
            else:
                print(f"   Error: {response.text}")
    except Exception as e:
        import traceback
        print(f"   Exception: {e}")
        print(f"   Details: {traceback.format_exc()}")

if __name__ == "__main__":
    asyncio.run(test())

