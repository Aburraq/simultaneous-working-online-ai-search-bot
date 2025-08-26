#!/usr/bin/env python3
"""
Test script to find available zones in BrightData account
"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..'))

import requests
from dotenv import load_dotenv

load_dotenv()

def get_available_zones():
    """Get available zones from BrightData account"""
    api_key = os.getenv("BRIGHTDATA_API_KEY")
    if not api_key:
        print("❌ No API key found")
        return
    
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }
    
    # Try to get account info or zones
    endpoints_to_try = [
        "https://api.brightdata.com/zone",
        "https://api.brightdata.com/zones", 
        "https://api.brightdata.com/account/zones",
        "https://api.brightdata.com/v1/zones"
    ]
    
    for endpoint in endpoints_to_try:
        print(f"\n🧪 Trying endpoint: {endpoint}")
        try:
            response = requests.get(endpoint, headers=headers, timeout=30)
            print(f"Status Code: {response.status_code}")
            
            if response.status_code == 200:
                data = response.json()
                print(f"✅ Success! Response: {data}")
                return data
            else:
                print(f"❌ Failed: {response.text[:200]}")
                
        except Exception as e:
            print(f"❌ Error: {e}")
    
    return None

def test_simple_request():
    """Test a simple request without zone to see error message"""
    api_key = os.getenv("BRIGHTDATA_API_KEY")
    if not api_key:
        return
    
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }
    
    # Try request without zone
    payload = {
        "url": "https://www.google.com/search?q=test",
        "format": "raw"
    }
    
    print(f"\n🧪 Testing request without zone")
    try:
        response = requests.post(
            "https://api.brightdata.com/request", 
            headers=headers, 
            json=payload,
            timeout=30
        )
        
        print(f"Status Code: {response.status_code}")
        print(f"Response: {response.text}")
        
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    print("🔧 BrightData Zone Discovery")
    print("=" * 50)
    
    # Try to get available zones
    zones = get_available_zones()
    
    # Test simple request to see error details
    test_simple_request()