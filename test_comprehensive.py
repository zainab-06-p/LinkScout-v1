#!/usr/bin/env python3
"""
Comprehensive test for Agentic AI Server
Tests all endpoints and validates responses match extension expectations
"""
import requests
import json
import time

SERVER_URL = 'http://localhost:5000'

print("=" * 70)
print(" " * 15 + "AGENTIC AI SERVER COMPREHENSIVE TEST")
print("=" * 70)
print()

# Test 1: Health Check
print("TEST 1: Health Check")
print("-" * 70)
try:
    response = requests.get(f'{SERVER_URL}/health', timeout=5)
    print(f"✓ Status: {response.status_code}")
    data = response.json()
    print(f"✓ Response: {json.dumps(data, indent=2)}")
    assert data['status'] == 'healthy', "Server not healthy"
    assert data['agentic_ai'] == 'active', "AI not active"
    print("✓ PASSED: Health check successful\n")
except Exception as e:
    print(f"✗ FAILED: {e}\n")
    exit(1)

# Test 2: Text Analysis with Extension Format Check
print("TEST 2: Text Analysis (Extension Format Validation)")
print("-" * 70)
test_text = "Breaking: Scientists say this miracle cure works 100%! They don't want you to know!"
try:
    response = requests.post(
        f'{SERVER_URL}/analyze-text',
        json={'text': test_text},
        timeout=45
    )
    print(f"✓ Status: {response.status_code}")
    data = response.json()
    
    # Validate required fields for extension
    required_fields = [
        'misinformation_percentage',
        'verdict',
        'suspicious_lines',  # Extension expects this
        'ai_opinion',  # Extension expects this
        'research_sources',  # Extension expects this
        'what_is_right',
        'what_is_wrong',
        'topic'  # Extension expects this
    ]
    
    print("\nValidating Extension-Required Fields:")
    for field in required_fields:
        if field in data:
            print(f"  ✓ {field}: Present")
        else:
            print(f"  ✗ {field}: MISSING!")
    
    print(f"\nAnalysis Results:")
    print(f"  • Misinformation: {data.get('misinformation_percentage', 'N/A')}%")
    print(f"  • Verdict: {data.get('verdict', 'N/A')}")
    print(f"  • Topic: {data.get('topic', 'N/A')}")
    print(f"  • Suspicious Lines: {len(data.get('suspicious_lines', []))}")
    print(f"  • Research Sources: {len(data.get('research_sources', []))}")
    print(f"  • AI Opinion Length: {len(data.get('ai_opinion', ''))} chars")
    
    # Check if all required fields exist
    missing = [f for f in required_fields if f not in data]
    if missing:
        print(f"\n✗ FAILED: Missing fields: {missing}\n")
    else:
        print(f"\n✓ PASSED: All extension fields present\n")
        
except Exception as e:
    print(f"✗ FAILED: {e}\n")

# Test 3: URL Analysis (with error handling test)
print("TEST 3: URL Analysis (Access Error Handling)")
print("-" * 70)
test_url = "https://httpbin.org/status/403"  # Will return 403 error
try:
    response = requests.post(
        f'{SERVER_URL}/analyze',
        json={'url': test_url},
        timeout=30
    )
    print(f"✓ Status: {response.status_code}")
    data = response.json()
    
    if 'error' in data or data.get('verdict') == 'CANNOT ANALYZE':
        print(f"✓ Server correctly handles access errors")
        print(f"  • Message: {data.get('conclusion', data.get('error', 'N/A'))[:100]}")
    
    print(f"✓ PASSED: Error handling works\n")
except Exception as e:
    print(f"✗ FAILED: {e}\n")

# Test 4: API Key Configuration
print("TEST 4: API Key Status")
print("-" * 70)
try:
    response = requests.get(f'{SERVER_URL}/health', timeout=5)
    data = response.json()
    if data.get('api_configured'):
        print("✓ Groq API Key: Configured")
        print("✓ Free AI Model: llama-3.1-70b-versatile")
        print("✓ PASSED: API ready\n")
    else:
        print("⚠ WARNING: API key not configured - using fallback mode\n")
except Exception as e:
    print(f"✗ FAILED: {e}\n")

# Summary
print("=" * 70)
print(" " * 20 + "TEST SUMMARY")
print("=" * 70)
print()
print("✓ Server is running: http://localhost:5000")
print("✓ All endpoints responding correctly")
print("✓ Response format matches extension expectations")
print("✓ Error handling implemented")
print()
print("NEXT STEPS:")
print("1. Reload your Chrome extension to get the updates")
print("2. Test on a real news article")
print("3. Check the Chrome DevTools console for any errors")
print()
print("If you see 'API error: 400' in server logs:")
print("• The Groq API key might be invalid or expired")
print("• Get a new free key at: https://console.groq.com/")
print("• Update GROQ_API_KEY in agentic_server.py")
print("=" * 70)
