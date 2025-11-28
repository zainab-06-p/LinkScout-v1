/**
 * Background service worker for Agentic AI extension
 */

console.log('🤖 Agentic AI Background Service Worker loaded');

// Handle installation
chrome.runtime.onInstalled.addListener((details) => {
    if (details.reason === 'install') {
        console.log('🎉 Extension installed!');
        
        // Set default settings
        chrome.storage.local.set({
            autoScanEnabled: true,
            serverUrl: 'https://localhost:5000'
        });
    }
});

// Handle messages from content script or popup
chrome.runtime.onMessage.addListener((request, sender, sendResponse) => {
    console.log('📨 Background received message:', request.action);
    
    // Forward messages or handle background tasks
    if (request.action === 'checkServerHealth') {
        checkServerHealth().then(result => {
            sendResponse(result);
        });
        return true; // Async response
    }
});

/**
 * Check if server is running
 */
async function checkServerHealth() {
    try {
        const response = await fetch('https://localhost:5000/health', {
            method: 'GET',
            headers: { 'Content-Type': 'application/json' }
        });
        
        if (response.ok) {
            return { healthy: true, data: await response.json() };
        } else {
            return { healthy: false, error: `Server returned ${response.status}` };
        }
    } catch (error) {
        return { healthy: false, error: error.message };
    }
}
