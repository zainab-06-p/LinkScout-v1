/**
 * 🤖 AGENTIC AI MISINFORMATION DETECTOR - Popup Script
 * Handles user interactions and displays analysis results
 */

const SERVER_URL = 'http://localhost:5000';

// DOM Elements
const searchInput = document.getElementById('searchInput');
const analyzeBtn = document.getElementById('analyzeBtn');
const scanPageBtn = document.getElementById('scanPageBtn');
const highlightBtn = document.getElementById('highlightBtn');
const clearBtn = document.getElementById('clearBtn');
const resultsSection = document.getElementById('resultsSection');

// ============= EVENT LISTENERS =============

analyzeBtn.addEventListener('click', handleAnalyze);
scanPageBtn.addEventListener('click', handleScanPage);
highlightBtn.addEventListener('click', handleHighlight);
clearBtn.addEventListener('click', handleClearHighlights);

// ============= ANALYZE TEXT/URL =============

async function handleAnalyze() {
    const input = searchInput.value.trim();
    
    if (!input) {
        showError('Please enter text or URL');
        return;
    }
    
    showLoading('Analyzing with agentic AI...');
    
    try {
        let analysis;
        
        // Check if input is URL
        if (isURL(input)) {
            analysis = await analyzeURL(input);
        } else {
            analysis = await analyzeText(input);
        }
        
        displayResults(analysis);
        
        // Store for highlighting
        chrome.storage.local.set({ lastAnalysis: analysis });
        
    } catch (error) {
        showError(`Analysis failed: ${error.message}`);
    }
}

function isURL(str) {
    try {
        new URL(str);
        return true;
    } catch {
        return str.startsWith('http://') || str.startsWith('https://');
    }
}

async function analyzeText(text) {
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

async function analyzeURL(url) {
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

// ============= SCAN CURRENT PAGE =============

async function handleScanPage() {
    showLoading('Scanning page with agentic AI...');
    
    try {
        const [tab] = await chrome.tabs.query({ active: true, currentWindow: true });
        
        const response = await chrome.tabs.sendMessage(tab.id, { action: 'scanPage' });
        
        if (response && response.success && response.analysis) {
            displayResults(response.analysis);
        } else {
            showError('Could not scan page. Make sure you are on a webpage.');
        }
    } catch (error) {
        showError(`Scan failed: ${error.message}`);
    }
}

// ============= HIGHLIGHT SUSPICIOUS CONTENT =============

async function handleHighlight() {
    try {
        const [tab] = await chrome.tabs.query({ active: true, currentWindow: true });
        
        // First, try to get existing analysis
        let response = await chrome.tabs.sendMessage(tab.id, { action: 'getAnalysis' });
        
        // If no analysis exists, trigger scan first
        if (!response || !response.analysis) {
            showLoading('Scanning page first...');
            response = await chrome.tabs.sendMessage(tab.id, { action: 'scanPage' });
            
            // Wait a moment for analysis to complete
            await new Promise(resolve => setTimeout(resolve, 1000));
        }
        
        // Now highlight
        const highlightResponse = await chrome.tabs.sendMessage(tab.id, { action: 'highlightSuspicious' });
        
        if (highlightResponse && highlightResponse.success) {
            showSuccess('✅ Suspicious content highlighted on page!');
        } else {
            showError('Could not highlight. Please try scanning again.');
        }
    } catch (error) {
        showError(`Highlighting failed: ${error.message}`);
    }
}

async function handleClearHighlights() {
    try {
        const [tab] = await chrome.tabs.query({ active: true, currentWindow: true });
        
        await chrome.tabs.sendMessage(tab.id, { action: 'clearHighlights' });
        showSuccess('✅ Highlights cleared');
    } catch (error) {
        showError(`Clear failed: ${error.message}`);
    }
}

// ============= DISPLAY RESULTS =============

function displayResults(analysis) {
    console.log('📊 Displaying results:', analysis);
    
    if (!analysis) {
        showError('No analysis data received');
        return;
    }
    
    // Check if server returned an error
    if (analysis.error_occurred && analysis.error) {
        showError(analysis.conclusion || analysis.error);
        return;
    }
    
    // Validate we have success flag
    if (analysis.success === false) {
        showError(analysis.error || analysis.message || 'Analysis failed');
        return;
    }
    
    const percentage = analysis.misinformation_percentage || 0;
    const topic = analysis.topic || 'Content Analysis';
    const suspiciousLines = analysis.suspicious_lines || analysis.suspicious_items || [];
    const aiOpinion = analysis.ai_opinion || analysis.conclusion || 'No opinion available';
    const whatRight = analysis.what_is_right || 'No information';
    const whatWrong = analysis.what_is_wrong || 'No information';
    const researchSources = analysis.research_sources || analysis.sources_found || [];
    
    console.log(`✅ Valid analysis: ${percentage}% misinformation, ${suspiciousLines.length} suspicious items`);
    
    // Build HTML
    let html = '';
    
    // Misinformation Percentage
    const percentageClass = percentage > 60 ? 'percentage-high' : percentage > 30 ? 'percentage-medium' : 'percentage-low';
    const percentageEmoji = percentage > 60 ? '🚨' : percentage > 30 ? '⚠️' : '✅';
    
    html += `
        <div class="misinfo-percentage">
            <div class="percentage-value ${percentageClass}">
                ${percentageEmoji} ${percentage.toFixed(0)}%
            </div>
            <div style="font-size: 13px; color: #666;">
                Misinformation Level
            </div>
        </div>
    `;
    
    // Topic
    html += `
        <div class="section">
            <div class="section-title">📌 Topic</div>
            <div class="section-content">${escapeHtml(topic)}</div>
        </div>
    `;
    
    // Tabs for different views
    const imageAnalysis = analysis.image_analysis || {};
    const imageCount = imageAnalysis.analyzed_images || 0;
    
    html += `
        <div class="tab-buttons">
            <button class="tab-btn active" data-tab="opinion">AI Opinion</button>
            <button class="tab-btn" data-tab="suspicious">Suspicious (${suspiciousLines.length})</button>
            <button class="tab-btn" data-tab="images">🖼️ Images (${imageCount})</button>
            <button class="tab-btn" data-tab="sources">Sources (${researchSources.length})</button>
        </div>
    `;
    
    // Tab Contents
    
    // AI Opinion Tab
    html += `<div class="tab-content active" id="tab-opinion">`;
    html += `
        <div class="section">
            <div class="section-title">🤖 AI's Research-Based Opinion</div>
            <div class="section-content" style="white-space: pre-wrap;">${formatAIOpinion(aiOpinion)}</div>
        </div>
    `;
    
    if (whatRight && whatRight !== 'No information' && whatRight !== 'N/A' && whatRight !== 'N/A - Content not accessible') {
        html += `
            <div class="section">
                <div class="section-title">✅ What is Correct</div>
                <div class="section-content">${formatMarkdown(whatRight)}</div>
            </div>
        `;
    }
    
    if (whatWrong && whatWrong !== 'No information' && whatWrong !== 'N/A' && whatWrong !== 'N/A - Content not accessible') {
        html += `
            <div class="section">
                <div class="section-title">❌ What is Wrong/Questionable</div>
                <div class="section-content">${formatMarkdown(whatWrong)}</div>
            </div>
        `;
    }
    html += `</div>`;
    
    // Suspicious Lines Tab
    html += `<div class="tab-content" id="tab-suspicious">`;
    if (suspiciousLines.length > 0) {
        suspiciousLines.forEach(item => {
            const severityClass = item.severity === 'HIGH' ? '' : item.severity === 'MEDIUM' ? 'medium' : 'low';
            const severityEmoji = item.severity === 'HIGH' ? '🔴' : item.severity === 'MEDIUM' ? '🟠' : '🟢';
            
            html += `
                <div class="suspicious-item ${severityClass}">
                    <div class="suspicious-text">"${escapeHtml(item.text || '')}"</div>
                    <div class="suspicious-reason">
                        ${severityEmoji} ${escapeHtml(item.reason || '')}
                    </div>
                    ${item.what_truth_says ? `<div style="margin-top: 8px; font-size: 12px; color: #4caf50;">
                        ✓ Truth: ${escapeHtml(item.what_truth_says)}
                    </div>` : ''}
                </div>
            `;
        });
    } else {
        html += `<div class="no-results">✅ No suspicious content detected!</div>`;
    }
    html += `</div>`;
    
    // 🖼️ NEW: Images Tab
    html += `<div class="tab-content" id="tab-images">`;
    if (imageCount > 0) {
        const aiGenCount = imageAnalysis.ai_generated_count || 0;
        const realCount = imageAnalysis.real_images_count || 0;
        const suspiciousImages = imageAnalysis.suspicious_images || [];
        
        // Summary
        html += `
            <div class="section">
                <div class="section-title">🖼️ Image Analysis Summary</div>
                <div class="section-content">
                    ${escapeHtml(imageAnalysis.summary || 'Analysis complete')}
                </div>
            </div>
        `;
        
        // Statistics
        html += `
            <div class="section">
                <div class="section-title">📊 Statistics</div>
                <div class="section-content" style="display: flex; gap: 15px;">
                    <div style="flex: 1; text-align: center; padding: 10px; background: #f5f5f5; border-radius: 6px;">
                        <div style="font-size: 24px; font-weight: bold; color: #667eea;">${imageCount}</div>
                        <div style="font-size: 11px; color: #666;">Total Analyzed</div>
                    </div>
                    <div style="flex: 1; text-align: center; padding: 10px; background: #ffebee; border-radius: 6px;">
                        <div style="font-size: 24px; font-weight: bold; color: #ff4444;">${aiGenCount}</div>
                        <div style="font-size: 11px; color: #666;">AI-Generated</div>
                    </div>
                    <div style="flex: 1; text-align: center; padding: 10px; background: #e8f5e9; border-radius: 6px;">
                        <div style="font-size: 24px; font-weight: bold; color: #4caf50;">${realCount}</div>
                        <div style="font-size: 11px; color: #666;">Real Photos</div>
                    </div>
                </div>
            </div>
        `;
        
        // Suspicious images
        if (suspiciousImages.length > 0) {
            html += `
                <div class="section">
                    <div class="section-title">⚠️ Suspicious AI-Generated Images</div>
                    <div class="section-content">
            `;
            
            suspiciousImages.forEach((img, idx) => {
                const confidence = img.ai_detection.confidence.toFixed(1);
                const verdict = img.ai_detection.verdict;
                
                html += `
                    <div style="margin-bottom: 15px; padding: 10px; background: #fff3cd; border-left: 4px solid #ff4444; border-radius: 4px;">
                        <div style="font-weight: bold; color: #856404; margin-bottom: 5px;">
                            Image ${img.index}: ${verdict}
                        </div>
                        <div style="font-size: 12px; margin-bottom: 8px;">
                            🎯 Confidence: ${confidence}%<br>
                            📐 Size: ${img.width}x${img.height}px
                        </div>
                        <div style="font-size: 11px; margin-bottom: 8px;">
                            <a href="${escapeHtml(img.url)}" target="_blank" style="color: #667eea; text-decoration: none;">
                                🔗 View Image
                            </a>
                        </div>
                        <div style="font-size: 11px;">
                            <strong>🔍 Verify with Reverse Search:</strong><br>
                            <a href="${img.reverse_search.search_engines['Google Images']}" target="_blank" style="color: #667eea; margin-right: 10px;">Google</a>
                            <a href="${img.reverse_search.search_engines['TinEye']}" target="_blank" style="color: #667eea; margin-right: 10px;">TinEye</a>
                            <a href="${img.reverse_search.search_engines['Yandex']}" target="_blank" style="color: #667eea;">Yandex</a>
                        </div>
                    </div>
                `;
            });
            
            html += `</div></div>`;
        }
        
        // All images
        if (imageAnalysis.all_results && imageAnalysis.all_results.length > 0) {
            html += `
                <div class="section">
                    <div class="section-title">📋 All Images</div>
                    <div class="section-content">
            `;
            
            imageAnalysis.all_results.forEach((img, idx) => {
                const verdict = img.ai_detection.verdict;
                const confidence = img.ai_detection.confidence.toFixed(1);
                const verdictColor = img.ai_detection.is_ai_generated ? '#ff4444' : '#4caf50';
                const verdictBg = img.ai_detection.is_ai_generated ? '#ffebee' : '#e8f5e9';
                
                html += `
                    <div style="margin-bottom: 10px; padding: 8px; background: ${verdictBg}; border-radius: 4px; font-size: 12px;">
                        <div style="font-weight: bold; color: ${verdictColor};">
                            ${img.index}. ${verdict} (${confidence}%)
                        </div>
                        <div style="font-size: 11px; color: #666; margin-top: 4px;">
                            ${img.width}x${img.height}px
                        </div>
                    </div>
                `;
            });
            
            html += `</div></div>`;
        }
        
    } else {
        html += `<div class="no-results">No images found or analyzed on this page.</div>`;
    }
    html += `</div>`;
    
    // Research Sources Tab
    html += `<div class="tab-content" id="tab-sources">`;
    if (researchSources.length > 0) {
        html += `<div class="section"><div class="section-title">🌐 Research Sources</div><div class="section-content">`;
        researchSources.forEach(source => {
            const sourceUrl = typeof source === 'string' ? source : (source.url || '#');
            const sourceTitle = typeof source === 'string' ? source : (source.title || source.source || 'Source');
            const sourceSnippet = typeof source === 'object' ? (source.snippet || '') : '';
            
            html += `
                <a href="${escapeHtml(sourceUrl)}" target="_blank" class="source-link">
                    📄 ${escapeHtml(sourceTitle)}
                    ${sourceSnippet ? `<div style="font-size: 11px; color: #999; margin-top: 4px;">
                        ${escapeHtml(sourceSnippet.substring(0, 100))}...
                    </div>` : ''}
                </a>
            `;
        });
        html += `</div></div>`;
    } else {
        html += `<div class="no-results">No research sources found</div>`;
    }
    html += `</div>`;
    
    resultsSection.innerHTML = html;
    
    // Add tab switching functionality
    document.querySelectorAll('.tab-btn').forEach(btn => {
        btn.addEventListener('click', () => {
            const tab = btn.dataset.tab;
            
            // Update buttons
            document.querySelectorAll('.tab-btn').forEach(b => b.classList.remove('active'));
            btn.classList.add('active');
            
            // Update content
            document.querySelectorAll('.tab-content').forEach(c => c.classList.remove('active'));
            document.getElementById(`tab-${tab}`).classList.add('active');
        });
    });
    
    // Show RL suggestion if available
    if (analysis.rl_suggestion) {
        displayRLSuggestion(analysis.rl_suggestion);
    }
    
    // Show feedback section for learning
    showFeedbackSection(analysis);
}

// ============= REINFORCEMENT LEARNING =============

function displayRLSuggestion(suggestion) {
    const original = suggestion.original_percentage;
    const suggested = suggestion.suggested_percentage;
    const confidence = (suggestion.confidence * 100).toFixed(0);
    
    if (Math.abs(original - suggested) > 5) {
        const rlHtml = `
            <div class="rl-suggestion">
                <div class="rl-suggestion-title">🤖 AI Learning Suggestion</div>
                <div class="rl-suggestion-content">
                    Based on ${suggestion.based_on_episodes} previous analyses:<br>
                    <strong>${suggestion.reasoning}</strong><br>
                    <span style="color: #9c27b0;">Confidence: ${confidence}%</span>
                </div>
            </div>
        `;
        
        resultsSection.insertAdjacentHTML('afterbegin', rlHtml);
    }
}

function showFeedbackSection(analysis) {
    const feedbackSection = document.getElementById('feedbackSection');
    const feedbackSlider = document.getElementById('feedbackSlider');
    const actualPercentage = document.getElementById('actualPercentage');
    const actualPercentageValue = document.getElementById('actualPercentageValue');
    const rlInfo = document.getElementById('rlInfo');
    
    // Show feedback section
    feedbackSection.style.display = 'block';
    
    // Set slider to current percentage
    actualPercentage.value = analysis.misinformation_percentage || 50;
    actualPercentageValue.textContent = actualPercentage.value;
    
    // Update slider value display
    actualPercentage.addEventListener('input', () => {
        actualPercentageValue.textContent = actualPercentage.value;
    });
    
    // Add feedback button handlers
    document.querySelectorAll('.feedback-btn').forEach(btn => {
        btn.onclick = async () => {
            const feedbackType = btn.dataset.feedback;
            
            // Show slider for partial feedback
            if (feedbackType === 'partially_correct') {
                feedbackSlider.style.display = 'block';
            }
            
            // Submit feedback
            await submitFeedback(analysis, feedbackType);
        };
    });
}

async function submitFeedback(analysis, feedbackType) {
    try {
        const actualPercentage = document.getElementById('actualPercentage');
        
        const feedback = {
            feedback_type: feedbackType,
            actual_percentage: feedbackType === 'partially_correct' ? parseInt(actualPercentage.value) : null,
            timestamp: new Date().toISOString()
        };
        
        const response = await fetch(`${SERVER_URL}/feedback`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                analysis_data: analysis,
                feedback: feedback
            })
        });
        
        if (response.ok) {
            const result = await response.json();
            
            // Show success message
            const rlInfo = document.getElementById('rlInfo');
            rlInfo.style.display = 'block';
            rlInfo.innerHTML = `
                ✨ Thank you! The AI learned from your feedback.<br>
                <small>Episodes: ${result.rl_statistics.total_episodes} | 
                Accuracy: ${result.rl_statistics.accuracy.toFixed(1)}%</small>
            `;
            
            // Hide feedback buttons
            document.querySelectorAll('.feedback-btn').forEach(btn => {
                btn.disabled = true;
                btn.style.opacity = '0.5';
            });
            
            console.log('✅ Feedback submitted:', result);
        } else {
            console.error('❌ Feedback failed:', response.statusText);
        }
        
    } catch (error) {
        console.error('❌ Feedback error:', error);
    }
}

// ============= UI HELPERS =============

function showLoading(message) {
    resultsSection.innerHTML = `
        <div class="loading">
            <div class="spinner"></div>
            <p style="color: #667eea; font-weight: bold;">${message}</p>
            <p style="font-size: 12px; color: #999; margin-top: 10px;">
                AI agents are researching across the internet...
            </p>
        </div>
    `;
}

function showError(message) {
    resultsSection.innerHTML = `
        <div class="no-results">
            <h3 style="color: #ff4444;">❌ Error</h3>
            <p style="margin-top: 10px; font-size: 13px; color: #666;">
                ${escapeHtml(message)}
            </p>
            <p style="margin-top: 15px; font-size: 12px; color: #999;">
                Make sure the server is running:<br>
                <code style="background: #f5f5f5; padding: 2px 6px; border-radius: 3px;">
                    python agentic_server.py
                </code>
            </p>
        </div>
    `;
}

function showSuccess(message) {
    const notification = document.createElement('div');
    notification.style.cssText = `
        position: fixed;
        top: 60px;
        left: 50%;
        transform: translateX(-50%);
        background: #4caf50;
        color: white;
        padding: 12px 24px;
        border-radius: 8px;
        box-shadow: 0 4px 12px rgba(0,0,0,0.3);
        z-index: 9999;
        font-size: 13px;
    `;
    notification.textContent = message;
    document.body.appendChild(notification);
    
    setTimeout(() => notification.remove(), 3000);
}

function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

function formatMarkdown(text) {
    // Simple markdown formatting
    text = text.replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>'); // Bold
    text = text.replace(/\n\n/g, '<br><br>'); // Paragraphs
    text = text.replace(/• /g, '<br>• '); // Bullets
    return text;
}

function formatAIOpinion(opinion) {
    // Format AI opinion with better styling
    opinion = opinion.replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>');
    opinion = opinion.replace(/#{1,3}\s+(.*)/g, '<div style="font-weight: bold; color: #667eea; margin-top: 15px; margin-bottom: 8px;">$1</div>');
    opinion = opinion.replace(/\n\n/g, '<br><br>');
    opinion = opinion.replace(/•/g, '<br>•');
    return opinion;
}

// ============= INITIALIZATION =============

// Check if we have stored analysis
chrome.storage.local.get(['lastAnalysis'], (result) => {
    if (result.lastAnalysis) {
        displayResults(result.lastAnalysis);
    }
});

// Check server health on load
fetch(`${SERVER_URL}/health`)
    .then(response => response.json())
    .then(data => {
        console.log('✅ Server is healthy:', data);
    })
    .catch(error => {
        console.warn('⚠️ Server may not be running:', error);
    });
