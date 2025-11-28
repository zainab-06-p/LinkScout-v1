# 🐛 Extension Frontend Debug Guide

## Problem: Extension buttons not showing results

### **STEP 1: Check if Server is Running ✅**
```powershell
# Server is RUNNING on http://localhost:5000
# Terminal shows: "Press CTRL+C to quit"
```

### **STEP 2: Reload Extension in Browser 🔄**

**CRITICAL:** After ANY code changes, you MUST reload the extension!

#### Chrome/Edge Steps:
1. Open browser and go to: `chrome://extensions/` (or `edge://extensions/`)
2. Find "Agentic AI Misinformation Detector"
3. Click the **🔄 RELOAD button** (circular arrow icon)
4. Wait 2 seconds for reload to complete
5. Close and reopen the extension popup

**⚠️ WITHOUT THIS RELOAD, THE OLD CODE RUNS!**

---

### **STEP 3: Open Browser DevTools for Extension 🔍**

#### Option A: Inspect Popup (Recommended)
1. **Right-click** on the extension icon in toolbar
2. Select **"Inspect popup"** from menu
3. Extension popup will open WITH DevTools attached
4. Click any button ("Analyze", "Scan This Page", etc.)
5. **Watch the Console tab** for errors

#### Option B: Check Background Script
1. Go to `chrome://extensions/`
2. Enable "Developer mode" (top-right toggle)
3. Find your extension
4. Click "Inspect views: background page"
5. Console shows background script logs

---

### **STEP 4: Common Issues & Fixes 🔧**

#### Issue 1: "Server error: Failed to fetch"
**Cause:** Server not running or CORS issue
**Fix:**
```powershell
# Stop server (Ctrl+C) and restart:
python agentic_server.py
```

#### Issue 2: Buttons do nothing, no console errors
**Cause:** Extension not reloaded after code changes
**Fix:** Go to Step 2 above - RELOAD EXTENSION!

#### Issue 3: "No analysis data received"
**Cause:** Server returned empty or invalid JSON
**Fix:** 
1. Open DevTools → Network tab
2. Click "Analyze" button
3. Find the `analyze` request
4. Click it → "Response" tab
5. Check what server actually returned

#### Issue 4: Popup closes immediately after clicking
**Cause:** Browser closes popup when focus lost
**Fix:** Use "Inspect popup" method (Step 3, Option A) - this keeps popup open

---

### **STEP 5: Test with Simple Request 🧪**

Open browser console (F12) on ANY webpage and paste:

```javascript
fetch('http://localhost:5000/health')
  .then(r => r.json())
  .then(data => console.log('✅ Server Response:', data))
  .catch(err => console.error('❌ Error:', err));
```

**Expected Output:**
```json
{
  "status": "healthy",
  "agentic_ai": "active",
  "api_configured": true,
  "agents": ["Research Agent", "Analysis Agent", "Conclusion Agent", "RL Agent"]
}
```

---

### **STEP 6: Manual Test (Bypass Extension) 📋**

**Option A: Use Test HTML File**
1. Open: `D:\mis\TEST_SERVER_RESULTS.html` in browser
2. Click "Test Analyze NDTV Article"
3. Results should appear in 30-60 seconds

**Option B: Use curl/PowerShell**
```powershell
# Test server health
Invoke-RestMethod -Uri http://localhost:5000/health

# Test analysis (simple text)
$body = @{
    text = "Breaking news: Scientists discover miracle cure for all diseases!"
} | ConvertTo-Json

Invoke-RestMethod -Uri http://localhost:5000/analyze-text -Method POST -Body $body -ContentType "application/json"
```

---

### **STEP 7: Check Extension Console Logs 📝**

With "Inspect popup" open, look for these messages:

**✅ Good (Extension Working):**
```
🤖 Agentic AI Misinformation Detector loaded
✅ Server is healthy: {status: "healthy", ...}
📊 Displaying results: {misinformation_percentage: 88, ...}
```

**❌ Bad (Extension Broken):**
```
❌ Analysis failed: Server error: 500
⚠️ Server may not be running
No analysis data received
```

---

### **STEP 8: Verify Extension Files Loaded ✅**

In DevTools (with popup inspected):

1. **Sources tab** → Check these files exist:
   - `popup.html`
   - `popup.js`
   - `styles.css`
   - `content.js`

2. **Console tab** → Type and hit Enter:
   ```javascript
   typeof displayResults
   ```
   **Should return:** `"function"`
   
   **If returns:** `"undefined"` → Extension JS not loaded!

---

### **STEP 9: Force Clear Cache & Reload 🧹**

Sometimes browser caches old extension code:

1. Close ALL browser windows completely
2. Reopen browser
3. Go to `chrome://extensions/`
4. **Turn OFF** the extension
5. Wait 5 seconds
6. **Turn ON** the extension
7. Click 🔄 **RELOAD**
8. Try again

---

### **STEP 10: Check manifest.json 📋**

Open `D:\mis\extension\manifest.json` and verify:

```json
{
  "host_permissions": [
    "http://localhost:5000/*",
    "<all_urls>"
  ],
  "permissions": [
    "activeTab",
    "storage"
  ]
}
```

**If missing:** Extension can't access server!

---

## **Quick Diagnosis Checklist ✅**

Run through these in order:

- [ ] Server running? → Check terminal shows "Press CTRL+C to quit"
- [ ] Extension reloaded? → Go to chrome://extensions/ → Click 🔄
- [ ] Popup DevTools open? → Right-click extension icon → "Inspect popup"
- [ ] Console errors? → Check red errors in Console tab
- [ ] Network requests? → Check Network tab when clicking button
- [ ] Server responding? → Test with curl or TEST_SERVER_RESULTS.html

---

## **Most Common Cause (95% of cases)**

### **🔄 FORGOT TO RELOAD EXTENSION!**

After changing ANY file in `d:\mis\extension\` folder:
1. Go to `chrome://extensions/`
2. Find your extension
3. Click 🔄 **RELOAD** button
4. Close popup and reopen

**The browser caches the old JavaScript files. Reloading forces it to read the new files!**

---

## **If Still Not Working**

### Check Server Logs:
1. Look at terminal where `python agentic_server.py` is running
2. When you click "Analyze", you should see:
   ```
   📝 ANALYZING CONTENT from extension (bypassing scraping)
   📍 Page URL: ...
   ✅ Analysis Complete: ...
   ```

3. If you see NOTHING → Extension not sending request!
4. If you see errors → Server issue, check error message

### Ultimate Test:
Open this URL in browser:
```
http://localhost:5000/health
```

**Should show:** `{"status": "healthy", ...}`

**If it doesn't:** Server is not actually running or wrong port!

---

## **Contact Info**

If none of these work, provide:
1. Screenshot of browser DevTools Console tab (with popup inspected)
2. Screenshot of browser DevTools Network tab (showing failed request)
3. Server terminal output (last 50 lines)
4. Browser name + version (Chrome 120, Edge 119, etc.)
