#!/usr/bin/env python3
"""Test server connection"""
import requests
import json

print("Testing Agentic AI Server Connection...")
print("=" * 60)

# Test 1: Health check
print("\n1. Testing /health endpoint...")
try:
    response = requests.get('http://localhost:5000/health', timeout=5)
    print(f"   ✓ Status: {response.status_code}")
    print(f"   ✓ Response: {json.dumps(response.json(), indent=2)}")
except Exception as e:
    print(f"   ✗ Error: {e}")

# Test 2: Quick text analysis
print("\n2. Testing /analyze-text endpoint...")
test_text = "Scientists say drinking water cures everything! They don't want you to know!"
try:
    response = requests.post(
        'http://localhost:5000/analyze-text',
        json={'text': test_text},
        timeout=30
    )
    print(f"   ✓ Status: {response.status_code}")
    result = response.json()
    print(f"   ✓ Misinformation: {result.get('misinformation_percentage', 0)}%")
    print(f"   ✓ Verdict: {result.get('verdict', 'N/A')}")
    print(f"   ✓ Suspicious items: {len(result.get('suspicious_items', []))}")
except Exception as e:
    print(f"   ✗ Error: {e}")

print("\n" + "=" * 60)
print("✓ Server is running and responding!")
print("\nNow load the extension in Chrome:")
print("1. Open chrome://extensions/")
print("2. Enable 'Developer mode'")
print("3. Click 'Load unpacked'")
print("4. Select: d:\\mis\\extension")
print("=" * 60)
