# TikTok Copilot - Quick Start Guide

Get up and running in 5 minutes!

## 1. Install Dependencies

```bash
cd "/Users/alexandrecela/Documents/Tiktok Copilot"
pip install -r requirements.txt
```

## 2. Set Up API Key

```bash
# Copy the example env file
cp .env.example .env

# Edit .env and add your API key
```

### Option A: Use Google Gemini (FREE & Recommended)

Get your free API key from: https://makersuite.google.com/app/apikey

Your `.env` should look like:
```
LLM_PROVIDER=gemini
GEMINI_API_KEY=your-actual-gemini-key-here
GEMINI_MODEL=gemini-1.5-flash
```

### Option B: Use OpenAI

Get your API key from: https://platform.openai.com/api-keys

Your `.env` should look like:
```
LLM_PROVIDER=openai
OPENAI_API_KEY=sk-your-actual-key-here
OPENAI_MODEL=gpt-4o
```

## 3. Run Your First Analysis

```bash
python main.py your_video.mp4 "your_niche" "your_target_audience"
```

**Example:**
```bash
python main.py dance_video.mp4 "dance" "teenagers interested in trending dances"
```

## 4. View Results

The system will:
- ✓ Research TikTok best practices for your niche
- ✓ Analyze your video quality and content
- ✓ Generate SEO-optimized captions and hashtags
- ✓ Identify trending topics and content ideas
- ✓ Provide actionable recommendations

You'll see a comprehensive report with:
- Overall assessment
- Top 3 priorities to improve
- Ready-to-use caption with hashtags
- On-screen text suggestions
- Future content ideas

## What You Get

### Immediate Outputs:
- **Recommended Caption** - Copy and paste directly to TikTok
- **Hashtags** - Optimized mix of trending and niche-specific
- **On-Screen Text** - Text overlays to add to your video
- **Quality Scores** - Visual quality and engagement potential (1-10)

### Strategic Insights:
- **Video Feedback** - What works and what needs improvement
- **Editing Recommendations** - Specific changes to make
- **Trend Opportunities** - What's hot in your niche right now
- **Future Content Ideas** - 8-12 video concepts to create next

## Using in Python Code

```python
from tiktok_copilot import TikTokCopilot

# Initialize
copilot = TikTokCopilot()

# Analyze
result = copilot.analyze(
    video_path="my_video.mp4",
    niche="fitness",
    target_audience="young adults 18-25"
)

# Get the caption
print(result.executive_summary.recommended_caption)

# Get quality scores
print(f"Engagement Potential: {result.video_analysis.engagement_potential_score}/10")

# Get content ideas
for idea in result.trend_analysis.future_content_ideas[:5]:
    print(f"- {idea}")
```

## Tips for Best Results

1. **Be specific with niche** - "home workout fitness" is better than "fitness"
2. **Describe your audience well** - Include age, interests, pain points
3. **Use goal videos** - Reference successful videos for better recommendations
4. **Iterate** - Apply recommendations and re-analyze to track improvement

## Common Use Cases

### For Your Girlfriend's Posts:
```bash
python main.py her_video.mp4 "fashion" "young women 18-30 interested in affordable style"
```

### For Learning About Agents:
- Read the code comments (heavily documented)
- Start with `agents/research_agent.py` to see how one agent works
- Study `orchestrator.py` to understand agent coordination
- Modify prompts and see how outputs change

### Batch Processing Multiple Videos:
```python
from tiktok_copilot import TikTokCopilot

copilot = TikTokCopilot()

videos = ["video1.mp4", "video2.mp4", "video3.mp4"]
for video in videos:
    result = copilot.analyze(video, "cooking", "busy professionals")
    print(f"{video}: {result.video_analysis.engagement_potential_score}/10")
```

## Next Steps

- ✅ Run your first analysis
- 📖 Read `SETUP.md` for detailed setup instructions
- 🏗️ Read `ARCHITECTURE.md` to understand how it works
- 🔧 Modify agent prompts in `tiktok_copilot/agents/` to customize behavior
- 📊 Track which recommendations improve your engagement

## Cost

**With Gemini (Recommended):** **FREE** within generous free tier limits (15 requests/minute)

**With OpenAI:** Approximately **$0.10-$0.20** per analysis (using GPT-4o)

See `GEMINI_SETUP.md` for detailed Gemini configuration.

## Need Help?

1. Check `SETUP.md` for troubleshooting
2. Review code comments for implementation details
3. See `example.py` for more usage patterns
4. Experiment with different prompts in agent files

Happy creating! 🎬✨
