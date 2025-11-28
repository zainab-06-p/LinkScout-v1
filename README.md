# AI Fact Checker - Misinformation Detection System

A Chrome extension powered by AI that analyzes articles for misinformation, verifies facts with internet research, and provides detailed humanized analysis.

---

## 🚀 Quick Start

### 1. Start the Server

**Simply double-click:**
```
START_SERVER_VERIFIED.bat
```

Wait 60-90 seconds for AI models to load.

### 2. Load Extension in Chrome

1. Open Chrome: `chrome://extensions/`
2. Enable "Developer mode"
3. Click "Load unpacked"
4. Select the `extension` folder
5. Click **Reload** after server starts

### 3. Use the Extension

1. Go to any news article (BBC, Reuters, CNN, etc.)
2. Click the extension icon
3. Click "📄 Current Page" button
4. Wait 10-15 seconds for analysis

---

## 📁 Project Structure

```
mis/
├── server.py                    # Main FastAPI server with AI models
├── internet_verification.py     # Internet search & fact verification
├── download_models.py          # Download AI models script
├── train_model.py              # Model training script
├── requirements.txt            # Python dependencies
├── START_SERVER_VERIFIED.bat   # Server startup script
├── cert.pem / key.pem         # SSL certificates
├── extension/                  # Chrome extension
│   ├── manifest.json
│   ├── popup.html
│   ├── popup.js
│   ├── popup.css
│   ├── content.js
│   └── background.js
├── models_cache/              # Cached AI models
├── misinformation_model/      # Trained custom models
└── .venv/                     # Python virtual environment
```

---

## 🧠 Features

### AI Analysis
- **Humanized AI Opinion**: 200-300 word detailed analysis of the article topic
- **Internet Research**: Searches DuckDuckGo for facts about the topic
- **Official Source Verification**: Checks WHO, CDC, UN, government websites
- **Multiple AI Models**: 
  - Emotion detection (manipulative language)
  - Named Entity Recognition (fact verification)
  - Fake news classification
  - CLIP vision (image verification)

### What You Get
- 📰 Detailed understanding of the article
- 🌐 Internet research findings (15+ sources)
- 💭 AI's honest conclusion with reasoning
- 📰 Related news links (Reuters, BBC, Snopes)
- ✓ Fact-check summary (verified/unverified/misinformation)
- 🏛️ Official source verification results

---

## 🔧 Technical Details

### Backend
- **Framework**: FastAPI with HTTPS
- **AI Models**: 
  - `SamLowe/roberta-base-go_emotions` (emotion)
  - `dslim/bert-base-NER` (entity recognition)
  - `hamzab/roberta-fake-news-classification` (fake news)
  - `openai/clip-vit-base-patch32` (image verification)
- **Python**: 3.11.9
- **Port**: 8002 (HTTPS), 5000 (HTTP fallback)

### Frontend
- **Chrome Extension**: Manifest V3
- **UI**: Modern blue gradient design
- **Features**: 
  - Current page analysis
  - Suspicious content highlighting
  - Collapsible sections
  - Markdown rendering

---

## 📦 Installation

### Prerequisites
- Python 3.11.9
- Chrome browser
- 4GB+ RAM (for AI models)

### Setup

1. **Install Python packages:**
```bash
cd D:\mis
.venv\Scripts\activate
pip install -r requirements.txt
```

2. **Download AI models (optional):**
```bash
python download_models.py
```

3. **Start server:**
```
START_SERVER_VERIFIED.bat
```

4. **Load extension in Chrome**

---

## 🎯 Usage Examples

### Analyzing an Article

1. Visit a news article (e.g., BBC.com)
2. Click extension icon
3. Click "📄 Current Page"
4. View detailed analysis:
   - Topic understanding
   - Internet research results
   - AI's conclusion
   - Fact-check summary
   - Related news links

### Buttons

- **📄 Current Page**: Analyzes the current article
- **🔍 Suspicious**: Highlights suspicious content (after analysis)

**Note**: Buttons only work on regular websites, not on `chrome://` pages.

---

## 🛠️ Development

### Server Endpoints

- `POST /api/v1/analyze` - Main analysis endpoint
- `GET /api/v1/health` - Health check
- **API Key**: `12345` (default)

### Key Functions

- `generate_topic_analysis()` - Creates humanized AI analysis
- `search_topic_on_internet()` - Searches DuckDuckGo for facts
- `verify_with_official_sources()` - Checks official websites
- `compare_article_with_facts()` - Identifies misinformation

---

## 📝 Requirements

See `requirements.txt` for full list. Key dependencies:
- fastapi==0.104.1
- uvicorn==0.24.0
- transformers==4.30.2
- torch==2.0.1
- beautifulsoup4==4.14.2
- wikipedia-api==0.8.1
- scikit-learn==1.7.2

---

## 🎓 How It Works

1. **Content Extraction**: Extension extracts text and images from webpage
2. **AI Classification**: Multiple AI models analyze content
3. **Internet Research**: Searches DuckDuckGo for facts about the topic
4. **Official Verification**: Checks WHO, CDC, UN, government sites
5. **Fact Comparison**: Compares article claims with web research
6. **Humanized Analysis**: Generates detailed 200-300 word explanation
7. **Results Display**: Shows findings in modern UI with color coding

---

## 🚨 Troubleshooting

### Server won't start
- Make sure Python 3.11 is installed
- Check if port 8002 is available
- Run in Windows PowerShell (not VS Code terminal)

### Buttons don't work
- Only work on regular websites (BBC, Reuters, etc.)
- Don't work on chrome:// or file:// pages
- Reload extension after starting server

### Still see old analysis format
- Stop all Python processes
- Restart server using START_SERVER_VERIFIED.bat
- Reload extension in Chrome
- Clear browser cache

---

## 📄 License

MIT License - See repository for details

---

## 👤 Author

Created for hackathon project - AI-powered misinformation detection system

---

## 🎉 Quick Reference

**Start Server**: Double-click `START_SERVER_VERIFIED.bat`  
**Server URL**: https://localhost:8002  
**Health Check**: http://localhost:5000/api/v1/health  
**Extension**: Load `extension` folder in Chrome  
**Test On**: BBC.com, Reuters.com, CNN.com articles

**That's it! Enjoy your AI fact checker!** 🚀
