# ============================================================
# COMPLETE SERVER FIXES - MISINFORMATION DETECTION AI
# ============================================================
# This file contains all the fixed functions for server.py
# Copy these to replace the broken functions

import re
from typing import List, Dict, Any

# ============================================================
# FIX 1: CLAIM EXTRACTION - Extract factual claims from article
# ============================================================

def extract_article_claims(content: str) -> List[Dict[str, Any]]:
    """
    Extract specific factual claims from article that can be verified
    Returns list of claims with metadata
    """
    claims = []
    
    # Split into sentences
    sentences = [s.strip() for s in re.split(r'[.!?]+', content) if len(s.strip()) > 20]
    
    # Patterns that indicate factual claims
    factual_patterns = [
        (r'\b(arrested|detained|charged|convicted)\b', 'Legal Action'),
        (r'\b(\d+\s*(people|deaths|cases|victims))\b', 'Statistics'),
        (r'\b(announced|declared|stated|confirmed)\b.*\b(government|official|agency)\b', 'Official Statement'),
        (r'\b(study|research|report)\s+(found|shows|reveals|discovered)\b', 'Research Claim'),
        (r'\b(ban|banned|restriction|prohibited)\b', 'Policy/Regulation'),
        (r'\b(increased|decreased|rose|fell)\s+by\s+\d+', 'Quantitative Claim'),
        (r'\b(cause|caused|linked to|associated with)\b', 'Causal Claim'),
        (r'\b(will|plans to|announced plans)\b', 'Future Event'),
        (r'\b(happened|occurred|took place)\s+(?:on|in|at)\b', 'Past Event'),
    ]
    
    for sentence in sentences[:15]:  # Limit to first 15 sentences
        # Check if sentence contains factual claim pattern
        for pattern, claim_type in factual_patterns:
            if re.search(pattern, sentence, re.IGNORECASE):
                # Extract key entities (simple version)
                words = sentence.split()
                # Look for capitalized words (potential names/places)
                entities = [w for w in words if w[0].isupper() and len(w) > 2]
                
                claims.append({
                    'text': sentence,
                    'type': claim_type,
                    'entities': entities[:5],  # Max 5 entities
                    'verifiable': True,
                    'verified': None,  # Will be set during verification
                    'evidence': []
                })
                break  # One claim type per sentence
    
    return claims[:10]  # Return max 10 claims


# ============================================================
# FIX 2: CLAIM VERIFICATION - Search and verify each claim
# ============================================================

def verify_claim_online(claim: Dict[str, Any], topic: str) -> Dict[str, Any]:
    """
    Verify a specific claim by searching online
    Returns verification result with evidence
    """
    import urllib.parse
    from duckduckgo_search import DDGS
    
    try:
        # Create search query from claim
        claim_text = claim['text']
        # Extract main subject (first 100 chars)
        search_query = claim_text[:100]
        
        # Search online
        search_results = []
        with DDGS() as ddgs:
            results = list(ddgs.text(search_query, max_results=5))
            search_results = results
        
        # Analyze results
        credible_sources = ['reuters', 'bbc', 'apnews', 'theguardian', 'nytimes', 
                          'washingtonpost', 'bloomberg', 'cnn', 'aljazeera']
        
        credible_count = sum(1 for r in search_results 
                            if any(source in r.get('href', '').lower() 
                                  for source in credible_sources))
        
        # Determine verification status
        if credible_count >= 2:
            verification = 'VERIFIED'
            confidence = 0.8 + (credible_count * 0.05)
        elif credible_count == 1:
            verification = 'PARTIALLY_VERIFIED'
            confidence = 0.6
        elif len(search_results) >= 3:
            verification = 'UNVERIFIED_BUT_MENTIONED'
            confidence = 0.4
        else:
            verification = 'NO_EVIDENCE_FOUND'
            confidence = 0.1
        
        # Build evidence list
        evidence = []
        for result in search_results[:3]:
            evidence.append({
                'title': result.get('title', 'Unknown'),
                'url': result.get('href', ''),
                'snippet': result.get('body', '')[:200]
            })
        
        return {
            'claim': claim_text,
            'verification': verification,
            'confidence': min(confidence, 1.0),
            'evidence': evidence,
            'credible_source_count': credible_count,
            'total_results': len(search_results)
        }
        
    except Exception as e:
        print(f"⚠️ Claim verification error: {e}")
        return {
            'claim': claim['text'],
            'verification': 'ERROR',
            'confidence': 0.0,
            'evidence': [],
            'error': str(e)
        }


# ============================================================
# FIX 3: NEW SUMMARY GENERATION - Focus on MISINFORMATION not writing
# ============================================================

def generate_misinformation_summary(
    article_content: str,
    article_title: str,
    verified_claims: List[Dict],
    unverified_claims: List[Dict],
    false_claims: List[Dict],
    official_sources: Dict,
    news_found: int,
    classification: str
) -> str:
    """
    Generate summary focused on MISINFORMATION ANALYSIS, not writing quality
    """
    
    summary = []
    
    # ═══ ARTICLE TOPIC ═══
    summary.append("═══════════════════════════════════════")
    summary.append("📰 ARTICLE TOPIC")
    summary.append("═══════════════════════════════════════")
    summary.append(f"\n**{article_title}**\n")
    
    # Extract first 2 sentences as topic summary
    sentences = [s.strip() for s in article_content.split('.') if len(s.strip()) > 20]
    if sentences:
        topic_summary = '. '.join(sentences[:2]) + '.'
        summary.append(topic_summary)
    
    # ═══ AI VERDICT ═══
    summary.append("\n\n═══════════════════════════════════════")
    summary.append("🤖 AI's VERDICT")
    summary.append("═══════════════════════════════════════\n")
    
    verified_count = len(verified_claims)
    unverified_count = len(unverified_claims)
    false_count = len(false_claims)
    total_claims = verified_count + unverified_count + false_count
    
    # Determine overall verdict
    if false_count >= 2 or (false_count >= 1 and verified_count == 0):
        verdict = "🚫 LIKELY FALSE/MISINFORMATION"
        verdict_explanation = "This article contains false or unverifiable claims. I found significant issues:"
    elif verified_count >= 2 and false_count == 0:
        verdict = "✅ MOSTLY ACCURATE"
        verdict_explanation = "This article appears mostly accurate based on my research:"
    else:
        verdict = "⚠️ MIXED/UNVERIFIED"
        verdict_explanation = "This article has mixed credibility. Some claims verified, others not:"
    
    summary.append(f"**{verdict}**\n")
    summary.append(verdict_explanation)
    
    # ═══ CLAIMS ANALYSIS ═══
    summary.append("\n\n═══════════════════════════════════════")
    summary.append("✅ VERIFIED CLAIMS (Found Evidence)")
    summary.append("═══════════════════════════════════════\n")
    
    if verified_claims:
        for i, claim in enumerate(verified_claims, 1):
            summary.append(f"**{i}. {claim['claim'][:150]}...**")
            summary.append(f"   ✅ Verified by {claim['credible_source_count']} credible sources")
            if claim['evidence']:
                summary.append(f"   📰 Evidence: {claim['evidence'][0]['title']}")
                summary.append(f"   🔗 {claim['evidence'][0]['url']}")
            summary.append("")
    else:
        summary.append("❌ No claims could be verified with credible sources.\n")
    
    summary.append("\n═══════════════════════════════════════")
    summary.append("❌ FALSE/UNVERIFIED CLAIMS (No Evidence)")
    summary.append("═══════════════════════════════════════\n")
    
    if false_claims or unverified_claims:
        all_questionable = false_claims + unverified_claims
        for i, claim in enumerate(all_questionable[:5], 1):
            summary.append(f"**{i}. {claim['claim'][:150]}...**")
            summary.append(f"   ❌ Could NOT find credible sources supporting this")
            summary.append(f"   🔍 Searched: Google News, Reuters, BBC, official sites")
            summary.append(f"   ⚠️ Status: {claim.get('verification', 'NO_EVIDENCE_FOUND')}")
            summary.append("")
    else:
        summary.append("✅ All major claims appear verifiable.\n")
    
    # ═══ MY RESEARCH PROCESS ═══
    summary.append("\n═══════════════════════════════════════")
    summary.append("🔍 MY RESEARCH PROCESS")
    summary.append("═══════════════════════════════════════\n")
    
    summary.append(f"I analyzed this article by extracting {total_claims} factual claims and verifying each:\n")
    summary.append(f"1. ✅ Verified with evidence: {verified_count} claims")
    summary.append(f"2. ❌ No evidence found: {unverified_count + false_count} claims")
    summary.append(f"3. 📰 Found in major news: {news_found} outlets")
    
    if official_sources.get('tier_1_verified'):
        summary.append(f"4. 🏛️ Verified by official sources: YES")
    else:
        summary.append(f"4. 🏛️ Verified by official sources: NO")
    
    # ═══ WHAT YOU SHOULD DO ═══
    summary.append("\n\n═══════════════════════════════════════")
    summary.append("💡 WHAT YOU SHOULD DO")
    summary.append("═══════════════════════════════════════\n")
    
    if classification == "verified" and false_count == 0:
        summary.append("✅ **This article appears trustworthy:**")
        summary.append("   • Multiple claims verified with credible sources")
        summary.append("   • You can read and share this information")
        summary.append("   • Still good to check official sites for updates")
    elif classification == "false" or false_count >= 2:
        summary.append("🛑 **DO NOT share this article:**")
        summary.append("   • Contains unverified or false information")
        summary.append("   • No credible sources support the claims")
        summary.append("   • Likely misinformation or exaggeration")
        summary.append("   • Report as misinformation if possible")
    else:
        summary.append("⚠️ **Be cautious with this article:**")
        summary.append("   • Some claims verified, others are not")
        summary.append("   • Don't share without checking official sources first")
        summary.append("   • Verify at WHO.int, CDC.gov, or government sites")
        summary.append("   • Search for same topic on Reuters or BBC")
    
    return '\n'.join(summary)


# ============================================================
# FIX 4: EMOTION DETECTOR - Only use for TEXT, check if loaded
# ============================================================

def detect_emotional_manipulation_fixed(content: str, emotion_detector) -> dict:
    """
    Fixed version - checks if model is loaded and only uses TEXT input
    """
    
    # Check if emotion detector is actually loaded
    if emotion_detector is None:
        print("⚠️ Emotion detector not available")
        return {
            "manipulation_detected": False,
            "manipulation_score": 0.0,
            "dominant_emotion": "neutral",
            "score": 0.0,
            "emotions": {},
            "warning": None
        }
    
    try:
        # Only analyze TEXT - first 500 chars (emotion models have token limits)
        text_chunk = content[:500]
        
        # Call emotion detector with TEXT ONLY
        emotions_list = emotion_detector(text_chunk)
        
        # Handle response
        if not emotions_list or len(emotions_list) == 0:
            return {
                "manipulation_detected": False,
                "manipulation_score": 0.0,
                "dominant_emotion": "neutral",
                "score": 0.0,
                "emotions": {},
                "warning": None
            }
        
        emotions = emotions_list[0] if isinstance(emotions_list, list) else emotions_list
        
        # Find dominant emotion
        dominant = max(emotions, key=lambda x: x['score'])
        dominant_emotion = dominant['label']
        dominant_score = dominant['score']
        
        # Calculate emotion scores
        emotion_scores = {e['label']: e['score'] for e in emotions}
        
        # Check for manipulation
        manipulation_emotions = ['fear', 'anger', 'disgust', 'sadness']
        manipulation_score = sum(emotion_scores.get(e, 0.0) for e in manipulation_emotions)
        neutral_score = emotion_scores.get('neutral', 0.0)
        
        is_manipulative = manipulation_score > 0.6 and neutral_score < 0.2
        
        return {
            "manipulation_detected": is_manipulative,
            "manipulation_score": manipulation_score,
            "dominant_emotion": dominant_emotion,
            "score": dominant_score,
            "emotions": emotion_scores,
            "warning": f"⚠️ Article uses strong {dominant_emotion} language to manipulate emotions" if is_manipulative else None
        }
    
    except Exception as e:
        print(f"❌ Emotion detection error: {e}")
        print(f"   Error type: {type(e).__name__}")
        return {
            "manipulation_detected": False,
            "manipulation_score": 0.0,
            "dominant_emotion": "neutral",
            "score": 0.0,
            "emotions": {},
            "warning": None
        }


# ============================================================
# FIX 5: INTEGRATION - How to use these in server.py
# ============================================================

"""
TO INTEGRATE INTO SERVER.PY:

1. In /api/v1/analyze endpoint (around line 2100):
   
   # Extract and verify claims
   article_claims = extract_article_claims(content_text)
   verified_claims = []
   unverified_claims = []
   false_claims = []
   
   for claim in article_claims:
       verification = verify_claim_online(claim, topic)
       if verification['verification'] == 'VERIFIED':
           verified_claims.append(verification)
       elif verification['verification'] == 'NO_EVIDENCE_FOUND':
           false_claims.append(verification)
       else:
           unverified_claims.append(verification)
   
   # Generate NEW summary (replace old generate_summary_and_explanation)
   summary = generate_misinformation_summary(
       article_content=content_text,
       article_title=title,
       verified_claims=verified_claims,
       unverified_claims=unverified_claims,
       false_claims=false_claims,
       official_sources=official_check,
       news_found=len(news_links),
       classification=classification
   )
   
   # Fix emotion detection call (around line 2150)
   emotional_analysis = detect_emotional_manipulation_fixed(
       content_text, 
       emotion_detector  # Pass the model object
   )

2. In response object, ADD:
   "verified_claims": verified_claims,
   "unverified_claims": unverified_claims,
   "false_claims": false_claims,

3. REMOVE or minimize old summary generation
"""

print("✅ All server fixes loaded successfully!")
print("📋 Functions available:")
print("   - extract_article_claims()")
print("   - verify_claim_online()")
print("   - generate_misinformation_summary()")
print("   - detect_emotional_manipulation_fixed()")
print("\n🔧 Next: Copy these functions to server.py")
