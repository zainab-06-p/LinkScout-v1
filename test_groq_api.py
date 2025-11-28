#!/usr/bin/env python3
"""Test Groq API directly to diagnose 400 error"""
import requests
import json
import os

API_KEY = os.environ.get('GROQ_API_KEY', '<REDACTED>')
API_URL = "https://api.groq.com/openai/v1/chat/completions"

print("Testing Groq API Directly...")
print("=" * 60)

headers = {
    "Authorization": f"Bearer {API_KEY}",
    "Content-Type": "application/json"
}

payload = {
    "model": "llama-3.3-70b-versatile",  # Updated model
    "messages": [
        {"role": "system", "content": "You are a helpful assistant."},
        {"role": "user", "content": "Say hello in 5 words."}
    ],
    "temperature": 0.7,
    "max_tokens": 50,
    "top_p": 1,
    "stream": False
}

try:
    print("\n📤 Sending request to Groq API...")
    response = requests.post(API_URL, headers=headers, json=payload, timeout=30)
    
    print(f"📥 Status Code: {response.status_code}")
    
    if response.status_code == 200:
        data = response.json()
        ai_response = data['choices'][0]['message']['content']
        print(f"✅ SUCCESS! API is working!")
        print(f"🤖 AI Response: {ai_response}")
        print("\n✓ Your Groq API key is valid and working")
        print("✓ The server should work correctly now")
        print("\nIf server still shows 400 errors, the issue is:")
        print("  • Content being sent is too large")
        print("  • Try with shorter test text first")
    else:
        print(f"❌ FAILED with status {response.status_code}")
        print(f"\n📄 Response Body:")
        print(response.text)
        
        if response.status_code == 400:
            print("\n🔍 Diagnosis:")
            print("  • API key format is correct")
            print("  • But Groq rejected the request")
            print("\n💡 Possible Issues:")
            print("  1. API key is expired or invalid")
            print("  2. Rate limit exceeded (free tier: 30 req/min)")
            print("  3. Model name changed")
            print("\n🛠️ Solutions:")
            print("  1. Get new FREE key: https://console.groq.com/keys")
            print("  2. Wait 1 minute if rate limited")
            print("  3. Check Groq docs for current model names")
        elif response.status_code == 401:
            print("\n🔍 Diagnosis: Invalid API Key")
            print("  Get new key at: https://console.groq.com/keys")
        elif response.status_code == 429:
            print("\n🔍 Diagnosis: Rate Limit Exceeded")
            print("  Wait 60 seconds and try again")
            
except requests.exceptions.Timeout:
    print("❌ TIMEOUT: Groq API not responding")
    print("  • Check your internet connection")
    print("  • Try again in a few seconds")
except Exception as e:
    print(f"❌ ERROR: {e}")
    print(f"  Type: {type(e).__name__}")

print("\n" + "=" * 60)
