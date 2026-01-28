#!/usr/bin/env python3
"""Quick test to verify Jira token works"""

import asyncio
import httpx
from config import Config

async def test_token():
    config = Config()
    
    print(f"Testing Jira connection...")
    print(f"URL: {config.JIRA_URL}")
    print(f"Token: {config.JIRA_PERSONAL_ACCESS_TOKEN[:10]}...")
    
    base_url = f"{config.JIRA_URL}/rest/api/2"
    headers = {
        'Authorization': f'Bearer {config.JIRA_PERSONAL_ACCESS_TOKEN}',
        'Content-Type': 'application/json'
    }
    
    # Try with SSL verification disabled
    try:
        async with httpx.AsyncClient(timeout=30, verify=False) as client:
            # Test basic API endpoint
            response = await client.get(
                f"{base_url}/myself",
                headers=headers
            )
            
            print(f"\nResponse Status: {response.status_code}")
            
            if response.status_code == 200:
                data = response.json()
                print(f"✅ Token is valid!")
                print(f"Logged in as: {data.get('displayName', 'Unknown')}")
                print(f"Email: {data.get('emailAddress', 'N/A')}")
                return True
            elif response.status_code == 401:
                print(f"❌ Token is invalid or expired")
                print(f"Response: {response.text[:200]}")
                return False
            else:
                print(f"⚠️ Unexpected response")
                print(f"Response: {response.text[:200]}")
                return False
                
    except httpx.ConnectError as e:
        print(f"❌ Connection Error: Cannot connect to {config.JIRA_URL}")
        print(f"Details: {e}")
        return False
    except httpx.RemoteProtocolError as e:
        print(f"❌ Protocol Error: Server disconnected")
        print(f"Details: {e}")
        print(f"\nThis could mean:")
        print(f"  - The server is down or unreachable")
        print(f"  - SSL/TLS certificate issues")
        print(f"  - The URL is incorrect")
        return False
    except Exception as e:
        print(f"❌ Error: {type(e).__name__}: {e}")
        return False

if __name__ == "__main__":
    result = asyncio.run(test_token())
    if result:
        print("\n✅ You can now run the web app!")
    else:
        print("\n❌ Please fix the connection/token issue first")
