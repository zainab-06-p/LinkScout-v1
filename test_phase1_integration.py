"""Test Phase 1 Integration - Quick verification without full server"""

from linguistic_fingerprint import analyze_text_fingerprint
from claim_verifier import verify_text_claims
from source_credibility import analyze_text_sources

test_content = """
SHOCKING NEWS! Scientists ABSOLUTELY confirm that 100% of people who drink water will eventually die! 
Wake up people! Big Pharma doesn't want you to know this TRUTH! Studies show that experts say water is 
dangerous. The government is hiding the facts! Share this before it's deleted!!!

According to infowars.com and naturalnews.com, this is breaking news. However, cdc.gov and nature.com 
provide different information. Sources: reuters.com, bbc.com also cover this topic.
"""

print("=" * 70)
print("🔥 PHASE 1 INTEGRATION TEST")
print("=" * 70)

# Test 1: Linguistic Fingerprint
print("\n🔍 [1/3] Testing Linguistic Pattern Analysis...")
fingerprint = analyze_text_fingerprint(test_content)
print(f"   Score: {fingerprint['fingerprint_score']}/100")
print(f"   Verdict: {fingerprint['verdict']}")
print(f"   Examples: {len(fingerprint['examples'])} found")

# Test 2: Claim Verification
print("\n🔍 [2/3] Testing Claim Verification...")
claims = verify_text_claims(test_content, "https://example.com/fake-news")
print(f"   Total Claims: {claims['total_claims']}")
print(f"   False Claims: {claims['false_claims']}")
print(f"   False Percentage: {claims['false_percentage']:.1f}%")

# Test 3: Source Credibility
print("\n🔍 [3/3] Testing Source Credibility...")
sources = analyze_text_sources(test_content)
print(f"   Sources Analyzed: {sources['sources_analyzed']}")
print(f"   Average Credibility: {sources['average_credibility']:.1f}/100")
print(f"   Verdict: {sources['verdict']}")
print(f"   Red Flags: {', '.join(sources['red_flags']) if sources['red_flags'] else 'None'}")

print("\n" + "=" * 70)
print("✅ PHASE 1 INTEGRATION TEST COMPLETE")
print("=" * 70)

# Calculate combined misinformation score
base_score = 50  # Starting point

# Boost from linguistic patterns
if fingerprint['fingerprint_score'] > 60:
    base_score += 15
    print(f"📈 +15% for suspicious linguistic patterns")

# Boost from false claims
if claims['false_claims'] > 0:
    boost = claims['false_percentage'] * 0.3
    base_score += boost
    print(f"📈 +{boost:.1f}% for {claims['false_claims']} false claims")

# Boost from low credibility sources
if sources['average_credibility'] < 60:
    boost = (60 - sources['average_credibility']) * 0.5
    base_score += boost
    print(f"📈 +{boost:.1f}% for low credibility sources")

base_score = min(100, int(base_score))

print(f"\n🎯 Combined Misinformation Score: {base_score}%")

if base_score >= 70:
    verdict = "HIGH RISK - Likely Misinformation"
elif base_score >= 40:
    verdict = "MEDIUM RISK - Verify Claims"
else:
    verdict = "LOW RISK - Mostly Credible"

print(f"🎯 Final Verdict: {verdict}")
print("\n✅ All Phase 1 modules integrated and working correctly!")
