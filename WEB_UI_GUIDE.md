# TikTok Copilot - Web UI Guide

A beautiful, modern web interface for analyzing TikTok videos with AI-powered recommendations.

## Features

✨ **Drag & Drop Upload** - Simply drag your video into the browser
📊 **Real-time Analysis** - Watch as the AI analyzes your content
🎯 **Comprehensive Results** - Get scores, recommendations, and actionable insights
📋 **One-Click Copy** - Copy captions directly to your clipboard
📱 **Responsive Design** - Works on desktop, tablet, and mobile

## Quick Start

### 1. Install Dependencies

If you haven't already:

```bash
cd "/Users/alexandrecela/Documents/Tiktok Copilot"
source venv/bin/activate
pip install -r requirements.txt
```

This will install Flask and other web UI dependencies.

### 2. Configure Your API Key

Make sure your `.env` file has your Gemini API key:

```bash
LLM_PROVIDER=gemini
GEMINI_API_KEY=your_actual_gemini_api_key_here
GEMINI_MODEL=gemini-1.5-flash
```

### 3. Start the Web Server

```bash
python app.py
```

You'll see:
```
🚀 TikTok Copilot Web UI Starting...
📍 Access the app at: http://localhost:5000
```

### 4. Open in Browser

Navigate to: **http://localhost:5000**

## How to Use

### Step 1: Upload Your Video

- **Drag & Drop**: Drag your video file into the upload area
- **Or Click**: Click the upload area to browse for a file
- **Supported formats**: MP4, MOV, AVI, MKV (max 100MB)

### Step 2: Fill in Details

**Niche** (Required)
- What category is your content?
- Examples: "fitness", "cooking", "tech reviews", "dance"

**Target Audience** (Required)
- Describe your ideal viewer
- Include age, interests, pain points
- Example: "young adults 18-25 interested in home workouts"

**Goal Video URL** (Optional)
- Link to a successful video you want to emulate
- Example: "https://tiktok.com/@user/video/123"

### Step 3: Analyze

Click **"Analyze Video"** and wait 30-60 seconds while the AI:
1. 🔍 Researches best practices for your niche
2. 🎥 Analyzes your video content and quality
3. 🔎 Optimizes keywords and hashtags
4. 📈 Identifies trending topics
5. 📋 Compiles actionable recommendations

### Step 4: Review Results

You'll get:

**Quality Scores**
- Visual Quality (1-10)
- Engagement Potential (1-10)

**Top 3 Priorities**
- The most important changes to make

**Ready-to-Use Caption**
- Optimized caption with hashtags
- One-click copy button

**On-Screen Text Suggestions**
- Text overlays to add to your video

**Keywords & Hashtags**
- SEO-optimized keywords
- Mix of trending and niche-specific hashtags

**Video Analysis**
- What's working well
- What needs improvement
- Specific editing recommendations

**Trending Topics**
- Current trends in your niche
- Future content ideas

**Estimated Impact**
- Expected results if you implement recommendations

## Architecture

### Backend (Flask)

**`app.py`** - Flask server with two main endpoints:

1. **`GET /`** - Serves the web interface
2. **`POST /api/analyze`** - Handles video upload and analysis
3. **`GET /api/health`** - Health check endpoint

**How it works:**
```python
# 1. User uploads video + metadata
video_file = request.files['video']
niche = request.form.get('niche')
target_audience = request.form.get('target_audience')

# 2. Save video temporarily
video_path = save_upload(video_file)

# 3. Run TikTok Copilot analysis
result = copilot.analyze(
    video_path=video_path,
    niche=niche,
    target_audience=target_audience
)

# 4. Return JSON results
return jsonify(result)

# 5. Clean up temporary file
os.remove(video_path)
```

### Frontend (HTML/CSS/JavaScript)

**`templates/index.html`** - Single-page application with:

**Upload Interface**
- Drag & drop zone
- File validation
- Visual feedback

**Form Handling**
- Input validation
- Real-time button state updates
- Error handling

**Loading State**
- Animated spinner
- Step-by-step progress indicators
- Simulated progress (since analysis is async)

**Results Display**
- Structured sections for each analysis component
- Score badges with visual appeal
- Copy-to-clipboard functionality
- Responsive layout

**JavaScript Flow:**
```javascript
// 1. User selects video
videoInput.addEventListener('change', handleFileSelect);

// 2. User clicks analyze
analyzeBtn.addEventListener('click', async () => {
    // Show loading state
    showLoading();
    
    // Send to backend
    const response = await fetch('/api/analyze', {
        method: 'POST',
        body: formData
    });
    
    // Display results
    const data = await response.json();
    displayResults(data);
});
```

## File Structure

```
Tiktok Copilot/
├── app.py                    # Flask backend server
├── templates/
│   └── index.html           # Frontend UI
├── uploads/                 # Temporary video storage (auto-created)
├── tiktok_copilot/          # Core analysis engine
└── venv/                    # Virtual environment
```

## API Reference

### POST /api/analyze

Analyze a TikTok video.

**Request:**
- Content-Type: `multipart/form-data`
- Fields:
  - `video`: File (required)
  - `niche`: String (required)
  - `target_audience`: String (required)
  - `goal_video_url`: String (optional)

**Response:**
```json
{
  "success": true,
  "processing_time": 45.2,
  "summary": {
    "overall_assessment": "...",
    "top_priorities": ["...", "...", "..."],
    "recommended_caption": "...",
    "recommended_text": ["...", "..."],
    "estimated_impact": "..."
  },
  "video_analysis": {
    "visual_quality_score": 8,
    "engagement_potential_score": 7,
    "strengths": ["...", "..."],
    "improvements": ["...", "..."],
    "editing_recommendations": ["...", "..."]
  },
  "seo": {
    "keywords": ["...", "..."],
    "hashtags": ["#...", "#..."],
    "caption_options": ["...", "..."]
  },
  "trends": {
    "current_trends": ["...", "..."],
    "future_ideas": ["...", "..."]
  }
}
```

### GET /api/health

Check if the API is running.

**Response:**
```json
{
  "status": "healthy",
  "llm_provider": "gemini",
  "version": "0.1.0"
}
```

## Troubleshooting

### "Connection refused" or "Cannot connect"

**Solution:** Make sure the Flask server is running:
```bash
python app.py
```

### "No video file provided"

**Solution:** Ensure you've selected a video file before clicking analyze.

### "Invalid file type"

**Solution:** Only MP4, MOV, AVI, and MKV files are supported. Convert your video if needed.

### Analysis takes too long

**Normal behavior:** Analysis takes 30-60 seconds due to:
- 5 AI agent calls
- Complex analysis
- LLM API latency

If it takes longer than 2 minutes, check:
- Your internet connection
- API key is valid
- Backend console for errors

### "Analysis failed" error

**Check:**
1. Backend console for detailed error messages
2. API key is set correctly in `.env`
3. Video file is not corrupted
4. File size is under 100MB

### Results don't display

**Solution:**
1. Open browser console (F12)
2. Check for JavaScript errors
3. Verify API response in Network tab
4. Restart the Flask server

## Customization

### Change Port

Edit `app.py`:
```python
app.run(host='0.0.0.0', port=8080, debug=True)  # Change 5000 to 8080
```

### Change Upload Size Limit

Edit `app.py`:
```python
app.config['MAX_CONTENT_LENGTH'] = 200 * 1024 * 1024  # 200MB
```

### Modify UI Colors

Edit `templates/index.html` CSS section:
```css
/* Change gradient colors */
background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
```

### Add More File Types

Edit `app.py`:
```python
ALLOWED_EXTENSIONS = {'mp4', 'mov', 'avi', 'mkv', 'webm'}
```

## Production Deployment

For production use, consider:

1. **Use a production WSGI server** (not Flask's dev server):
```bash
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 app:app
```

2. **Add authentication** to protect your API

3. **Set up HTTPS** with SSL certificates

4. **Use a proper file storage** (S3, etc.) instead of local uploads

5. **Add rate limiting** to prevent abuse

6. **Set up logging** and monitoring

7. **Use environment variables** for configuration

## Tips for Best Results

1. **Use high-quality videos** - Better input = better analysis
2. **Be specific with niche** - "home workout fitness" > "fitness"
3. **Describe audience well** - Include demographics and interests
4. **Use goal videos** - Helps AI understand your target style
5. **Implement recommendations** - The AI learns from successful patterns

## Support

For issues:
1. Check this guide
2. Review backend console logs
3. Check browser console for errors
4. Verify `.env` configuration
5. Ensure all dependencies are installed

Enjoy your beautiful web interface! 🎬✨
