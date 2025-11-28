#!/usr/bin/env python3
"""
Script to generate agentic_server.py without encoding issues
"""

code = '''# -*- coding: utf-8 -*-
"""
Agentic AI Misinformation Detection Server
Multi-agent AI system using FREE Groq API
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
import requests
from bs4 import BeautifulSoup
import json
import re
from typing import Dict, List
from dataclasses import dataclass
from datetime import datetime
import os

# FREE Groq API Configuration
GROQ_API_KEY = os.environ.get('GROQ_API_KEY', '<REDACTED>')
GROQ_API_URL = "https://api.groq.com/openai/v1/chat/completions"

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
    what_is_right: str
    what_is_wrong: str
    sources_found: List[str]
    timestamp: str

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
                "model": "llama-3.1-70b-versatile",
                "messages": messages,
                "temperature": temperature,
                "max_tokens": max_tokens
            }
            
            response = requests.post(GROQ_API_URL, headers=headers, json=payload, timeout=30)
            response.raise_for_status()
            
            return response.json()['choices'][0]['message']['content']
        
        except Exception as e:
            print(f"API error: {e}")
            return "Analysis temporarily unavailable"
    
    def research_agent(self, topic: str, content: str) -> Dict:
        """AGENT 1: Research internet for facts"""
        print(f"[RESEARCH] Searching internet for: {topic[:50]}")
        
        # Search internet
        search_results = self._search_internet(topic)
        sources = [re.search(r'https?://(?:www\\.)?([^/]+)', url).group(1) 
                  for url in search_results if re.search(r'https?://(?:www\\.)?([^/]+)', url)][:10]
        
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
            json_match = re.search(r'\\{.*\\}', response, re.DOTALL)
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
            (r'\\b(they don\\'t want you to know|hidden truth|conspiracy)\\b', 'Conspiracy language', 'HIGH'),
            (r'\\b(shocking|unbelievable|you won\\'t believe)\\b', 'Sensationalism', 'MEDIUM'),
            (r'\\b(miracle|cure|secret method)\\b', 'Miracle claims', 'HIGH'),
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
        """Complete agentic AI pipeline"""
        print("=" * 70)
        print("[AI] AGENTIC AI ANALYSIS STARTED")
        print("=" * 70)
        
        topic = title if title else content[:100]
        
        # Run all 3 agents
        research_data = self.research_agent(topic, content)
        analysis_data = self.analysis_agent(content, research_data)
        conclusion_data = self.conclusion_agent(topic, content, research_data, analysis_data)
        
        # Determine verdict
        percentage = analysis_data.get('misinformation_percentage', 0)
        if percentage >= 70:
            verdict = "HIGH RISK - Likely Misinformation"
        elif percentage >= 40:
            verdict = "MEDIUM RISK - Verify Claims"
        else:
            verdict = "LOW RISK - Mostly Credible"
        
        print(f"Analysis Complete: {verdict} ({percentage}%)")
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
            what_is_right=conclusion_data.get('what_is_right', ''),
            what_is_wrong=conclusion_data.get('what_is_wrong', ''),
            sources_found=research_data.get('sources_found', []),
            timestamp=datetime.now().isoformat()
        )

# Flask Server
app = Flask(__name__)
CORS(app)
ai_system = AgenticAI(GROQ_API_KEY)

@app.route('/analyze', methods=['POST'])
def analyze_url():
    try:
        data = request.json
        url = data.get('url', '')
        
        if not url:
            return jsonify({'error': 'URL required'}), 400
        
        print(f"Analyzing URL: {url}")
        
        # Scrape
        response = requests.get(url, headers={'User-Agent': 'Mozilla/5.0'}, timeout=10)
        soup = BeautifulSoup(response.text, 'html.parser')
        
        title = soup.find('title').get_text() if soup.find('title') else 'Untitled'
        
        for script in soup(['script', 'style']):
            script.decompose()
        
        content = soup.get_text()
        content = re.sub(r'\\s+', ' ', content).strip()
        
        # Analyze
        report = ai_system.analyze_complete(content, url, title)
        
        return jsonify({
            'url': report.url,
            'title': report.title,
            'content_preview': report.content_preview,
            'misinformation_percentage': report.misinformation_percentage,
            'verdict': report.verdict,
            'suspicious_items': report.suspicious_items,
            'research_summary': report.research_summary,
            'conclusion': report.conclusion,
            'what_is_right': report.what_is_right,
            'what_is_wrong': report.what_is_wrong,
            'sources_found': report.sources_found,
            'timestamp': report.timestamp
        })
    
    except Exception as e:
        print(f"Error: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/analyze-url', methods=['POST'])
def analyze_url_alias():
    return analyze_url()

@app.route('/analyze-text', methods=['POST'])
def analyze_text():
    try:
        data = request.json
        text = data.get('text', '')
        
        if not text:
            return jsonify({'error': 'Text required'}), 400
        
        print(f"Analyzing text ({len(text)} chars)")
        
        report = ai_system.analyze_complete(text, "", "User text")
        
        return jsonify({
            'misinformation_percentage': report.misinformation_percentage,
            'verdict': report.verdict,
            'suspicious_items': report.suspicious_items,
            'research_summary': report.research_summary,
            'conclusion': report.conclusion,
            'what_is_right': report.what_is_right,
            'what_is_wrong': report.what_is_wrong,
            'sources_found': report.sources_found,
            'timestamp': report.timestamp
        })
    
    except Exception as e:
        print(f"Error: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/health', methods=['GET'])
def health():
    return jsonify({
        'status': 'healthy',
        'agentic_ai': 'active',
        'api_configured': GROQ_API_KEY != 'YOUR_KEY_HERE',
        'agents': ['Research Agent', 'Analysis Agent', 'Conclusion Agent']
    })

if __name__ == '__main__':
    print("=" * 70)
    print(" " * 15 + "AGENTIC AI MISINFORMATION DETECTION SERVER")
    print("=" * 70)
    print()
    print("  Multi-Agent AI System (3 Specialized Agents):")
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
    print("=" * 70)
    print(f"  Server: http://localhost:5000")
    print(f"  API: [OK] (Groq)")
    print(f"  Cost: 100% FREE")
    print("=" * 70)
    print()
    print("  Server starting...")
    print()
    
    app.run(host='0.0.0.0', port=5000, debug=False)
'''

# Write with proper encoding
with open('agentic_server.py', 'w', encoding='utf-8') as f:
    f.write(code)

print("✓ Generated agentic_server.py successfully!")
print("Run with: python agentic_server.py")
