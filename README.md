# TikTok Copilot

An intelligent multi-agent system that analyzes TikTok videos and provides actionable recommendations to maximize audience reach and engagement.

## Overview

TikTok Copilot uses a coordinated system of specialized AI agents to:
- Research TikTok and niche-specific best practices
- Analyze your video content against industry standards
- Generate SEO-optimized captions, keywords, and hashtags
- Identify trending topics and content opportunities
- Provide comprehensive, actionable feedback

## Agent Architecture

### 1. Research Expert Agent
Searches for TikTok best practices and niche-specific guidelines to establish evaluation criteria.

### 2. Video Analysis Agent
Analyzes your video against best practices and provides editing/content recommendations.

### 3. TikTok SEO Optimizer Agent
Generates optimized keywords, hashtags, and caption suggestions for maximum discoverability.

### 4. Trend Analysis Agent
Identifies trending topics and future content ideas based on your niche and target audience.

### 5. Executive Summary Agent
Compiles all insights into a clear, actionable report.

## Installation

```bash
pip install -r requirements.txt
```

## Configuration

Create a `.env` file with your API key:

**Option 1: Google Gemini (FREE & Recommended)**
```
LLM_PROVIDER=gemini
GEMINI_API_KEY=your_gemini_api_key_here
GEMINI_MODEL=gemini-1.5-flash
```
Get your free key: https://makersuite.google.com/app/apikey

**Option 2: OpenAI**
```
LLM_PROVIDER=openai
OPENAI_API_KEY=your_openai_api_key_here
OPENAI_MODEL=gpt-4o
```

## Usage

### Web Interface (Recommended)

Launch the beautiful web UI:

```bash
python app.py
```

Then open http://localhost:5000 in your browser and:
1. 📹 Drag & drop your video
2. ✍️ Fill in niche and target audience
3. 🚀 Click "Analyze Video"
4. 📊 Get comprehensive results with scores, captions, and recommendations

See `WEB_UI_GUIDE.md` for detailed instructions.

### Python API

```python
from tiktok_copilot import TikTokCopilot

# Initialize the copilot
copilot = TikTokCopilot()

# Analyze a video
result = copilot.analyze(
    video_path="path/to/your/video.mp4",
    niche="fitness",
    target_audience="young adults 18-25 interested in home workouts",
    goal_video_url="https://tiktok.com/@example/video/123"  # Optional
)

# View the report
print(result.executive_summary)
```

### Command Line

```bash
python main.py video.mp4 "fitness" "young adults 18-25"
```

## Project Structure

```
tiktok_copilot/
├── agents/              # Individual agent implementations
├── orchestrator.py      # Main workflow coordinator
├── models.py           # Data models and schemas
└── utils.py            # Helper functions

main.py                 # Entry point
requirements.txt        # Dependencies
```

## Learning Goals

This project demonstrates:
- Multi-agent system design and orchestration
- Parallel vs sequential agent execution
- Agent specialization and task delegation
- LLM-based content analysis
- Real-world AI application development

## Future Enhancements

- Agent reflexion and self-improvement
- Evaluation metrics and benchmarking
- Video editing automation
- A/B testing recommendations
