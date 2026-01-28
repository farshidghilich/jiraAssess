#!/usr/bin/env python3
"""
Very simple connection test
"""

import asyncio
import httpx
from config import Config

async def test():
    config = Config()
    
    print(f"Testing connection to: {config.JIRA_URL}")
    
    base_url = f"{config.JIRA_URL}/rest/api/2"
    headers = {
        'Authorization': f'Bearer {config.JIRA_PERSONAL_ACCESS_TOKEN}',
        'Content-Type': 'application/json'
    }
    
    # Test with SSL verification disabled
    print("\nTesting with SSL verification disabled...")
    try:
        async with httpx.AsyncClient(timeout=30, verify=False) as client:
            response = await client.get(
                f"{base_url}/serverInfo",
                headers=headers
            )
            print(f"Status: {response.status_code}")
            if response.status_code == 200:
                data = response.json()
                print(f"Success! Server: {data.get('serverTitle', 'Unknown')}")
                print(f"Version: {data.get('version', 'Unknown')}")
            else:
                print(f"Error: {response.text[:200]}")
    except Exception as e:
        print(f"Exception: {type(e).__name__}: {e}")

if __name__ == "__main__":
    asyncio.run(test())

