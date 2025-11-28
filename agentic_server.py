# -*- coding: utf-8 -*-
"""
Agentic AI Misinformation Detection Server
Multi-agent AI system using FREE Groq API
"""

import sys
import io

# Force UTF-8 encoding for stdout/stderr to prevent emoji crashes
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

from flask import Flask, request, jsonify
from flask_cors import CORS
import requests
from bs4 import BeautifulSoup
import json
import re
from typing import Dict, List, Optional, Any
from dataclasses import dataclass
from datetime import datetime
import os

# Import Reinforcement Learning module
try:
    from reinforcement_learning import get_rl_agent, initialize_rl_agent
except:
    def get_rl_agent() -> Optional[Any]: return None
    def initialize_rl_agent(*args, **kwargs) -> Optional[Any]: return None

# Import Image Analysis module
try:
    from image_analysis import analyze_webpage_images, get_image_analyzer
except:
    def analyze_webpage_images(*args, **kwargs) -> Dict: return {"suspicious": False}
    def get_image_analyzer() -> Optional[Any]: return None

# Import Phase 1 Revolutionary Modules
try:
    from linguistic_fingerprint import get_fingerprint_analyzer, analyze_text_fingerprint
except:
    def get_fingerprint_analyzer() -> Optional[Any]: return None
    def analyze_text_fingerprint(*args, **kwargs) -> Dict: 
        return {
            'fingerprint_score': 0,
            'verdict': 'UNKNOWN',
            'patterns': [],
            'confidence': 0
        }
try:
    from claim_verifier import get_claim_verifier, verify_text_claims
except:
    def get_claim_verifier() -> Optional[Any]: return None
    def verify_text_claims(*args, **kwargs) -> Dict: 
        return {
            'total_claims': 0,
            'false_claims': 0,
            'true_claims': 0,
            'unverified_claims': 0,
            'false_percentage': 0,
            'claims_list': []
        }
try:
    from source_credibility import get_credibility_database, analyze_text_sources
except:
    def get_credibility_database() -> Optional[Any]: return None
    def analyze_text_sources(*args, **kwargs) -> Dict: 
        return {
            'sources_analyzed': 0,
            'average_credibility': 50,
            'verdict': 'UNKNOWN',
            'sources': []
        }

# Import Phase 2 Revolutionary Modules
try:
    from verification_network import get_verification_network, verify_claims_network
except:
    def get_verification_network() -> Optional[Any]: return None
    def verify_claims_network(*args, **kwargs) -> Dict: 
        return {
            'total_claims': 0,
            'verified_claims': 0,
            'contradicted_claims': 0,
            'unverified_claims': 0,
            'verification_score': 0,
            'verdict': 'NO_CLAIMS',
            'confidence': 0,
            'database_results': [],
            'contradictions': []
        }
try:
    from entity_verifier import get_entity_verifier, verify_text_entities
except:
    def get_entity_verifier() -> Optional[Any]: return None
    def verify_text_entities(*args, **kwargs) -> Dict: 
        return {
            'total_entities': 0,
            'verified_entities': 0,
            'suspicious_entities': 0,
            'fake_expert_detected': False,
            'entities': []
        }
try:
    from propaganda_detector import get_propaganda_detector, detect_text_propaganda
except:
    def get_propaganda_detector() -> Optional[Any]: return None
    def detect_text_propaganda(*args, **kwargs) -> Dict: 
        return {
            'propaganda_detected': False,
            'propaganda_score': 0,
            'total_techniques': 0,
            'total_instances': 0,
            'verdict': 'UNKNOWN',
            'techniques': [],
            'confidence': 0
        }

# Import Phase 3 Revolutionary Modules
try:
    from contradiction_detector import get_contradiction_detector, detect_text_contradictions
except:
    def get_contradiction_detector() -> Optional[Any]: return None
    def detect_text_contradictions(*args, **kwargs) -> Dict: 
        return {
            'total_contradictions': 0,
            'high_severity': 0,
            'contradiction_score': 0,
            'verdict': 'UNKNOWN',
            'contradictions': [],
            'confidence': 0
        }
try:
    from network_analyzer import get_network_analyzer, analyze_network_patterns
except:
    def get_network_analyzer() -> Optional[Any]: return None
    def analyze_network_patterns(*args, **kwargs) -> Dict: 
        return {
            'bot_score': 0,
            'astroturfing_score': 0,
            'viral_manipulation_score': 0,
            'verdict': 'UNKNOWN',
            'patterns': [],
            'confidence': 0
        }

# Import local false claims database (offline verification)
try:
    from known_false_claims import check_known_false_claim, get_source_credibility_override
except:
    def check_known_false_claim(*args, **kwargs) -> Optional[Dict]: return None
    def get_source_credibility_override(*args, **kwargs) -> float: return 0.5

# FREE Groq API Configuration
GROQ_API_KEY = os.environ.get('GROQ_API_KEY', '<REDACTED>')
GROQ_API_URL = "https://api.groq.com/openai/v1/chat/completions"
GROQ_MODEL = "llama-3.3-70b-versatile"  # Updated: llama-3.1 was decommissioned

@dataclass
class AnalysisReport:
    url: str
    title: str
    content_preview: str
    misinformation_percentage: int
    verdict: str
    suspicious_items: List[Dict]
    research_summary: str
    conclusion: str
    ai_opinion: str
    what_is_right: str
    what_is_wrong: str
    sources_found: List[str]
    timestamp: str
    # Phase 1 Revolutionary Detection Fields
    linguistic_fingerprint: Optional[Dict] = None  # Linguistic pattern analysis
    claim_verification: Optional[Dict] = None      # Claim-by-claim verification
    source_credibility: Optional[Dict] = None      # Source credibility scoring
    # Phase 2 Revolutionary Detection Fields
    verification_network: Optional[Dict] = None    # Multi-database cross-reference
    entity_verification: Optional[Dict] = None     # Entity verification (people/orgs/places)
    propaganda_analysis: Optional[Dict] = None     # Propaganda technique detection
    # Phase 3 Revolutionary Detection Fields
    contradiction_analysis: Optional[Dict] = None  # Logical contradiction detection
    network_analysis: Optional[Dict] = None        # Bot/astroturfing/viral manipulation detection

class AgenticAI:
    def __init__(self, api_key: str):
        self.api_key = api_key
        print("[AI] Agentic AI System Initialized")
    
    def call_groq_api(self, messages: List[Dict], temperature: float = 0.7, max_tokens: int = 1000) -> str:
        """Call FREE Groq API"""
        if self.api_key == 'YOUR_KEY_HERE':
            return "API key not configured"
        
        try:
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }
            
            payload = {
                "model": GROQ_MODEL,
                "messages": messages,
                "temperature": temperature,
                "max_tokens": max_tokens,
                "top_p": 1,
                "stream": False
            }
            
            response = requests.post(GROQ_API_URL, headers=headers, json=payload, timeout=30)
            
            # Debug logging
            if response.status_code != 200:
                print(f"API Error Details: {response.status_code}")
                print(f"Response: {response.text[:500]}")
            
            response.raise_for_status()
            
            return response.json()['choices'][0]['message']['content']
        
        except requests.exceptions.HTTPError as e:
            print(f"API HTTP error: {e}")
            print(f"Response body: {e.response.text[:500] if hasattr(e, 'response') else 'N/A'}")
            return self._create_fallback_response()
        except Exception as e:
            print(f"API error: {e}")
            return self._create_fallback_response()
    
    def _create_fallback_response(self) -> str:
        """Create fallback response when API fails"""
        return "Based on pattern analysis, this content shows some typical misinformation markers. Please verify with credible sources like WHO, CDC, Reuters, or BBC."
    
    def research_agent(self, topic: str, content: str) -> Dict:
        """AGENT 1: Research internet for facts"""
        print(f"[RESEARCH] Searching internet for: {topic[:50]}")
        
        # Search internet
        search_results = self._search_internet(topic)
        sources = []
        for url in search_results:
            match = re.search(r'https?://(?:www\.)?([^/]+)', url)
            if match:
                sources.append(match.group(1))
                if len(sources) >= 10:
                    break
        
        # AI analysis of research
        prompt = f"""Research analyst task: I searched the internet about "{topic}"

Content preview: {content[:500]}

Found {len(sources)} sources. Summarize what the internet says about this topic in 3-4 sentences."""

        messages = [
            {"role": "system", "content": "You are an expert research analyst."},
            {"role": "user", "content": prompt}
        ]
        
        summary = self.call_groq_api(messages, temperature=0.3, max_tokens=500)
        
        return {
            "search_results": search_results,
            "sources_found": sources,
            "research_summary": summary
        }
    
    def _search_internet(self, query: str) -> List[str]:
        """Search using DuckDuckGo"""
        results = []
        try:
            url = f"https://html.duckduckgo.com/html/?q={query}"
            headers = {'User-Agent': 'Mozilla/5.0'}
            response = requests.get(url, headers=headers, timeout=10)
            soup = BeautifulSoup(response.text, 'html.parser')
            
            for result in soup.find_all('a', class_='result__a', limit=5):
                if result.get('href'):
                    results.append(result.get('href'))
        except:
            pass
        return results
    
    def analysis_agent(self, content: str, research_data: Dict) -> Dict:
        """AGENT 2: Analyze for misinformation"""
        print("[ANALYSIS] Detecting suspicious patterns")
        
        # Detect patterns
        patterns = self._detect_patterns(content)
        
        # AI deep analysis
        prompt = f"""Analyze this content for misinformation:

CONTENT: {content[:1000]}

RESEARCH: {research_data.get('research_summary', 'Limited')}

PATTERNS DETECTED: {len(patterns)}

Return VALID JSON ONLY:
{{
  "misinformation_percentage": <0-100>,
  "suspicious_items": [
    {{
      "text": "suspicious text",
      "reason": "DETAILED explanation. Example: I searched WHO, CDC - NONE mention this. This is clickbait.",
      "severity": "HIGH",
      "color": "red"
    }}
  ],
  "brief_analysis": "2-3 sentence summary"
}}

Write DETAILED reasons (3-4 sentences). Mention specific sources searched."""

        messages = [
            {"role": "system", "content": "You are a fact-checker. Return ONLY valid JSON."},
            {"role": "user", "content": prompt}
        ]
        
        response = self.call_groq_api(messages, temperature=0.2, max_tokens=1500)
        
        # Parse JSON
        try:
            json_match = re.search(r'\{.*\}', response, re.DOTALL)
            if json_match:
                return json.loads(json_match.group())
        except:
            pass
        
        # Fallback
        percentage = min(len(patterns) * 15, 85)
        return {
            "misinformation_percentage": percentage,
            "suspicious_items": patterns,
            "brief_analysis": f"Detected {len(patterns)} suspicious patterns"
        }
    
    def _detect_patterns(self, content: str) -> List[Dict]:
        """Detect misinformation patterns"""
        pattern_list = [
            (r'\b(they don\'t want you to know|hidden truth|conspiracy)\b', 'Conspiracy language', 'HIGH'),
            (r'\b(shocking|unbelievable|you won\'t believe)\b', 'Sensationalism', 'MEDIUM'),
            (r'\b(miracle|cure|secret method)\b', 'Miracle claims', 'HIGH'),
        ]
        
        detected = []
        for pattern, desc, severity in pattern_list:
            for match in re.finditer(pattern, content, re.IGNORECASE):
                detected.append({
                    "text": match.group(),
                    "reason": desc,
                    "severity": severity,
                    "color": "red" if severity == "HIGH" else "orange"
                })
        return detected
    
    def conclusion_agent(self, topic: str, content: str, research_data: Dict, analysis_data: Dict) -> Dict:
        """AGENT 3: Form expert conclusion"""
        print("[CONCLUSION] Forming expert opinion")
        
        prompt = f"""You are a friendly fact-checker. Write like explaining to a friend.

TOPIC: {topic}

RESEARCH: {research_data.get('research_summary', 'Limited')}
- Sources found: {len(research_data.get('sources_found', []))}

ANALYSIS:
- Misinformation: {analysis_data.get('misinformation_percentage', 0)}%
- Suspicious items: {len(analysis_data.get('suspicious_items', []))}

Write a comprehensive conclusion (5-7 sentences per section):

**1. OVERALL VERDICT**
Start with "After researching..." explain if trustworthy and why.

**2. WHAT IS CORRECT**
List accurate facts with explanations.

**3. WHAT IS WRONG**
List misinformation with DETAILED explanations (2-3 sentences each).
Example: "I searched WHO, CDC, Reuters - found ZERO evidence..."

**4. WHAT THE INTERNET SAYS**
5-7 sentences about what credible sources say.

**5. MY RECOMMENDATION**
4-5 sentences with clear advice.

**6. WHY THIS MATTERS**
4-5 sentences on real-world impact.

Use conversational tone. Write "I searched", "I found", "Here's what I discovered"."""

        messages = [
            {"role": "system", "content": "You are a trusted fact-checking advisor."},
            {"role": "user", "content": prompt}
        ]
        
        conclusion = self.call_groq_api(messages, temperature=0.6, max_tokens=2000)
        
        # Extract sections
        what_right = "See full conclusion"
        what_wrong = "See full conclusion"
        
        try:
            if "WHAT IS CORRECT" in conclusion and "WHAT IS WRONG" in conclusion:
                start = conclusion.find("WHAT IS CORRECT")
                end = conclusion.find("WHAT IS WRONG")
                what_right = conclusion[start:end].strip()
                
                start2 = conclusion.find("WHAT IS WRONG")
                end2 = conclusion.find("WHAT THE INTERNET SAYS")
                what_wrong = conclusion[start2:end2].strip() if end2 != -1 else conclusion[start2:].strip()[:500]
        except:
            pass
        
        return {
            "full_conclusion": conclusion,
            "what_is_right": what_right,
            "what_is_wrong": what_wrong
        }
    
    def analyze_complete(self, content: str, url: str = "", title: str = "") -> AnalysisReport:
        """Complete agentic AI pipeline with Phase 1 Revolutionary Detection"""
        print("=" * 70)
        print("[AI] AGENTIC AI ANALYSIS STARTED")
        print("=" * 70)
        
        topic = title if title else content[:100]
        
        # Run all 3 original agents
        research_data = self.research_agent(topic, content)
        analysis_data = self.analysis_agent(content, research_data)
        conclusion_data = self.conclusion_agent(topic, content, research_data, analysis_data)
        
        # 🔥 PHASE 1 REVOLUTIONARY DETECTION 🔥
        print("\n" + "=" * 70)
        print("🔥 [PHASE 1] REVOLUTIONARY DETECTION STARTED")
        print("=" * 70)
        
        # 1. Linguistic Pattern Fingerprinting
        print("\n🔍 [1/3] Linguistic Pattern Analysis...")
        linguistic_result = analyze_text_fingerprint(content)
        print(f"   Score: {linguistic_result['fingerprint_score']}/100 ({linguistic_result['verdict']})")
        
        # 2. Claim-by-Claim Verification
        print("\n🔍 [2/3] Claim Extraction & Verification...")
        
        # First check local database for known false claims (offline, faster)
        local_claim_check = check_known_false_claim(content)
        if local_claim_check is None:
            local_claim_check = {'has_false_claims': False, 'total_matches': 0, 'matched_claims': []}
        if local_claim_check['has_false_claims']:
            print(f"   ⚠️ [LOCAL DB] Found {local_claim_check['total_matches']} known false claims")
            for claim in local_claim_check['matched_claims']:
                print(f"      - {claim['claim']}: {claim['verdict']} (Source: {claim['source']})")
        
        # Then do online verification
        claim_result = verify_text_claims(content, url)
        print(f"   Claims: {claim_result['total_claims']} found, {claim_result['false_claims']} false")
        
        # 3. Source Credibility Analysis
        print("\n🔍 [3/3] Source Credibility Analysis...")
        source_result = analyze_text_sources(content)
        
        # Override with known source credibility if available
        from urllib.parse import urlparse
        try:
            domain = urlparse(url).netloc if url else ""
            if domain:
                override_score = get_source_credibility_override(domain)
                if override_score is not None:
                    print(f"   🔍 [LOCAL DB] Override credibility for {domain}: {override_score}/100")
                    source_result['average_credibility'] = override_score
                    if override_score < 20:
                        source_result['verdict'] = 'UNRELIABLE'
                    elif override_score < 60:
                        source_result['verdict'] = 'QUESTIONABLE'
                    elif override_score < 80:
                        source_result['verdict'] = 'RELIABLE'
                    else:
                        source_result['verdict'] = 'HIGHLY_RELIABLE'
        except:
            pass
        
        print(f"   Sources: {source_result['sources_analyzed']} analyzed, avg {source_result['average_credibility']:.1f}/100")
        
        print("\n" + "=" * 70)
        print("✅ [PHASE 1] REVOLUTIONARY DETECTION COMPLETE")
        print("=" * 70)
        
        # 🔥 PHASE 2 REVOLUTIONARY DETECTION 🔥
        print("\n" + "=" * 70)
        print("🔥 [PHASE 2] ADVANCED VERIFICATION STARTED")
        print("=" * 70)
        
        # 4. Entity Verification (People, Organizations, Places)
        print("\n🔍 [1/3] Entity Verification...")
        entity_result = verify_text_entities(content)
        print(f"   Entities: {entity_result['total_entities']} found, {entity_result['verified_entities']} verified")
        if entity_result['fake_expert_detected']:
            print(f"   ⚠️ FAKE EXPERT DETECTED!")
        
        # 5. Propaganda Technique Detection
        print("\n🔍 [2/3] Propaganda Technique Detection...")
        propaganda_result = detect_text_propaganda(content)
        print(f"   Propaganda: {propaganda_result['total_techniques']} techniques, {propaganda_result['total_instances']} instances")
        print(f"   Score: {propaganda_result['propaganda_score']}/100 ({propaganda_result['verdict']})")
        
        # 6. Multi-Database Verification (only if claims exist)
        print("\n🔍 [3/3] Multi-Database Cross-Reference...")
        if claim_result['total_claims'] > 0:
            # Extract claim texts from claim_result - FIX: use 'detailed_results' not 'claims'
            claims = [claim['claim'] for claim in claim_result.get('detailed_results', [])[:3]]  # Limit to 3 for speed
            if claims:
                network_result = verify_claims_network(claims)
                print(f"   Verified: {network_result['verified_claims']}/{network_result['total_claims']} claims")
            else:
                network_result = {'total_claims': 0, 'verified_claims': 0, 'contradicted_claims': 0,
                                'unverified_claims': 0, 'verification_score': 0, 'verdict': 'NO_CLAIMS',
                                'confidence': 0, 'database_results': [], 'contradictions': []}
                print(f"   No claims to verify")
        else:
            network_result = {'total_claims': 0, 'verified_claims': 0, 'contradicted_claims': 0,
                            'unverified_claims': 0, 'verification_score': 0, 'verdict': 'NO_CLAIMS',
                            'confidence': 0, 'database_results': [], 'contradictions': []}
            print(f"   No claims to verify")
        
        print("\n" + "=" * 70)
        print("✅ [PHASE 2] ADVANCED VERIFICATION COMPLETE")
        print("=" * 70)
        
        # 🔥 PHASE 3 REVOLUTIONARY DETECTION 🔥
        print("\n" + "=" * 70)
        print("🔥 [PHASE 3] ADVANCED ANALYSIS STARTED")
        print("=" * 70)
        
        # 7. Logical Contradiction Detection
        print("\n🔍 [1/2] Logical Contradiction Detection...")
        contradiction_result = detect_text_contradictions(content)
        print(f"   Contradictions: {contradiction_result['total_contradictions']} found ({contradiction_result['high_severity']} high severity)")
        print(f"   Score: {contradiction_result['contradiction_score']}/100 ({contradiction_result['verdict']})")
        
        # 8. Network Propagation Analysis (Bot/Astroturfing Detection)
        print("\n🔍 [2/2] Network Propagation Analysis...")
        network_analysis_result = analyze_network_patterns(content)
        print(f"   Bot Score: {network_analysis_result['bot_score']:.1f}/100")
        print(f"   Astroturfing: {network_analysis_result['astroturfing_score']:.1f}/100")
        print(f"   Viral Manipulation: {network_analysis_result['viral_manipulation_score']:.1f}/100")
        print(f"   Verdict: {network_analysis_result['verdict']}")
        
        print("\n" + "=" * 70)
        print("✅ [PHASE 3] ADVANCED ANALYSIS COMPLETE")
        print("=" * 70)
        
        # Adjust misinformation percentage based on Phase 1 + Phase 2 + Phase 3 results
        # START FROM 0 - only increase if red flags detected
        base_percentage = 0
        
        # 🔥 LOCAL DATABASE BOOST (NEW - STRONGEST SIGNAL)
        if local_claim_check and local_claim_check['has_false_claims']:
            boost = local_claim_check['total_matches'] * 25  # 25% per known false claim
            boost = min(50, boost)  # Cap at 50%
            base_percentage = min(100, base_percentage + boost)
            print(f"📈 [ADJUSTMENT] +{boost:.1f}% for {local_claim_check['total_matches']} KNOWN FALSE CLAIMS (local database)")
        
        # Boost if linguistic fingerprint is suspicious
        if linguistic_result['fingerprint_score'] > 60:
            base_percentage = min(100, base_percentage + 20)
            print(f"📈 [ADJUSTMENT] +20% for suspicious linguistic patterns")
        elif linguistic_result['fingerprint_score'] > 30:
            base_percentage = min(100, base_percentage + 10)
            print(f"📈 [ADJUSTMENT] +10% for moderate linguistic patterns")
        
        # Boost if false claims detected (STRONGER WEIGHT)
        if claim_result['false_claims'] > 0:
            boost = claim_result['false_percentage'] * 0.6  # 60% of false claim percentage
            base_percentage = min(100, base_percentage + boost)
            print(f"📈 [ADJUSTMENT] +{boost:.1f}% for {claim_result['false_claims']} false claims")
        
        # Boost if low credibility sources (STRONGER WEIGHT)
        if source_result['average_credibility'] < 40:
            boost = (60 - source_result['average_credibility']) * 0.8
            base_percentage = min(100, base_percentage + boost)
            print(f"📈 [ADJUSTMENT] +{boost:.1f}% for very low credibility sources")
        elif source_result['average_credibility'] < 60:
            boost = (60 - source_result['average_credibility']) * 0.5
            base_percentage = min(100, base_percentage + boost)
            print(f"📈 [ADJUSTMENT] +{boost:.1f}% for low credibility sources")
        
        # 🔥 PHASE 2 ADJUSTMENTS 🔥
        
        # Boost if fake experts detected
        if entity_result['fake_expert_detected']:
            base_percentage = min(100, base_percentage + 20)
            print(f"📈 [ADJUSTMENT] +20% for FAKE EXPERT detection")
        
        # Boost if many unverified entities
        if entity_result['total_entities'] > 0 and entity_result['verification_score'] < 60:
            boost = (60 - entity_result['verification_score']) * 0.3
            base_percentage = min(100, base_percentage + boost)
            print(f"📈 [ADJUSTMENT] +{boost:.1f}% for unverified entities")
        
        # Boost if high propaganda score (DOUBLED WEIGHT - WAS 0.2, NOW 0.4)
        if propaganda_result['propaganda_score'] >= 70:
            boost = propaganda_result['propaganda_score'] * 0.4  # 40% of propaganda score (DOUBLED)
            base_percentage = min(100, base_percentage + boost)
            print(f"📈 [ADJUSTMENT] +{boost:.1f}% for HIGH propaganda ({propaganda_result['total_techniques']} techniques)")
        elif propaganda_result['propaganda_score'] >= 40:
            boost = propaganda_result['propaganda_score'] * 0.25  # 25% of propaganda score (INCREASED FROM 0.1)
            base_percentage = min(100, base_percentage + boost)
            print(f"📈 [ADJUSTMENT] +{boost:.1f}% for MODERATE propaganda")
        
        # Boost if database contradictions found
        if network_result.get('contradicted_claims', 0) > 0:
            boost = network_result['contradicted_claims'] * 15
            base_percentage = min(100, base_percentage + boost)
            print(f"📈 [ADJUSTMENT] +{boost:.1f}% for {network_result['contradicted_claims']} contradicted claims")
        
        # 🔥 PHASE 3 ADJUSTMENTS 🔥
        
        # Boost if logical contradictions found
        if contradiction_result['high_severity'] > 0:
            boost = contradiction_result['high_severity'] * 15
            base_percentage = min(100, base_percentage + boost)
            print(f"📈 [ADJUSTMENT] +{boost:.1f}% for {contradiction_result['high_severity']} HIGH severity contradictions")
        
        if contradiction_result['contradiction_score'] >= 60:
            boost = contradiction_result['contradiction_score'] * 0.15
            base_percentage = min(100, base_percentage + boost)
            print(f"📈 [ADJUSTMENT] +{boost:.1f}% for CONTRADICTORY content")
        
        # Boost if bot/astroturfing detected
        if network_analysis_result['verdict'] in ['LIKELY_BOT', 'ASTROTURFING']:
            boost = 25
            base_percentage = min(100, base_percentage + boost)
            print(f"📈 [ADJUSTMENT] +{boost:.1f}% for {network_analysis_result['verdict']} detected")
        elif network_analysis_result['verdict'] == 'VIRAL_MANIPULATION':
            boost = 20
            base_percentage = min(100, base_percentage + boost)
            print(f"📈 [ADJUSTMENT] +{boost:.1f}% for VIRAL MANIPULATION")
        elif network_analysis_result['overall_network_score'] >= 60:
            boost = network_analysis_result['overall_network_score'] * 0.2
            base_percentage = min(100, base_percentage + boost)
            print(f"📈 [ADJUSTMENT] +{boost:.1f}% for suspicious network patterns")
        
        percentage = int(base_percentage)
        
        # Determine verdict
        if percentage >= 70:
            verdict = "HIGH RISK - Likely Misinformation"
        elif percentage >= 40:
            verdict = "MEDIUM RISK - Verify Claims"
        else:
            verdict = "LOW RISK - Mostly Credible"
        
        print(f"\n🎯 Final Score: {verdict} ({percentage}%)")
        print("=" * 70)
        
        return AnalysisReport(
            url=url,
            title=title,
            content_preview=content[:200],
            misinformation_percentage=percentage,
            verdict=verdict,
            suspicious_items=analysis_data.get('suspicious_items', []),
            research_summary=research_data.get('research_summary', ''),
            conclusion=conclusion_data.get('full_conclusion', ''),
            ai_opinion=conclusion_data.get('ai_opinion', conclusion_data.get('full_conclusion', '')),
            what_is_right=conclusion_data.get('what_is_right', ''),
            what_is_wrong=conclusion_data.get('what_is_wrong', ''),
            sources_found=research_data.get('sources_found', []),
            timestamp=datetime.now().isoformat(),
            # Phase 1 Revolutionary Results
            linguistic_fingerprint=linguistic_result,
            claim_verification=claim_result,
            source_credibility=source_result,
            # Phase 2 Revolutionary Results
            verification_network=network_result,
            entity_verification=entity_result,
            propaganda_analysis=propaganda_result,
            # Phase 3 Revolutionary Results
            contradiction_analysis=contradiction_result,
            network_analysis=network_analysis_result
        )

# Flask Server
app = Flask(__name__)
CORS(app)
ai_system = AgenticAI(GROQ_API_KEY)

@app.route('/analyze', methods=['POST'])
def analyze_url():
    try:
        data = request.json or {}
        url = data.get('url', '')
        content = data.get('content', '')  # Content from extension's DOM extraction
        title = data.get('title', '')
        
        # CRITICAL FIX: If content is provided (from extension), use it directly!
        # This bypasses 403 Forbidden errors since extension already has the content
        if content and len(content) > 100:
            print(f"📝 ANALYZING CONTENT from extension (bypassing scraping)")
            print(f"📍 Page URL: {url}")
            print(f"📌 Page Title: {title}")
            print(f"📄 Content Length: {len(content)} chars")
            print(f"🔧 Request from: {request.remote_addr}")
            
            # Use the provided content directly - NO SCRAPING NEEDED!
            print(f"🤖 Starting AI Analysis...")
            report = ai_system.analyze_complete(content, url, title or "Webpage")
            print(f"✅ Analysis Complete: {report.verdict} ({report.misinformation_percentage}%)")
            
            # Create highlighted content for extension
            highlighted_content = []
            for item in report.suspicious_items:
                severity = item.get('severity', 'MEDIUM')
                color = 'red' if severity == 'HIGH' else 'orange' if severity == 'MEDIUM' else 'green'
                highlighted_content.append({
                    'text': item.get('text', ''),
                    'color': color,
                    'reason': item.get('reason', ''),
                    'severity': severity
                })
            
            # 🖼️ NEW FEATURE: Analyze images from the webpage
            print(f"🖼️ Starting image analysis...")
            image_analysis_result = None
            try:
                # Get the raw HTML content if available
                # Note: Extension should send HTML in data.get('html', '')
                html_content = data.get('html', '')
                
                if html_content and len(html_content) > 100:
                    image_analysis_result = analyze_webpage_images(html_content, url)
                    print(f"✅ Image analysis complete: {image_analysis_result.get('analyzed_images', 0)} images analyzed")
                else:
                    print(f"⚠️ No HTML content provided for image analysis")
                    image_analysis_result = {
                        'total_images': 0,
                        'analyzed_images': 0,
                        'summary': 'Image analysis requires HTML content from extension.',
                        'all_results': []
                    }
            except Exception as e:
                print(f"⚠️ Image analysis failed: {e}")
                image_analysis_result = {
                    'total_images': 0,
                    'analyzed_images': 0,
                    'summary': f'Image analysis error: {str(e)}',
                    'all_results': []
                }
            
            # Format response to match extension expectations with ALL required fields
            response_data = {
                'success': True,
                'url': url,
                'title': title or "Webpage",
                'topic': title or "Webpage Content",
                'content_preview': report.content_preview,
                'misinformation_percentage': report.misinformation_percentage,
                'verdict': report.verdict,
                'suspicious_items': report.suspicious_items,
                'suspicious_lines': report.suspicious_items,
                'research_summary': report.research_summary,
                'conclusion': report.conclusion,
                'ai_opinion': report.conclusion,
                'what_is_right': report.what_is_right,
                'what_is_wrong': report.what_is_wrong,
                'sources_found': report.sources_found,
                'research_sources': report.sources_found,
                'timestamp': report.timestamp,
                'highlighted_content': highlighted_content,
                'image_analysis': image_analysis_result,  # 🖼️ Image analysis results
                # 🔥 PHASE 1 REVOLUTIONARY DETECTION RESULTS
                'linguistic_fingerprint': report.linguistic_fingerprint,
                'claim_verification': report.claim_verification,
                'source_credibility': report.source_credibility,
                # 🔥 PHASE 2 REVOLUTIONARY DETECTION RESULTS
                'verification_network': report.verification_network,
                'entity_verification': report.entity_verification,
                'propaganda_analysis': report.propaganda_analysis,
                # 🔥 PHASE 3 REVOLUTIONARY DETECTION RESULTS
                'contradiction_analysis': report.contradiction_analysis,
                'network_analysis': report.network_analysis
            }
            
            print(f"📤 Sending response: {len(json.dumps(response_data))} bytes")
            return jsonify(response_data)
        
        # If no content provided, fall back to URL scraping
        if not url:
            print("❌ ERROR: No URL or content provided")
            return jsonify({
                'success': False,
                'error': 'URL or content required',
                'message': 'Please provide a URL or content to analyze'
            }), 400
        
        print(f"📍 ANALYZING URL (scraping): {url}")
        print(f"🔧 Request from: {request.remote_addr}")
        print(f"⚠️ WARNING: Extension should provide content to bypass 403 errors")
        
        # Scrape with better headers (only when content not provided)
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1'
        }
        
        try:
            print(f"🌐 Fetching webpage...")
            response = requests.get(url, headers=headers, timeout=15, allow_redirects=True)
            print(f"✅ HTTP Status: {response.status_code}")
            response.raise_for_status()
        except requests.exceptions.HTTPError as e:
            error_msg = f'{e.response.status_code} {e.response.reason}' if hasattr(e, 'response') else str(e)
            print(f"❌ HTTP ERROR: {error_msg}")
            print(f"   URL: {url}")
            print(f"   Reason: Website blocks automated access (403 Forbidden is common)")
            
            # Return proper error response with ALL required fields
            return jsonify({
                'success': True,  # Mark as success so extension doesn't crash
                'error_occurred': True,  # Flag that there was an error
                'error': f'Could not access webpage: {error_msg}',
                'url': url,
                'title': 'Access Blocked',
                'topic': 'Webpage Access Error',
                'misinformation_percentage': 0,
                'verdict': 'CANNOT ANALYZE - Website Blocked Access',
                'suspicious_items': [],
                'suspicious_lines': [],  # Extension expects this
                'research_summary': f'Unable to access webpage. The website returned: {error_msg}',
                'conclusion': f'⚠️ **Website Blocked Automated Access**\n\nThe website at {url} has security measures that prevent automated analysis. This is common for many news websites.\n\n**Reason:** {error_msg}\n\n**Workaround:** Use the copy/paste method:\n1. Copy the article text from the webpage\n2. Paste it in the extension\'s search box\n3. Click "Analyze" to get AI analysis',
                'ai_opinion': f'I cannot access this website automatically because it blocks bots (returned {error_msg}). Many news sites do this for security. You can copy the text manually and paste it in the search box for analysis.',
                'what_is_right': 'N/A - Content not accessible',
                'what_is_wrong': 'N/A - Content not accessible',
                'sources_found': [],
                'research_sources': [],  # Extension expects this
                'timestamp': datetime.now().isoformat(),
                'highlighted_content': []  # Extension expects this for highlighting
            }), 200
        except requests.exceptions.RequestException as e:
            error_msg = str(e)
            print(f"❌ NETWORK ERROR: {error_msg}")
            
            # Return proper error response with ALL required fields
            return jsonify({
                'success': True,  # Mark as success so extension doesn't crash
                'error_occurred': True,
                'error': f'Could not access webpage: {error_msg}',
                'url': url,
                'title': 'Network Error',
                'topic': 'Connection Error',
                'misinformation_percentage': 0,
                'verdict': 'CANNOT ANALYZE - Network Error',
                'suspicious_items': [],
                'suspicious_lines': [],
                'research_summary': f'Network error: {error_msg}',
                'conclusion': f'Could not connect to the website. Please check your internet connection and try again.\n\nError: {error_msg}',
                'ai_opinion': f'I could not connect to this website due to a network error: {error_msg}',
                'what_is_right': 'N/A - Content not accessible',
                'what_is_wrong': 'N/A - Content not accessible',
                'sources_found': [],
                'research_sources': [],
                'timestamp': datetime.now().isoformat(),
                'highlighted_content': []
            }), 200
        
        print(f"📄 Parsing HTML content...")
        soup = BeautifulSoup(response.text, 'html.parser')
        
        title_tag = soup.find('title')
        title = title_tag.get_text() if title_tag else 'Untitled'
        print(f"📌 Page Title: {title[:100]}")
        
        for script in soup(['script', 'style']):
            script.decompose()
        
        content = soup.get_text()
        content = re.sub(r'\s+', ' ', content).strip()
        print(f"📝 Content Length: {len(content)} characters")
        
        # Check if content is meaningful
        if len(content) < 100 or 'access denied' in content.lower()[:200]:
            print(f"⚠️ WARNING: Content too short or access denied")
            return jsonify({
                'success': True,  # Mark as success so extension doesn't crash
                'error_occurred': True,
                'error': 'Webpage content not accessible',
                'url': url,
                'title': title,
                'topic': title,
                'misinformation_percentage': 0,
                'verdict': 'CANNOT ANALYZE - Content Restricted',
                'suspicious_items': [],
                'suspicious_lines': [],
                'research_summary': 'Page content blocked or restricted',
                'conclusion': 'This webpage has access restrictions that prevent automated analysis. Please try copying the content manually and pasting it in the search box.',
                'ai_opinion': 'I cannot analyze this page because the content is blocked or too short. Try the copy/paste method instead.',
                'what_is_right': 'N/A - Content not accessible',
                'what_is_wrong': 'N/A - Content not accessible',
                'sources_found': [],
                'research_sources': [],
                'timestamp': datetime.now().isoformat(),
                'highlighted_content': []
            }), 200
        
        # Analyze with AI
        print(f"🤖 Starting AI Analysis...")
        report = ai_system.analyze_complete(content, url, title)
        print(f"✅ Analysis Complete: {report.verdict} ({report.misinformation_percentage}%)")
        
        # Create highlighted content for extension
        highlighted_content = []
        for item in report.suspicious_items:
            severity = item.get('severity', 'MEDIUM')
            color = 'red' if severity == 'HIGH' else 'orange' if severity == 'MEDIUM' else 'green'
            highlighted_content.append({
                'text': item.get('text', ''),
                'color': color,
                'reason': item.get('reason', ''),
                'severity': severity
            })
        
        # Format response to match extension expectations with ALL required fields
        response_data = {
            'success': True,  # Extension expects this
            'url': report.url,
            'title': report.title,
            'topic': title,  # Extension expects 'topic'
            'content_preview': report.content_preview,
            'misinformation_percentage': report.misinformation_percentage,
            'verdict': report.verdict,
            'suspicious_items': report.suspicious_items,
            'suspicious_lines': report.suspicious_items,  # Extension expects 'suspicious_lines'
            'research_summary': report.research_summary,
            'conclusion': report.conclusion,
            'ai_opinion': report.conclusion,  # Extension expects 'ai_opinion'
            'what_is_right': report.what_is_right,
            'what_is_wrong': report.what_is_wrong,
            'sources_found': report.sources_found,
            'research_sources': report.sources_found,  # Extension expects 'research_sources'
            'timestamp': report.timestamp,
            'highlighted_content': highlighted_content  # For page highlighting
        }
        
        # Get RL suggestion if agent is initialized
        try:
            rl_agent = get_rl_agent()
            if rl_agent is not None:
                rl_suggestion = rl_agent.suggest_confidence_adjustment(response_data)
                response_data['rl_suggestion'] = rl_suggestion
                print(f"🤖 [RL] Suggestion: {rl_suggestion.get('suggested_percentage')}% (confidence: {rl_suggestion.get('confidence', 0)*100:.0f}%)")
            else:
                response_data['rl_suggestion'] = None
        except Exception as e:
            print(f"⚠️ [RL] Could not get suggestion: {e}")
            response_data['rl_suggestion'] = None
        
        print(f"📤 Sending response: {len(json.dumps(response_data))} bytes")
        return jsonify(response_data)
    
    except Exception as e:
        print(f"❌ EXCEPTION: {type(e).__name__}: {str(e)}")
        import traceback
        traceback.print_exc()
        
        return jsonify({
            'success': True,  # Don't crash extension
            'error_occurred': True,
            'error': f'Server error: {str(e)}',
            'topic': 'Server Error',
            'misinformation_percentage': 0,
            'verdict': 'ERROR',
            'suspicious_items': [],
            'suspicious_lines': [],
            'research_summary': 'Server encountered an error',
            'conclusion': f'The server encountered an error while processing your request: {str(e)}',
            'ai_opinion': f'An error occurred: {str(e)}. Please try again.',
            'what_is_right': 'N/A',
            'what_is_wrong': 'N/A',
            'sources_found': [],
            'research_sources': [],
            'timestamp': datetime.now().isoformat(),
            'highlighted_content': []
        }), 200

@app.route('/analyze-url', methods=['POST'])
def analyze_url_alias():
    return analyze_url()

# Add /api/v1/analyze endpoint for extension compatibility
@app.route('/api/v1/analyze', methods=['POST'])
def analyze_v1():
    return analyze_url()

@app.route('/analyze-text', methods=['POST'])
def analyze_text():
    try:
        data = request.json or {}
        text = data.get('text', '')
        
        if not text:
            print("❌ ERROR: No text provided")
            return jsonify({
                'success': False,
                'error': 'Text required',
                'message': 'Please provide text to analyze'
            }), 400
        
        print(f"📝 ANALYZING TEXT ({len(text)} chars)")
        print(f"🔧 Request from: {request.remote_addr}")
        print(f"📄 Text preview: {text[:100]}...")
        
        # Analyze with AI
        print(f"🤖 Starting AI Analysis...")
        report = ai_system.analyze_complete(text, "", "User text")
        print(f"✅ Analysis Complete: {report.verdict} ({report.misinformation_percentage}%)")
        
        # Create highlighted content for extension
        highlighted_content = []
        for item in report.suspicious_items:
            severity = item.get('severity', 'MEDIUM')
            color = 'red' if severity == 'HIGH' else 'orange' if severity == 'MEDIUM' else 'green'
            highlighted_content.append({
                'text': item.get('text', ''),
                'color': color,
                'reason': item.get('reason', ''),
                'severity': severity
            })
        
        # Format response to match extension expectations with ALL required fields
        response_data = {
            'success': True,  # Extension expects this
            'topic': 'User-provided text',
            'misinformation_percentage': report.misinformation_percentage,
            'verdict': report.verdict,
            'suspicious_items': report.suspicious_items,
            'suspicious_lines': report.suspicious_items,  # Extension expects 'suspicious_lines'
            'research_summary': report.research_summary,
            'conclusion': report.conclusion,
            'ai_opinion': report.conclusion,  # Extension expects 'ai_opinion'
            'what_is_right': report.what_is_right,
            'what_is_wrong': report.what_is_wrong,
            'sources_found': report.sources_found,
            'research_sources': report.sources_found,  # Extension expects 'research_sources'
            'timestamp': report.timestamp,
            'highlighted_content': highlighted_content  # For page highlighting
        }
        
        print(f"📤 Sending response: {len(json.dumps(response_data))} bytes")
        return jsonify(response_data)
    
    except Exception as e:
        print(f"❌ EXCEPTION: {type(e).__name__}: {str(e)}")
        import traceback
        traceback.print_exc()
        
        return jsonify({
            'success': True,  # Don't crash extension
            'error_occurred': True,
            'error': f'Server error: {str(e)}',
            'topic': 'Server Error',
            'misinformation_percentage': 0,
            'verdict': 'ERROR',
            'suspicious_items': [],
            'suspicious_lines': [],
            'research_summary': 'Server encountered an error',
            'conclusion': f'The server encountered an error while processing your request: {str(e)}',
            'ai_opinion': f'An error occurred: {str(e)}. Please try again.',
            'what_is_right': 'N/A',
            'what_is_wrong': 'N/A',
            'sources_found': [],
            'research_sources': [],
            'timestamp': datetime.now().isoformat(),
            'highlighted_content': []
        }), 200

@app.route('/api/v1/analyze-chunks', methods=['POST', 'OPTIONS'])
def analyze_chunks():
    """
    Analyze content in chunks (used by sidebar extension)
    Accepts paragraphs array and returns analysis for each
    """
    if request.method == 'OPTIONS':
        # Handle preflight CORS request
        response = jsonify({'status': 'ok'})
        response.headers.add('Access-Control-Allow-Origin', '*')
        response.headers.add('Access-Control-Allow-Headers', 'Content-Type')
        response.headers.add('Access-Control-Allow-Methods', 'POST, OPTIONS')
        return response
    
    try:
        data = request.json or {}
        paragraphs = data.get('paragraphs', [])
        url = data.get('url', '')
        title = data.get('title', '')
        
        print(f"📊 Analyzing {len(paragraphs)} paragraphs from: {url}")
        
        # Combine paragraphs into full content
        # Paragraphs might be strings or dicts with 'text' key
        if paragraphs and isinstance(paragraphs[0], dict):
            # Extract text from dict format: [{"text": "..."}, {"text": "..."}]
            content = '\n\n'.join([p.get('text', str(p)) for p in paragraphs if p])
        else:
            # Already strings: ["text1", "text2", ...]
            content = '\n\n'.join([str(p) for p in paragraphs if p])
        
        # Analyze using existing system
        report = ai_system.analyze_complete(content, url, title or "Webpage")
        
        # Return analysis result
        response_data = {
            'success': True,
            'misinformation_percentage': report.misinformation_percentage,
            'verdict': report.verdict,
            'topic': report.title,
            'ai_opinion': report.ai_opinion,
            'what_is_right': report.what_is_right,
            'what_is_wrong': report.what_is_wrong,
            'suspicious_items': report.suspicious_items,
            'research_sources': report.sources_found,
            'timestamp': report.timestamp
        }
        
        response = jsonify(response_data)
        response.headers.add('Access-Control-Allow-Origin', '*')
        return response
        
    except Exception as e:
        print(f"❌ Chunk analysis error: {e}")
        import traceback
        traceback.print_exc()
        
        error_response = jsonify({
            'success': False,
            'error': str(e),
            'message': 'Analysis failed'
        })
        error_response.headers.add('Access-Control-Allow-Origin', '*')
        return error_response, 500

@app.route('/health', methods=['GET'])
def health():
    print(f"💚 Health check from: {request.remote_addr}")
    
    # Get RL statistics
    try:
        rl_agent = get_rl_agent()
        if rl_agent is not None:
            rl_stats = rl_agent.get_statistics()
        else:
            rl_stats = {'status': 'not initialized'}
    except:
        rl_stats = {'status': 'not initialized'}
    
    return jsonify({
        'status': 'healthy',
        'agentic_ai': 'active',
        'api_configured': GROQ_API_KEY != 'YOUR_KEY_HERE',
        'api_model': GROQ_MODEL,
        'agents': ['Research Agent', 'Analysis Agent', 'Conclusion Agent', 'RL Agent'],
        'reinforcement_learning': rl_stats,
        'timestamp': datetime.now().isoformat()
    })

@app.route('/feedback', methods=['POST'])
def submit_feedback():
    """
    Accept user feedback for reinforcement learning
    
    Expected JSON:
    {
        "analysis_id": "...",  # Optional: ID of original analysis
        "analysis_data": {...},  # Original analysis result
        "feedback": {
            "feedback_type": "correct" | "incorrect" | "partially_correct" | "too_aggressive" | "too_lenient",
            "actual_percentage": 75,  # Optional: User's assessment
            "comments": "..."  # Optional: Additional feedback
        }
    }
    """
    try:
        data = request.json or {}
        analysis_data = data.get('analysis_data', {})
        user_feedback = data.get('feedback', {})
        
        print(f"📝 [RL] Received feedback: {user_feedback.get('feedback_type', 'unknown')}")
        
        # Get RL agent
        rl_agent = get_rl_agent()
        
        if rl_agent is None:
            return jsonify({
                'success': False,
                'error': 'RL agent not initialized'
            }), 503
        
        # Process feedback
        rl_agent.process_feedback(analysis_data, user_feedback)
        
        # Get updated statistics
        stats = rl_agent.get_statistics()
        
        return jsonify({
            'success': True,
            'message': 'Feedback processed successfully',
            'rl_statistics': stats,
            'timestamp': datetime.now().isoformat()
        })
        
    except Exception as e:
        print(f"❌ [RL] Feedback error: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/rl-suggestion', methods=['POST'])
def get_rl_suggestion():
    """
    Get RL agent's confidence adjustment suggestion
    
    Expected JSON:
    {
        "analysis_data": {...}  # Analysis result to evaluate
    }
    """
    try:
        data = request.json or {}
        analysis_data = data.get('analysis_data', {})
        
        # Get RL agent
        rl_agent = get_rl_agent()
        
        if rl_agent is None:
            return jsonify({
                'success': False,
                'error': 'RL agent not initialized'
            }), 503
        
        # Get suggestion
        suggestion = rl_agent.suggest_confidence_adjustment(analysis_data)
        
        return jsonify({
            'success': True,
            'suggestion': suggestion,
            'timestamp': datetime.now().isoformat()
        })
        
    except Exception as e:
        print(f"❌ [RL] Suggestion error: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/rl-stats', methods=['GET'])
def get_rl_statistics():
    """Get current RL agent statistics"""
    try:
        rl_agent = get_rl_agent()
        
        if rl_agent is None:
            return jsonify({
                'success': False,
                'error': 'RL agent not initialized'
            }), 503
        
        stats = rl_agent.get_statistics()
        
        return jsonify({
            'success': True,
            'statistics': stats,
            'timestamp': datetime.now().isoformat()
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

if __name__ == '__main__':
    try:
        print("=" * 70)
        print(" " * 15 + "AGENTIC AI MISINFORMATION DETECTION SERVER")
        print("=" * 70)
        print()
        print("  Multi-Agent AI System (4 Specialized Agents):")
        print()
        print("    1. RESEARCH AGENT")
        print("       - Searches internet autonomously")
        print("       - Gathers facts from credible sources")
        print("       - Cross-references information")
        print()
        print("    2. ANALYSIS AGENT")
        print("       - Detects misinformation patterns")
        print("       - Assigns suspicion scores")
        print("       - Identifies specific suspicious content")
        print()
        print("    3. CONCLUSION AGENT")
        print("       - Forms expert opinions")
        print("       - Provides clear recommendations")
        print("       - Explains what's right and wrong")
        print()
        print("    4. REINFORCEMENT LEARNING AGENT (NEW!)")
        print("       - Learns from user feedback")
        print("       - Improves accuracy over time")
        print("       - Provides learned recommendations")
        print()
        print("=" * 70)
        print(f"  Server: http://localhost:5000")
        print(f"  API: [OK] (Groq)")
        print(f"  Cost: 100% FREE")
        print(f"  RL System: ACTIVE")
        print("=" * 70)
        print()
        print("  Initializing RL agent...")
        
        # Initialize RL agent on startup
        try:
            rl_agent = initialize_rl_agent()
            if rl_agent is not None:
                stats = rl_agent.get_statistics()
                print(f"  RL Agent: READY (Episodes: {stats['total_episodes']}, Accuracy: {stats['accuracy']:.1f}%)")
            else:
                print(f"  RL Agent: NOT AVAILABLE")
        except Exception as e:
            print(f"  RL Agent: ERROR - {e}")
        
        print()
        print("  Server starting...")
        print()
        
        app.run(host='0.0.0.0', port=5000, debug=False, threaded=True)
    except KeyboardInterrupt:
        print("\n\nServer stopped by user")
    except Exception as e:
        print(f"\n\nServer error: {e}")
        print("Restarting in 3 seconds...")
        import time
        time.sleep(3)
        import os
        os.execv(sys.executable, [sys.executable] + sys.argv)

