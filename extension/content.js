/**
 * 🤖 AGENTIC AI MISINFORMATION DETECTOR - Content Script
 * Autonomously scans and analyzes web pages
 * Highlights suspicious content with color codes
 */

const SERVER_URL = 'http://localhost:5000';

// Auto-scan state
let autoScanEnabled = true;
let currentAnalysis = null;
let highlightOverlays = [];

console.log('🤖 Agentic AI Misinformation Detector loaded');

// ============= AUTO-SCAN FUNCTIONALITY =============

/**
 * Automatically scan page when loaded
 */
async function autoScanPage() {
    if (!autoScanEnabled) return;
    
    console.log('🔍 Auto-scanning page...');
    
    // Wait for page to fully load
    if (document.readyState !== 'complete') {
        window.addEventListener('load', () => autoScanPage());
        return;
    }
    
    // Extract content
    const content = extractPageContent();
    if (!content || content.length < 100) {
        console.log('⚠️ Not enough content to analyze');
        return;
    }
    
    // Send to agentic AI for analysis
    try {
        const analysis = await analyzeContent(content);
        currentAnalysis = analysis;
        
        // Store for popup
        chrome.storage.local.set({ lastAnalysis: analysis });
        
        // Show notification badge
        showAnalysisBadge(analysis);
        
        console.log('✅ Auto-scan complete:', analysis);
    } catch (error) {
        console.error('❌ Auto-scan failed:', error);
    }
}

/**
 * Extract meaningful content from page
 */
function extractPageContent() {
    // Remove scripts, styles, navigation
    const clone = document.body.cloneNode(true);
    const elementsToRemove = clone.querySelectorAll('script, style, nav, header, footer, aside, .ad, .advertisement');
    elementsToRemove.forEach(el => el.remove());
    
    // Extract text from paragraphs, articles, divs
    const contentElements = clone.querySelectorAll('p, article, section, div.content, div.article, main');
    let text = '';
    
    contentElements.forEach(el => {
        const elementText = el.textContent.trim();
        if (elementText.length > 50) {
            text += elementText + '\n\n';
        }
    });
    
    return text.trim();
}

/**
 * Send content to agentic AI server for analysis
 */
async function analyzeContent(content) {
    const url = window.location.href;
    const title = document.title;
    const html = document.documentElement.outerHTML;  // 🖼️ NEW: Get full HTML for image analysis
    
    console.log(`🌐 Sending analysis request to ${SERVER_URL}/analyze`);
    console.log(`📝 Content length: ${content.length} chars`);
    console.log(`🖼️ HTML length: ${html.length} chars`);
    console.log(`🔗 URL: ${url}`);
    
    try {
        const response = await fetch(`${SERVER_URL}/analyze`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ 
                content,  // Text content for misinformation analysis
                html,     // 🖼️ NEW: HTML for image extraction and analysis
                url, 
                title 
            })
        });
        
        console.log(`📡 Response status: ${response.status} ${response.statusText}`);
        
        if (!response.ok) {
            throw new Error(`Server error: ${response.status} ${response.statusText}`);
        }
        
        const data = await response.json();
        console.log('✅ Analysis received:', data);
        
        // 🖼️ NEW: Log image analysis results
        if (data.image_analysis) {
            console.log(`🖼️ Image Analysis: ${data.image_analysis.analyzed_images} images analyzed`);
            console.log(`   AI-Generated: ${data.image_analysis.ai_generated_count || 0}`);
            console.log(`   Real: ${data.image_analysis.real_images_count || 0}`);
        }
        
        return data;
    } catch (error) {
        console.error('❌ Analysis request failed:', error);
        throw error;
    }
}

/**
 * Show visual indicator of analysis results
 */
function showAnalysisBadge(analysis) {
    const percentage = analysis.misinformation_percentage || 0;
    
    // Create floating badge
    const badge = document.createElement('div');
    badge.id = 'agentic-ai-badge';
    badge.style.cssText = `
        position: fixed;
        top: 20px;
        right: 20px;
        background: ${percentage > 60 ? '#ff4444' : percentage > 30 ? '#ff9800' : '#4caf50'};
        color: white;
        padding: 12px 20px;
        border-radius: 25px;
        box-shadow: 0 4px 12px rgba(0,0,0,0.3);
        z-index: 999999;
        font-family: Arial, sans-serif;
        font-weight: bold;
        cursor: pointer;
        animation: slideIn 0.5s ease-out;
    `;
    badge.innerHTML = `
        🤖 Misinformation: ${percentage.toFixed(0)}%
        <br>
        <span style="font-size: 11px; font-weight: normal;">Click extension for details</span>
    `;
    
    // Add animation
    const style = document.createElement('style');
    style.textContent = `
        @keyframes slideIn {
            from { transform: translateX(400px); opacity: 0; }
            to { transform: translateX(0); opacity: 1; }
        }
    `;
    document.head.appendChild(style);
    
    document.body.appendChild(badge);
    
    // Auto-remove after 10 seconds
    setTimeout(() => {
        badge.style.animation = 'slideOut 0.5s ease-in';
        setTimeout(() => badge.remove(), 500);
    }, 10000);
}

// ============= HIGHLIGHT SUSPICIOUS CONTENT =============

/**
 * Highlight suspicious lines on the page with color coding
 * Green = Safe, Orange = Questionable, Red = High suspicion
 */
function highlightSuspiciousContent(analysis) {
    console.log('🎨 Starting highlight process...', analysis);
    
    if (!analysis) {
        console.warn('⚠️ No analysis data for highlighting');
        return;
    }
    
    // Clear previous highlights
    clearHighlights();
    
    // Get suspicious items from various possible fields
    const suspiciousItems = analysis.highlighted_content || 
                           analysis.suspicious_lines || 
                           analysis.suspicious_items || 
                           [];
    
    console.log(`🎨 Found ${suspiciousItems.length} items to highlight:`, suspiciousItems);
    
    if (suspiciousItems.length === 0) {
        console.warn('⚠️ No suspicious items to highlight');
        showHighlightNotification(0);
        return;
    }
    
    let highlightedCount = 0;
    
    // Find and highlight each suspicious text
    suspiciousItems.forEach((item, index) => {
        const text = item.text || '';
        const severity = item.severity || 'MEDIUM';
        const color = item.color || (severity === 'HIGH' ? 'red' : severity === 'MEDIUM' ? 'orange' : 'green');
        const reason = item.reason || 'Suspicious content';
        
        console.log(`🎨 [${index + 1}/${suspiciousItems.length}] Attempting to highlight:`);
        console.log(`    Severity: ${severity} | Color: ${color}`);
        console.log(`    Text (first 100 chars): "${text.substring(0, 100)}..."`);
        console.log(`    Text (full length): ${text.length} characters`);
        console.log(`    Reason: ${reason}`);
        
        // Only highlight suspicious content (not green/safe items)
        if (color !== 'green' && text.length > 10) {
            const found = highlightTextOnPage(text, color, reason);
            if (found) {
                highlightedCount++;
                console.log(`    ✅ Successfully highlighted!`);
            } else {
                console.warn(`    ❌ Could not find text on page`);
            }
        } else {
            console.log(`    ⏭️ Skipped (color=${color}, length=${text.length})`);
        }
    });
    
    console.log(`========================================`);
    console.log(`✅ Highlighting Complete: ${highlightedCount} out of ${suspiciousItems.length} items highlighted`);
    console.log(`========================================`);
    
    // Show summary notification
    if (highlightedCount > 0) {
        showHighlightNotification(highlightedCount);
    } else {
        console.warn('⚠️ No text was actually highlighted on the page');
        console.warn('💡 This usually means:');
        console.warn('   1. The suspicious text from analysis doesn\'t exactly match page text');
        console.warn('   2. The text might be in iframes or dynamically loaded');
        console.warn('   3. The text might have been modified after analysis');
        showHighlightNotification(0);
    }
}

/**
 * Find and highlight specific text on page (ONLY the suspicious text, not whole paragraph)
 * Returns true if text was found and highlighted
 */
function highlightTextOnPage(searchText, color, reason) {
    console.log(`🔍 Searching for specific text to highlight: "${searchText.substring(0, 100)}..."`);
    
    // Clean the search text
    const cleanSearchText = searchText.trim();
    if (cleanSearchText.length < 10) {
        console.warn('⚠️ Text too short to highlight reliably');
        return false;
    }
    
    // NEW APPROACH: Use advanced text node search to highlight ONLY the specific text
    let found = highlightSpecificText(cleanSearchText, color, reason);
    
    if (!found) {
        console.warn(`⚠️ Could not find specific text on page: "${cleanSearchText.substring(0, 50)}..."`);
    }
    
    return found;
}

/**
 * Highlight ONLY the specific suspicious text (not entire paragraphs)
 * Now with improved fuzzy matching and partial text highlighting
 */
function highlightSpecificText(searchText, color, reason) {
    console.log(`🔍 [HIGHLIGHT] Starting text search...`);
    console.log(`🔍 [HIGHLIGHT] Search text length: ${searchText.length} chars`);
    console.log(`🔍 [HIGHLIGHT] First 200 chars: "${searchText.substring(0, 200)}..."`);
    
    // Try multiple strategies to find the text
    let foundCount = 0;
    
    // Strategy 1: Exact match (try first 150 chars)
    const exactSnippet = searchText.substring(0, 150).trim();
    console.log(`🔍 [STRATEGY 1] Exact match with snippet: "${exactSnippet.substring(0, 50)}..."`);
    foundCount = findAndHighlightText(exactSnippet, color, reason, 'exact');
    
    if (foundCount > 0) {
        console.log(`✅ [STRATEGY 1] Found ${foundCount} matches using exact match`);
        return true;
    }
    
    // Strategy 2: Try multiple smaller chunks (first 50 chars, useful for short sentences)
    const shortSnippet = searchText.substring(0, 50).trim();
    if (shortSnippet.length >= 20) {
        console.log(`🔍 [STRATEGY 2] Short snippet: "${shortSnippet}"`);
        foundCount = findAndHighlightText(shortSnippet, color, reason, 'short');
        
        if (foundCount > 0) {
            console.log(`✅ [STRATEGY 2] Found ${foundCount} matches using short snippet`);
            return true;
        }
    }
    
    // Strategy 3: Try finding individual sentences
    const sentences = searchText.split(/[.!?]+/).map(s => s.trim()).filter(s => s.length > 30);
    console.log(`🔍 [STRATEGY 3] Trying ${sentences.length} individual sentences`);
    
    for (let i = 0; i < Math.min(sentences.length, 3); i++) {
        const sentence = sentences[i];
        console.log(`🔍 [STRATEGY 3.${i+1}] Trying sentence: "${sentence.substring(0, 50)}..."`);
        foundCount = findAndHighlightText(sentence, color, reason, `sentence-${i+1}`);
        
        if (foundCount > 0) {
            console.log(`✅ [STRATEGY 3.${i+1}] Found ${foundCount} matches`);
            return true;
        }
    }
    
    // Strategy 4: Fuzzy match with normalized text
    console.log(`🔍 [STRATEGY 4] Trying fuzzy match with normalized text`);
    foundCount = findAndHighlightTextFuzzy(searchText, color, reason);
    
    if (foundCount > 0) {
        console.log(`✅ [STRATEGY 4] Found ${foundCount} matches using fuzzy match`);
        return true;
    }
    
    console.warn(`❌ [HIGHLIGHT] All strategies failed to find text`);
    return false;
}

/**
 * Find and highlight text using TreeWalker
 */
function findAndHighlightText(searchSnippet, color, reason, strategy) {
    let foundCount = 0;
    
    // Walk through all text nodes in the document
    const walker = document.createTreeWalker(
        document.body,
        NodeFilter.SHOW_TEXT,
        {
            acceptNode: function(node) {
                // Skip script, style, and already highlighted elements
                if (node.parentElement.tagName === 'SCRIPT' ||
                    node.parentElement.tagName === 'STYLE' ||
                    node.parentElement.tagName === 'NOSCRIPT' ||
                    node.parentElement.hasAttribute('data-agentic-highlight')) {
                    return NodeFilter.FILTER_REJECT;
                }
                
                // Only accept text nodes with meaningful content
                if (node.nodeValue.trim().length < 10) {
                    return NodeFilter.FILTER_REJECT;
                }
                
                return NodeFilter.FILTER_ACCEPT;
            }
        },
        false
    );
    
    let textNodesToHighlight = [];
    let node;
    
    // Find all text nodes that contain our search text
    while (node = walker.nextNode()) {
        const nodeText = node.nodeValue;
        
        // Check if this text node contains the search snippet
        if (nodeText.includes(searchSnippet)) {
            console.log(`✓ [${strategy}] Found exact match in text node`);
            textNodesToHighlight.push(node);
        }
    }
    
    console.log(`🔍 [${strategy}] Found ${textNodesToHighlight.length} text nodes`);
    
    // Highlight each matching text node
    textNodesToHighlight.forEach(node => {
        try {
            const parentElement = node.parentElement;
            
            // Create a highlighted mark element
            const mark = document.createElement('mark');
            mark.className = 'agentic-ai-highlight';
            mark.setAttribute('data-agentic-highlight', 'true');
            mark.setAttribute('data-agentic-original-text', 'true');
            
            mark.style.cssText = `
                background-color: ${getHighlightColor(color)} !important;
                color: inherit !important;
                border-left: 4px solid ${getBorderColor(color)} !important;
                padding: 3px 6px !important;
                border-radius: 3px !important;
                cursor: help !important;
                display: inline !important;
                margin: 0 2px !important;
                font-weight: 500 !important;
                box-shadow: 0 1px 3px rgba(0,0,0,0.1) !important;
            `;
            
            mark.textContent = node.nodeValue;
            mark.title = `⚠️ ${reason}\n\nSeverity: ${color.toUpperCase()}\nClick extension for more details`;
            
            // Add pulsing animation for high risk
            if (color === 'red') {
                mark.style.animation = 'agentic-pulse 2s infinite';
            }
            
            // Replace the text node with the highlighted mark
            parentElement.replaceChild(mark, node);
            highlightOverlays.push(mark);
            foundCount++;
            
            console.log(`✅ [${strategy}] Highlighted text in <${parentElement.tagName}>`);
        } catch (e) {
            console.warn(`⚠️ [${strategy}] Could not highlight text node:`, e);
        }
    });
    
    return foundCount;
}

/**
 * Fuzzy text matching and highlighting (for when exact match fails)
 */
function findAndHighlightTextFuzzy(searchText, color, reason) {
    let foundCount = 0;
    const normalize = (text) => text.toLowerCase()
        .replace(/[^\w\s]/g, '')  // Remove punctuation
        .replace(/\s+/g, ' ')      // Normalize spaces
        .trim();
    
    const normalizedSearch = normalize(searchText.substring(0, 100));
    console.log(`🔍 [FUZZY] Normalized search: "${normalizedSearch.substring(0, 50)}..."`);
    
    // Find paragraphs that might contain similar text
    const paragraphs = document.body.querySelectorAll('p, div, span, h1, h2, h3, h4, h5, h6, li, td');
    
    paragraphs.forEach(el => {
        if (el.hasAttribute('data-agentic-highlight')) {
            return; // Skip already highlighted
        }
        
        const elText = el.textContent;
        if (elText.length < 20) return;
        
        const normalizedEl = normalize(elText);
        
        // Check if normalized text contains our search text (or vice versa)
        if (normalizedEl.includes(normalizedSearch) || normalizedSearch.includes(normalizedEl.substring(0, 50))) {
            console.log(`✓ [FUZZY] Found fuzzy match in <${el.tagName}>`);
            
            // Highlight the entire element
            const originalStyle = el.getAttribute('style') || '';
            el.setAttribute('data-original-style', originalStyle);
            el.setAttribute('data-agentic-highlight', 'true');
            el.style.cssText = `
                ${originalStyle}
                background-color: ${getHighlightColor(color)} !important;
                border-left: 4px solid ${getBorderColor(color)} !important;
                padding-left: 12px !important;
                margin: 5px 0 !important;
                border-radius: 3px !important;
            `;
            el.title = `⚠️ ${reason}\n\nSeverity: ${color.toUpperCase()}\n(Fuzzy match)\nClick extension for more details`;
            
            if (color === 'red') {
                el.style.animation = 'agentic-pulse 2s infinite';
            }
            
            highlightOverlays.push(el);
            foundCount++;
        }
    });
    
    console.log(`🔍 [FUZZY] Found ${foundCount} fuzzy matches`);
    return foundCount;
}

/**
 * Fuzzy matching to find similar text (handles minor variations)
 */
function fuzzyMatch(text1, text2) {
    // Normalize both texts
    const normalize = (text) => text.toLowerCase().replace(/[^\w\s]/g, '').replace(/\s+/g, ' ').trim();
    
    const normalized1 = normalize(text1);
    const normalized2 = normalize(text2);
    
    // Check if one contains the other
    if (normalized1.length > 20 && normalized2.length > 20) {
        const snippet1 = normalized1.substring(0, 50);
        const snippet2 = normalized2.substring(0, 50);
        
        return normalized1.includes(snippet2) || normalized2.includes(snippet1);
    }
    
    return false;
}



function getHighlightColor(color) {
    switch(color) {
        case 'red': return 'rgba(255, 68, 68, 0.25)';
        case 'orange': return 'rgba(255, 152, 0, 0.20)';
        case 'green': return 'rgba(76, 175, 80, 0.15)';
        default: return 'rgba(255, 152, 0, 0.20)';
    }
}

function getBorderColor(color) {
    switch(color) {
        case 'red': return '#ff4444';
        case 'orange': return '#ff9800';
        case 'green': return '#4caf50';
        default: return '#ff9800';
    }
}

/**
 * Clear all highlights
 */
function clearHighlights() {
    console.log(`🧹 Clearing ${highlightOverlays.length} highlights...`);
    
    highlightOverlays.forEach(element => {
        if (element && element.parentNode) {
            // Restore original style if it was an element highlight
            const originalStyle = element.getAttribute('data-original-style');
            if (originalStyle !== null) {
                element.style.cssText = originalStyle;
                element.removeAttribute('data-agentic-highlight');
                element.removeAttribute('data-original-style');
                element.removeAttribute('title');
            } else {
                // It was a text node replacement, restore text
                const textNode = document.createTextNode(element.textContent);
                element.parentNode.replaceChild(textNode, element);
            }
        }
    });
    
    // Remove any remaining marked elements
    document.querySelectorAll('[data-agentic-highlight="true"]').forEach(el => {
        const originalStyle = el.getAttribute('data-original-style');
        if (originalStyle !== null) {
            el.style.cssText = originalStyle;
            el.removeAttribute('data-agentic-highlight');
            el.removeAttribute('data-original-style');
        }
    });
    
    highlightOverlays = [];
    console.log('✅ All highlights cleared');
}

/**
 * Show notification about highlights
 */
function showHighlightNotification(count) {
    const notification = document.createElement('div');
    notification.id = 'agentic-highlight-notification';
    notification.style.cssText = `
        position: fixed;
        bottom: 20px;
        right: 20px;
        background: ${count > 0 ? 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)' : '#999'};
        color: white;
        padding: 16px 24px;
        border-radius: 12px;
        box-shadow: 0 6px 20px rgba(0,0,0,0.4);
        z-index: 999999;
        font-family: Arial, sans-serif;
        max-width: 300px;
        animation: slideInFromBottom 0.5s ease-out;
    `;
    
    if (count > 0) {
        notification.innerHTML = `
            <strong>🎨 ${count} Suspicious Section${count > 1 ? 's' : ''} Highlighted</strong>
            <br>
            <span style="font-size: 13px; margin-top: 8px; display: block;">
                🔴 Red = High risk<br>
                🟠 Orange = Medium risk<br>
                <br>
                Scroll to see highlighted sections!
            </span>
        `;
    } else {
        notification.innerHTML = `
            <strong>ℹ️ No Highlights Found</strong>
            <br>
            <span style="font-size: 13px; margin-top: 8px; display: block;">
                Either the page is safe, or the suspicious text couldn't be located on the page.
            </span>
        `;
    }
    
    // Add slide-in animation
    const animStyle = document.createElement('style');
    animStyle.textContent = `
        @keyframes slideInFromBottom {
            from { transform: translateY(100px); opacity: 0; }
            to { transform: translateY(0); opacity: 1; }
        }
    `;
    document.head.appendChild(animStyle);
    
    document.body.appendChild(notification);
    
    setTimeout(() => {
        notification.style.animation = 'slideInFromBottom 0.5s ease-in reverse';
        setTimeout(() => notification.remove(), 500);
    }, count > 0 ? 8000 : 5000);
}

// ============= MESSAGE HANDLERS =============

/**
 * Listen for messages from popup/background
 */
chrome.runtime.onMessage.addListener((request, sender, sendResponse) => {
    console.log('📨 Message received:', request.action);
    
    if (request.action === 'scanPage') {
        // Manual scan triggered from popup
        autoScanPage().then(() => {
            sendResponse({ success: true, analysis: currentAnalysis });
        }).catch(error => {
            sendResponse({ success: false, error: error.message });
        });
        return true; // Async response
    }
    
    if (request.action === 'highlightSuspicious') {
        // Highlight suspicious lines
        if (currentAnalysis) {
            highlightSuspiciousContent(currentAnalysis);
            sendResponse({ success: true });
        } else {
            sendResponse({ success: false, error: 'No analysis available' });
        }
        return true;
    }
    
    if (request.action === 'clearHighlights') {
        clearHighlights();
        sendResponse({ success: true });
        return true;
    }
    
    if (request.action === 'getAnalysis') {
        sendResponse({ analysis: currentAnalysis });
        return true;
    }
    
    if (request.action === 'analyzeText') {
        // Analyze custom text from popup
        const text = request.text;
        analyzeCustomText(text).then(analysis => {
            sendResponse({ success: true, analysis });
        }).catch(error => {
            sendResponse({ success: false, error: error.message });
        });
        return true;
    }
    
    if (request.action === 'analyzeUrl') {
        // Analyze custom URL from popup
        const url = request.url;
        analyzeCustomUrl(url).then(analysis => {
            sendResponse({ success: true, analysis });
        }).catch(error => {
            sendResponse({ success: false, error: error.message });
        });
        return true;
    }
});

/**
 * Analyze custom text
 */
async function analyzeCustomText(text) {
    const response = await fetch(`${SERVER_URL}/analyze-text`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ text })
    });
    
    if (!response.ok) {
        throw new Error(`Server error: ${response.status}`);
    }
    
    return await response.json();
}

/**
 * Analyze custom URL
 */
async function analyzeCustomUrl(url) {
    const response = await fetch(`${SERVER_URL}/analyze-url`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ url })
    });
    
    if (!response.ok) {
        throw new Error(`Server error: ${response.status}`);
    }
    
    return await response.json();
}

// ============= INITIALIZATION =============

/**
 * Initialize extension on page load
 */
function initialize() {
    console.log('🚀 Agentic AI Detector initializing...');
    
    // Add CSS animations for highlights
    const style = document.createElement('style');
    style.id = 'agentic-ai-styles';
    style.textContent = `
        @keyframes agentic-pulse {
            0%, 100% { 
                box-shadow: 0 0 0 0 rgba(255, 68, 68, 0.7);
            }
            50% { 
                box-shadow: 0 0 20px 10px rgba(255, 68, 68, 0);
            }
        }
        
        [data-agentic-highlight="true"]:hover {
            filter: brightness(0.95);
            transform: scale(1.01);
        }
        
        .agentic-ai-highlight:hover {
            filter: brightness(0.9);
        }
    `;
    document.head.appendChild(style);
    
    // Load settings
    chrome.storage.local.get(['autoScanEnabled'], (result) => {
        autoScanEnabled = result.autoScanEnabled !== false; // Default: true
        
        if (autoScanEnabled) {
            // Start auto-scan after a delay
            setTimeout(() => autoScanPage(), 2000);
        }
    });
}

// Start when page is ready
if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', initialize);
} else {
    initialize();
}
