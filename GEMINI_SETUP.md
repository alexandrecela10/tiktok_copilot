# Using TikTok Copilot with Google Gemini

Great news! TikTok Copilot now supports Google Gemini API, which is **free** for moderate usage and very cost-effective for higher volumes.

## Why Gemini?

- **Free tier**: 15 requests per minute, 1 million tokens per minute
- **Very affordable**: Even paid tier is much cheaper than OpenAI
- **Fast**: Gemini 1.5 Flash is optimized for speed
- **Capable**: Excellent performance on content analysis tasks

## Setup Instructions

### 1. Get Your Gemini API Key

1. Go to [Google AI Studio](https://makersuite.google.com/app/apikey)
2. Sign in with your Google account
3. Click "Create API Key"
4. Copy your API key

### 2. Configure Your Environment

Create a `.env` file in the project root:

```bash
cd "/Users/alexandrecela/Documents/Tiktok Copilot"
cp .env.example .env
```

Edit `.env` and add your Gemini API key:

```bash
# LLM Provider Configuration
LLM_PROVIDER=gemini

# Google Gemini API Key
GEMINI_API_KEY=your_actual_gemini_api_key_here
GEMINI_MODEL=gemini-1.5-flash

# Temperature setting
TEMPERATURE=0.7
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

This will install the `google-generativeai` package along with other dependencies.

### 4. Run Your First Analysis

```bash
python main.py your_video.mp4 "your_niche" "your_target_audience"
```

**Example:**
```bash
python main.py dance_video.mp4 "dance" "teenagers interested in trending dances"
```

## How It Works

The system automatically detects which LLM provider to use:

1. **Checks `LLM_PROVIDER` env var** - If set to "gemini" or "openai", uses that
2. **Auto-detects from API keys** - If `GEMINI_API_KEY` exists, uses Gemini
3. **Falls back to OpenAI** - If only `OPENAI_API_KEY` exists

### Structured Outputs with Gemini

**Why this matters for learning:**

OpenAI has native Pydantic support, but Gemini doesn't. Here's how we solved it:

```python
# OpenAI approach (native):
response = client.beta.chat.completions.parse(
    model="gpt-4o",
    response_format=VideoAnalysisReport  # Direct Pydantic model
)

# Gemini approach (we implemented):
# 1. Convert Pydantic model to JSON schema
schema = VideoAnalysisReport.model_json_schema()

# 2. Ask Gemini to return JSON matching the schema
prompt = f"Return JSON matching this schema: {schema}"

# 3. Parse the JSON response into Pydantic model
json_data = json.loads(response.text)
result = VideoAnalysisReport(**json_data)
```

This demonstrates **adapter pattern** - making different APIs work with the same interface.

## Model Options

### Recommended Models:

**Gemini 1.5 Flash** (default)
- Fast and efficient
- Great for this use case
- Free tier: 15 RPM, 1M TPM
- Cost: Very low

**Gemini 1.5 Pro**
- More capable for complex analysis
- Slower but higher quality
- Free tier: 2 RPM, 32K TPM
- Use for: Detailed analysis of important videos

To use Gemini Pro, update your `.env`:
```bash
GEMINI_MODEL=gemini-1.5-pro
```

## Cost Comparison

### Per Video Analysis (~9,500 tokens):

**Gemini 1.5 Flash:**
- Input: FREE (up to limits)
- Output: FREE (up to limits)
- **Cost: $0.00** (within free tier)

**Gemini 1.5 Pro:**
- Input: FREE (up to limits)
- Output: FREE (up to limits)
- **Cost: $0.00** (within free tier)

**OpenAI GPT-4o:**
- Input: $5 per 1M tokens
- Output: $15 per 1M tokens
- **Cost: ~$0.10-$0.20 per analysis**

## Switching Between Providers

You can easily switch between OpenAI and Gemini:

### Use Gemini:
```bash
LLM_PROVIDER=gemini
GEMINI_API_KEY=your_key_here
```

### Use OpenAI:
```bash
LLM_PROVIDER=openai
OPENAI_API_KEY=your_key_here
```

### Auto-detect:
```bash
# Just set the API key you want to use
GEMINI_API_KEY=your_key_here
# System will automatically use Gemini
```

## Troubleshooting

### "GEMINI_API_KEY not found"
- Make sure you created a `.env` file (not `.env.example`)
- Verify your API key is correct
- Check that `.env` is in the project root directory

### "Failed to parse Gemini response as JSON"
- Gemini occasionally adds markdown formatting
- The code automatically strips ````json` blocks
- If issues persist, try increasing temperature or using Gemini Pro

### Rate Limits
Free tier limits:
- Gemini Flash: 15 requests/minute
- Gemini Pro: 2 requests/minute

Each video analysis makes 5 API calls, so:
- Flash: ~3 videos per minute
- Pro: ~1 video every 2.5 minutes

## Learning Points

### 1. Provider Abstraction
The `call_llm()` function abstracts away provider differences:
```python
# Same code works with both providers
result = call_llm(
    system_prompt="You are an expert...",
    user_prompt="Analyze this...",
    response_format=MyModel
)
```

### 2. Adapter Pattern
We created `_call_gemini()` and `_call_openai()` to adapt different APIs to a common interface.

### 3. JSON Schema
Pydantic models can generate JSON schemas, which we use to guide Gemini's output:
```python
schema = MyModel.model_json_schema()
# Tells Gemini exactly what structure to return
```

### 4. Error Handling
We handle Gemini's markdown formatting and parse errors gracefully.

## Next Steps

1. ✅ Get your Gemini API key
2. ✅ Update `.env` with your key
3. ✅ Run `pip install -r requirements.txt`
4. ✅ Test with a video
5. 📊 Compare results with OpenAI (if you have access)

Enjoy free, fast video analysis! 🎬✨
