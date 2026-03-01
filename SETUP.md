# TikTok Copilot - Setup Guide

This guide will help you set up and run TikTok Copilot for the first time.

## Prerequisites

- Python 3.8 or higher
- OpenAI API key (get one at https://platform.openai.com/api-keys)
- A video file to analyze (MP4, MOV, or AVI format)

## Installation Steps

### 1. Install Dependencies

```bash
cd "/Users/alexandrecela/Documents/Tiktok Copilot"
pip install -r requirements.txt
```

This installs:
- `openai` - For LLM API calls
- `pydantic` - For data validation and structured outputs
- `opencv-python` - For video processing
- `python-dotenv` - For environment variable management
- Other supporting libraries

### 2. Configure API Key

Create a `.env` file in the project root:

```bash
cp .env.example .env
```

Edit `.env` and add your OpenAI API key:

```
OPENAI_API_KEY=sk-your-actual-api-key-here
OPENAI_MODEL=gpt-4o
OPENAI_TEMPERATURE=0.7
```

**Important:** Never commit your `.env` file to version control. It's already in `.gitignore`.

### 3. Verify Installation

Test that everything is set up correctly:

```python
python -c "from tiktok_copilot import TikTokCopilot; print('✓ Installation successful!')"
```

## Usage

### Command Line Interface

The simplest way to use TikTok Copilot:

```bash
python main.py <video_path> <niche> <target_audience> [goal_video_url]
```

**Example:**

```bash
python main.py my_video.mp4 "fitness" "young adults 18-25 interested in home workouts"
```

**With goal video:**

```bash
python main.py my_video.mp4 "cooking" "busy professionals" "https://tiktok.com/@chef/video/123"
```

### Python API

For integration into your own code:

```python
from tiktok_copilot import TikTokCopilot

# Initialize
copilot = TikTokCopilot()

# Analyze
result = copilot.analyze(
    video_path="my_video.mp4",
    niche="fitness",
    target_audience="young adults 18-25",
    goal_video_url="https://tiktok.com/@example/video/123"  # Optional
)

# View results
copilot.print_summary(result)

# Access specific data
print(result.executive_summary.recommended_caption)
print(result.video_analysis.engagement_potential_score)
```

See `example.py` for more usage patterns.

## Understanding the Output

TikTok Copilot provides several layers of analysis:

### 1. Best Practices Report
- General TikTok guidelines
- Niche-specific recommendations
- Target audience insights

### 2. Video Analysis Report
- Strengths and weaknesses
- Editing recommendations
- Content improvements
- Quality scores (1-10)

### 3. SEO Optimization Report
- Keywords to use
- Hashtag strategy
- Caption suggestions
- On-screen text ideas

### 4. Trend Analysis Report
- Current trending topics
- Future content ideas
- Audience interests
- Content gaps

### 5. Executive Summary
- Overall assessment
- Top 3 priorities
- Final recommendations
- Ready-to-use caption

## Agent Architecture Explained

TikTok Copilot uses 5 specialized agents:

```
┌─────────────────────────────────────────────────┐
│           TikTok Copilot Orchestrator           │
└─────────────────────────────────────────────────┘
                       │
                       ▼
         ┌─────────────────────────┐
         │  1. Research Agent      │ (Sequential)
         │  Gathers best practices │
         └─────────────────────────┘
                       │
         ┌─────────────┴─────────────┐
         ▼                           ▼
┌──────────────────┐        ┌──────────────────┐
│ 2. Video Analysis│        │ 3. SEO Optimizer │ (Parallel)
│    Agent         │        │    Agent         │
└──────────────────┘        └──────────────────┘
         │                           │
         │         ┌─────────────────┘
         │         │
         │         │    ┌──────────────────┐
         │         │    │ 4. Trend Analysis│ (Parallel)
         │         │    │    Agent         │
         │         │    └──────────────────┘
         │         │              │
         └─────────┴──────────────┘
                   │
                   ▼
         ┌─────────────────────────┐
         │ 5. Executive Summary    │ (Sequential)
         │    Agent                │
         └─────────────────────────┘
```

**Why this design?**

1. **Research Agent runs first** - It establishes the evaluation criteria that other agents need
2. **Video Analysis & SEO run in parallel** - They both need research output but are independent of each other
3. **Trend Analysis runs in parallel** - It's completely independent and can run anytime
4. **Executive Summary runs last** - It needs all previous outputs to compile the final report

This design balances **efficiency** (parallel execution) with **dependencies** (sequential when needed).

## Cost Estimation

TikTok Copilot makes 5 LLM API calls per video analysis:

- Research Agent: ~1,500 tokens
- Video Analysis Agent: ~2,000 tokens
- SEO Optimizer Agent: ~1,500 tokens
- Trend Analysis Agent: ~1,500 tokens
- Executive Summary Agent: ~3,000 tokens

**Total: ~9,500 tokens per analysis**

With GPT-4o pricing (as of 2024):
- Input: $5 per 1M tokens
- Output: $15 per 1M tokens

**Estimated cost per analysis: $0.10 - $0.20**

## Troubleshooting

### "OPENAI_API_KEY not found"
- Make sure you created a `.env` file
- Verify your API key is correct
- Check that `.env` is in the project root directory

### "Video file not found"
- Verify the video path is correct
- Use absolute paths if relative paths don't work
- Supported formats: MP4, MOV, AVI

### "Cannot open video file"
- The video file may be corrupted
- Try converting it to MP4 with standard codecs
- Ensure OpenCV can read the file format

### Slow performance
- The system makes 5 LLM API calls, which takes time
- Typical analysis: 30-60 seconds
- Parallel execution is already optimized

### Import errors
- Run `pip install -r requirements.txt` again
- Verify Python version is 3.8+
- Try creating a fresh virtual environment

## Next Steps

1. **Test with a sample video** - Start with a short video to verify everything works
2. **Experiment with different niches** - See how recommendations change
3. **Compare with goal videos** - Use successful videos as references
4. **Iterate on your content** - Apply recommendations and re-analyze

## Learning Resources

This project demonstrates key concepts in agent systems:

- **Agent specialization** - Each agent has a specific role and expertise
- **Orchestration** - Coordinating multiple agents with dependencies
- **Parallel execution** - Running independent agents simultaneously
- **Structured outputs** - Using Pydantic for type-safe data flow
- **LLM prompting** - Crafting effective system and user prompts

Study the code in this order:
1. `models.py` - Understand the data structures
2. `agents/research_agent.py` - See how a single agent works
3. `orchestrator.py` - Learn how agents are coordinated
4. Other agents - Compare different agent implementations

## Support

For issues or questions:
1. Check this guide and README.md
2. Review the code comments (heavily documented)
3. Experiment with the example.py file
4. Adjust prompts in agent files to customize behavior

Happy creating! 🎬✨
