#!/usr/bin/env python3
"""Test httpx vs requests for Jira connection"""

import asyncio
import httpx
import requests
from config import Config

def test_with_requests():
    """Test with requests library (sync)"""
    config = Config()
    print("Testing with requests library...")
    
    try:
        import urllib3
        urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
        
        headers = {
            'Authorization': f'Bearer {config.JIRA_PERSONAL_ACCESS_TOKEN}',
            'Content-Type': 'application/json'
        }
        
        url = f"{config.JIRA_URL}/rest/api/2/myself"
        response = requests.get(url, headers=headers, verify=False, timeout=10)
        
        print(f"Status: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"✅ SUCCESS with requests!")
            print(f"User: {data.get('displayName')}")
            return True
        else:
            print(f"❌ Failed: {response.text[:200]}")
            return False
            
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

async def test_with_httpx():
    """Test with httpx library (async)"""
    config = Config()
    print("\nTesting with httpx library...")
    
    try:
        headers = {
            'Authorization': f'Bearer {config.JIRA_PERSONAL_ACCESS_TOKEN}',
            'Content-Type': 'application/json'
        }
        
        url = f"{config.JIRA_URL}/rest/api/2/myself"
        
        # Try with different httpx configurations
        configs = [
            {"verify": False, "http2": False},
            {"verify": False, "http2": True},
            {"verify": False, "http1": True},
        ]
        
        for i, client_config in enumerate(configs, 1):
            print(f"  Attempt {i} with config: {client_config}")
            try:
                async with httpx.AsyncClient(timeout=30, **client_config) as client:
                    response = await client.get(url, headers=headers)
                    print(f"  Status: {response.status_code}")
                    if response.status_code == 200:
                        data = response.json()
                        print(f"  ✅ SUCCESS with httpx (config: {client_config})!")
                        print(f"  User: {data.get('displayName')}")
                        return True, client_config
            except Exception as e:
                print(f"  ❌ Failed: {type(e).__name__}: {str(e)[:100]}")
        
        return False, None
        
    except Exception as e:
        print(f"❌ Error: {e}")
        return False, None

if __name__ == "__main__":
    print("=" * 60)
    requests_works = test_with_requests()
    httpx_works, best_config = asyncio.run(test_with_httpx())
    
    print("\n" + "=" * 60)
    print("RESULTS:")
    print(f"  requests library: {'✅ WORKS' if requests_works else '❌ FAILED'}")
    print(f"  httpx library: {'✅ WORKS' if httpx_works else '❌ FAILED'}")
    
    if httpx_works:
        print(f"\nBest httpx config: {best_config}")
    elif requests_works:
        print("\n⚠️ Consider switching from httpx to requests library")
