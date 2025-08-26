#!/usr/bin/env python3
"""
Test script to diagnose BrightData API configuration issues
"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..'))

import requests
from dotenv import load_dotenv

load_dotenv()

def test_api_key():
    """Test if API key is properly loaded"""
    api_key = os.getenv("BRIGHTDATA_API_KEY")
    print(f"API Key loaded: {'Yes' if api_key else 'No'}")
    if api_key:
        print(f"API Key length: {len(api_key)}")
        print(f"API Key starts with: {api_key[:10]}...")
    return api_key

def test_serp_api_different_zones():
    """Test SERP API with different zone configurations"""
    api_key = test_api_key()
    if not api_key:
        print("❌ No API key found")
        return
    
    # Test different zone configurations
    zones_to_test = [
        "ai_agent2",
        "serp_api1", 
        "datacenter_shared1",
        "residential_shared1"
    ]
    
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }
    
    for zone in zones_to_test:
        print(f"\n🧪 Testing zone: {zone}")
        
        payload = {
            "zone": zone,
            "url": "https://www.google.com/search?q=test&brd_json=1",
            "format": "raw"
        }
        
        try:
            response = requests.post(
                "https://api.brightdata.com/request", 
                headers=headers, 
                json=payload,
                timeout=30
            )
            
            print(f"Status Code: {response.status_code}")
            if response.status_code == 200:
                print("✅ Success!")
                data = response.json()
                print(f"Response keys: {list(data.keys()) if isinstance(data, dict) else 'Not a dict'}")
                return zone  # Return successful zone
            else:
                print(f"❌ Failed: {response.text[:200]}")
                
        except Exception as e:
            print(f"❌ Error: {e}")
    
    return None

def test_reddit_api():
    """Test Reddit API configuration"""
    api_key = test_api_key()
    if not api_key:
        return
        
    print(f"\n🧪 Testing Reddit API")
    
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }
    
    # Test dataset trigger
    params = {
        "dataset_id": "gd_lvz8ah06191smkebj4",
        "include_errors": "true",
        "type": "discover_new",
        "discover_by": "keyword"
    }
    
    data = [{
        "keyword": "test",
        "date": "All time",
        "sort_by": "Hot",
        "num_of_posts": 5,
    }]
    
    try:
        response = requests.post(
            "https://api.brightdata.com/datasets/v3/trigger",
            headers=headers,
            params=params,
            json=data,
            timeout=30
        )
        
        print(f"Status Code: {response.status_code}")
        if response.status_code == 200:
            print("✅ Reddit API trigger successful!")
            result = response.json()
            print(f"Response: {result}")
        else:
            print(f"❌ Reddit API failed: {response.text[:200]}")
            
    except Exception as e:
        print(f"❌ Reddit API error: {e}")

if __name__ == "__main__":
    print("🔧 BrightData API Configuration Test")
    print("=" * 50)
    
    # Test SERP API
    working_zone = test_serp_api_different_zones()
    
    # Test Reddit API
    test_reddit_api()
    
    print("\n" + "=" * 50)
    if working_zone:
        print(f"✅ Recommended zone for SERP: {working_zone}")
    else:
        print("❌ No working SERP zone found - check API configuration")