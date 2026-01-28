#!/usr/bin/env python3
"""Detailed token and connection test"""

import asyncio
import httpx
from config import Config

async def test_connection():
    config = Config()
    
    print(f"Testing Jira connection to: {config.JIRA_URL}")
    print("=" * 60)
    
    # Test 1: Check if server is reachable
    print("\n1. Testing basic connectivity...")
    try:
        async with httpx.AsyncClient(timeout=10, verify=False) as client:
            response = await client.get(config.JIRA_URL, follow_redirects=True)
            print(f"   ✅ Server is reachable (Status: {response.status_code})")
    except Exception as e:
        print(f"   ❌ Cannot reach server: {e}")
        return False
    
    # Test 2: Try with Personal Access Token
    print("\n2. Testing with Personal Access Token...")
    if config.JIRA_PERSONAL_ACCESS_TOKEN:
        try:
            base_url = f"{config.JIRA_URL}/rest/api/2"
            headers = {
                'Authorization': f'Bearer {config.JIRA_PERSONAL_ACCESS_TOKEN}',
                'Content-Type': 'application/json'
            }
            
            async with httpx.AsyncClient(timeout=30, verify=False) as client:
                response = await client.get(
                    f"{base_url}/myself",
                    headers=headers
                )
                
                if response.status_code == 200:
                    data = response.json()
                    print(f"   ✅ PAT works! Logged in as: {data.get('displayName')}")
                    return True
                else:
                    print(f"   ❌ PAT failed (Status: {response.status_code})")
                    print(f"   Response: {response.text[:200]}")
        except Exception as e:
            print(f"   ❌ PAT test error: {e}")
    else:
        print(f"   ⚠️ No Personal Access Token found")
    
    # Test 3: Try with Basic Auth
    print("\n3. Testing with Basic Authentication...")
    if config.JIRA_USERNAME and config.JIRA_PASSWORD:
        try:
            base_url = f"{config.JIRA_URL}/rest/api/2"
            auth = (config.JIRA_USERNAME, config.JIRA_PASSWORD)
            
            async with httpx.AsyncClient(timeout=30, verify=False) as client:
                response = await client.get(
                    f"{base_url}/myself",
                    auth=auth,
                    headers={'Content-Type': 'application/json'}
                )
                
                if response.status_code == 200:
                    data = response.json()
                    print(f"   ✅ Basic Auth works! Logged in as: {data.get('displayName')}")
                    return True
                else:
                    print(f"   ❌ Basic Auth failed (Status: {response.status_code})")
                    print(f"   Response: {response.text[:200]}")
        except Exception as e:
            print(f"   ❌ Basic Auth test error: {e}")
    else:
        print(f"   ⚠️ No username/password found")
    
    print("\n" + "=" * 60)
    print("❌ All authentication methods failed")
    return False

if __name__ == "__main__":
    result = asyncio.run(test_connection())
    if result:
        print("\n✅ Connection successful! You can now run the web app.")
    else:
        print("\n❌ Please check:")
        print("   1. Is the Jira server running and accessible?")
        print("   2. Is the URL correct in .env file?")
        print("   3. Is the token valid and not expired?")
        print("   4. Are there firewall/network issues?")
