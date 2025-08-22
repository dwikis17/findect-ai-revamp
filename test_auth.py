#!/usr/bin/env python3
"""
Test script to demonstrate API token authentication.
Run this after setting up your API_TOKEN in .env
"""

import requests
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configuration
BASE_URL = "http://127.0.0.1:8000"
API_TOKEN = os.getenv("API_TOKEN")

def test_without_auth():
    """Test endpoints without authentication (should fail)"""
    print("🔒 Testing WITHOUT authentication (should fail):")
    
    try:
        response = requests.get(f"{BASE_URL}/api/v1/health")
        print(f"❌ Health endpoint: {response.status_code} - {response.text}")
    except Exception as e:
        print(f"❌ Health endpoint: Connection error - {e}")
    
    print()

def test_with_auth():
    """Test endpoints with authentication (should succeed)"""
    if not API_TOKEN:
        print("⚠️  No API_TOKEN found in .env file")
        print("   Set API_TOKEN=your_token_here in your .env file")
        return
    
    print("✅ Testing WITH authentication:")
    
    headers = {"Authorization": f"Bearer {API_TOKEN}"}
    
    try:
        response = requests.get(f"{BASE_URL}/api/v1/health", headers=headers)
        if response.status_code == 200:
            print(f"✅ Health endpoint: {response.status_code}")
            print(f"   Response: {response.json()}")
        else:
            print(f"❌ Health endpoint: {response.status_code} - {response.text}")
    except Exception as e:
        print(f"❌ Health endpoint: Connection error - {e}")
    
    print()

def test_different_auth_formats():
    """Test different authentication header formats"""
    if not API_TOKEN:
        print("⚠️  No API_TOKEN found in .env file")
        return
    
    print("🔍 Testing different authentication formats:")
    
    # Test 1: Bearer token
    headers1 = {"Authorization": f"Bearer {API_TOKEN}"}
    try:
        response = requests.get(f"{BASE_URL}/api/v1/health", headers=headers1)
        print(f"✅ Bearer format: {response.status_code}")
    except Exception as e:
        print(f"❌ Bearer format: {e}")
    
    # Test 2: Direct token
    headers2 = {"Authorization": API_TOKEN}
    try:
        response = requests.get(f"{BASE_URL}/api/v1/health", headers=headers2)
        print(f"✅ Direct token: {response.status_code}")
    except Exception as e:
        print(f"❌ Direct token: {e}")
    
    print()

def main():
    print("🚀 API Token Authentication Test")
    print("=" * 40)
    
    if not API_TOKEN:
        print("⚠️  No API_TOKEN found in .env file")
        print("   Please set API_TOKEN=your_token_here in your .env file")
        print("   Then restart this script")
        return
    
    print(f"🔑 Using API token: {API_TOKEN[:8]}...")
    print()
    
    test_without_auth()
    test_with_auth()
    test_different_auth_formats()
    
    print("✨ Test completed!")

if __name__ == "__main__":
    main()
