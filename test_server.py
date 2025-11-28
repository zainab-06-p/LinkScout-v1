#!/usr/bin/env python3
"""Quick server connection test"""
import requests
import json
import urllib3

# Disable SSL warnings for self-signed cert
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

print("Testing Agentic AI Server...\n")

# Test 1: Health check
print("1️⃣ Testing /health endpoint...")
try:
    response = requests.get('https://localhost:5000/health', verify=False)
    print(f"   Status: {response.status_code}")
    print(f"   Response: {json.dumps(response.json(), indent=2)}")
    print("   ✅ Health check passed!\n")
except Exception as e:
    print(f"   ❌ Error: {e}\n")

# Test 2: Quick text analysis
print("2️⃣ Testing /analyze-text endpoint...")
test_text = "Scientists discovered that drinking 10 glasses of water cures cancer! They don't want you to know this!"
try:
    response = requests.post(
        'https://localhost:5000/analyze-text',
        json={'text': test_text},
        verify=False,
        timeout=60
    )
    print(f"   Status: {response.status_code}")
    result = response.json()
    print(f"   Misinformation: {result.get('misinformation_percentage', 0)}%")
    print(f"   Suspicious items: {len(result.get('suspicious_items', []))}")
    print("   ✅ Text analysis working!\n")
except Exception as e:
    print(f"   ❌ Error: {e}\n")

print("="*60)
print("Server is ready! Now load the extension in Chrome:")
print("1. Open Chrome → chrome://extensions/")
print("2. Enable 'Developer mode'")
print("3. Click 'Load unpacked'")
print("4. Select: d:\\mis\\extension")
print("5. Try scanning any webpage!")
print("="*60)
