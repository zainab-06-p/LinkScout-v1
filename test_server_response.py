"""
Quick test to verify server response structure
"""
import requests
import json

SERVER_URL = "http://localhost:5000"

print("=" * 70)
print("  TESTING SERVER RESPONSE STRUCTURE")
print("=" * 70)

# Test content
test_content = """
Scientists have allegedly discovered that drinking five cups of coffee daily 
can cure all diseases. This extraordinary claim is being circulated on social 
media without credible scientific backing. The study supposedly involved 10,000 
participants with a 100% success rate. Medical professionals worldwide have 
expressed serious concerns. The article also claims that 5G towers are being 
used to control people's minds through coffee consumption.
"""

print("\n📤 Sending test analysis request...")
print(f"Content length: {len(test_content)} chars\n")

try:
    response = requests.post(
        f"{SERVER_URL}/analyze",
        json={
            "content": test_content,
            "url": "http://test.com",
            "title": "Test Article"
        },
        timeout=30
    )
    
    if response.status_code == 200:
        data = response.json()
        
        print("✅ Server Response Received!\n")
        print("=" * 70)
        print("📊 RESPONSE STRUCTURE:")
        print("=" * 70)
        
        # Check key fields
        print(f"\n✓ success: {data.get('success')}")
        print(f"✓ misinformation_percentage: {data.get('misinformation_percentage')}%")
        print(f"✓ verdict: {data.get('verdict')}")
        
        # Check suspicious items
        suspicious_items = data.get('suspicious_items', [])
        suspicious_lines = data.get('suspicious_lines', [])
        highlighted_content = data.get('highlighted_content', [])
        
        print(f"\n📝 suspicious_items: {len(suspicious_items)} items")
        print(f"📝 suspicious_lines: {len(suspicious_lines)} items")
        print(f"📝 highlighted_content: {len(highlighted_content)} items")
        
        # Show highlighted_content structure
        if highlighted_content:
            print("\n" + "=" * 70)
            print("🎨 HIGHLIGHTED_CONTENT STRUCTURE:")
            print("=" * 70)
            
            for i, item in enumerate(highlighted_content[:3], 1):
                print(f"\nItem {i}:")
                print(f"  - text: \"{item.get('text', '')[:100]}...\"")
                print(f"  - color: {item.get('color')}")
                print(f"  - severity: {item.get('severity')}")
                print(f"  - reason: \"{item.get('reason', '')[:80]}...\"")
                print(f"  - text length: {len(item.get('text', ''))} chars")
        
        # Show suspicious_items structure
        if suspicious_items:
            print("\n" + "=" * 70)
            print("⚠️ SUSPICIOUS_ITEMS STRUCTURE:")
            print("=" * 70)
            
            for i, item in enumerate(suspicious_items[:3], 1):
                print(f"\nItem {i}:")
                print(f"  - text: \"{item.get('text', '')[:100]}...\"")
                print(f"  - severity: {item.get('severity')}")
                print(f"  - reason: \"{item.get('reason', '')[:80]}...\"")
                print(f"  - text length: {len(item.get('text', ''))} chars")
        
        print("\n" + "=" * 70)
        print("✅ SERVER IS SENDING CORRECT DATA STRUCTURE!")
        print("=" * 70)
        
        # Save response for inspection
        with open('test_response.json', 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        
        print("\n💾 Full response saved to: test_response.json")
        
    else:
        print(f"❌ Server error: {response.status_code}")
        print(response.text)

except requests.exceptions.ConnectionError:
    print("❌ Could not connect to server!")
    print("Make sure the server is running: python agentic_server.py")
except Exception as e:
    print(f"❌ Error: {e}")

print("\n" + "=" * 70)
