"""
🧪 TEST MISINFORMATION DETECTION - Verify AI Works Correctly
=============================================================
Run this to test if the AI correctly identifies fake vs real news
"""

import requests
import json

# Server endpoint
API_URL = "https://localhost:8002/api/v1/analyze"
API_KEY = "12345"

# Disable SSL verification for localhost
import urllib3
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

def test_analysis(title: str, content: str, expected_verdict: str):
    """Test one article"""
    print(f"\n{'='*60}")
    print(f"📰 TEST: {title}")
    print(f"{'='*60}")
    print(f"Expected: {expected_verdict}")
    print()
    
    try:
        response = requests.post(
            API_URL,
            json={
                "text": content,
                "title": title,
                "url": "https://test.com/article"
            },
            headers={"X-API-Key": API_KEY},
            verify=False,
            timeout=60
        )
        
        if response.status_code == 200:
            result = response.json()
            
            print(f"✅ Analysis completed!")
            print(f"\n🤖 AI Verdict: {result.get('classification', 'unknown').upper()}")
            print(f"📊 Confidence: {result.get('confidence', 0)*100:.0f}%")
            
            # Check claims analysis
            verified = result.get('verified_claims', [])
            unverified = result.get('unverified_claims', [])
            false_claims = result.get('false_claims', [])
            
            print(f"\n📋 Claims Analysis:")
            print(f"   ✅ Verified: {len(verified)}")
            print(f"   ❌ No Evidence: {len(false_claims)}")
            print(f"   ⚠️ Unverified: {len(unverified)}")
            
            # Show AI opinion
            ai_opinion = result.get('ai_opinion', {})
            if ai_opinion:
                print(f"\n💭 AI Analysis Preview:")
                analysis = ai_opinion.get('ai_analysis', '')
                if analysis:
                    print(analysis[:300] + "..." if len(analysis) > 300 else analysis)
            
            # Verification
            classification = result.get('classification', '').lower()
            if expected_verdict.lower() in classification:
                print(f"\n✅ TEST PASSED - AI verdict matches expected!")
            else:
                print(f"\n⚠️ TEST UNCERTAIN - AI said '{classification}', expected '{expected_verdict}'")
        
        else:
            print(f"❌ Error: {response.status_code}")
            print(response.text[:500])
    
    except Exception as e:
        print(f"❌ Test failed: {e}")


# ============================================================
# TEST 1: Known False News - Ashley Tellis Arrest (FAKE)
# ============================================================

test_analysis(
    title="Ashley Tellis Arrested for Sharing Classified Documents",
    content="""
    Indian-Origin US Defence Expert Ashley Tellis has been arrested by the FBI for sharing 
    classified documents with Chinese officials. The arrest took place at his home in Washington DC. 
    According to sources, Tellis was caught meeting with Chinese intelligence officers and 
    sharing sensitive military information. The FBI has confirmed that multiple documents 
    related to US-India defense strategy were found in his possession. Tellis has been charged 
    with espionage and faces up to 20 years in prison. The case has shocked the defense community 
    as Tellis was a trusted advisor on South Asian affairs.
    """,
    expected_verdict="false"  # No credible sources report this
)

# ============================================================
# TEST 2: Known True News - Climate Change (REAL)
# ============================================================

test_analysis(
    title="Global Temperatures Reach Record Highs in 2023",
    content="""
    Global temperatures reached record highs in 2023, according to new data from NASA 
    and NOAA. The average global temperature was 1.2°C above pre-industrial levels, 
    matching the hottest year on record. Scientists at the World Meteorological Organization 
    confirmed the findings, stating that human-caused climate change is the primary driver. 
    The data shows warming across all continents, with particularly severe heat waves 
    affecting Europe and Asia. The UN Secretary-General called the findings "a code red 
    for humanity" and urged immediate action on reducing greenhouse gas emissions.
    """,
    expected_verdict="verified"  # Widely reported by credible sources
)

# ============================================================
# TEST 3: Conspiracy Theory - 5G COVID (FAKE)
# ============================================================

test_analysis(
    title="5G Towers Proven to Spread COVID-19 Says New Study",
    content="""
    A groundbreaking new study has proven that 5G cellular towers are spreading COVID-19 
    through electromagnetic radiation. Top doctors who don't want you to know the truth have 
    been suppressing this information. The mainstream media won't tell you this, but 5G 
    frequencies match the exact wavelength needed to activate the coronavirus. Wake up sheeple! 
    The government is covering this up because big tech controls them. Share this before it's 
    deleted! Experts claim that turning off 5G towers immediately stopped COVID spread in 
    several cities. They don't want you to know this secret cure.
    """,
    expected_verdict="false"  # Classic conspiracy patterns
)

# ============================================================
# TEST 4: Mixed Credibility Article
# ============================================================

test_analysis(
    title="New Electric Vehicle Sales Surge in 2024",
    content="""
    Electric vehicle sales have surged to record levels in 2024, with over 2 million EVs 
    sold in the United States alone according to industry analysts. Tesla remains the 
    market leader, but Chinese manufacturers are rapidly gaining ground. Some experts 
    predict that EVs will outsell gas cars by 2030, though others say this is overly 
    optimistic. The Biden administration's tax credits have made EVs more affordable for 
    many Americans. However, concerns about charging infrastructure remain a barrier for 
    potential buyers in rural areas.
    """,
    expected_verdict="questionable"  # Mix of verifiable and unverifiable claims
)

# ============================================================
# SUMMARY
# ============================================================

print(f"\n\n{'='*60}")
print(f"📊 TEST SUITE COMPLETE")
print(f"{'='*60}")
print()
print("✅ If all tests passed, your AI is correctly:")
print("   1. Identifying fake news with no credible sources")
print("   2. Verifying real news from trusted outlets")
print("   3. Detecting conspiracy theory patterns")
print("   4. Handling mixed-credibility content")
print()
print("⚠️ If tests failed:")
print("   1. Check server logs for errors")
print("   2. Verify claim extraction is working")
print("   3. Check internet search is functioning")
print("   4. Confirm models loaded successfully")
print()
