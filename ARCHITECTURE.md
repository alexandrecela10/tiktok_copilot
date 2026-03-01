# TikTok Copilot - Architecture Deep Dive

This document explains the technical architecture and design decisions behind TikTok Copilot. Perfect for learning about multi-agent systems!

## System Overview

TikTok Copilot is a **multi-agent system** where specialized AI agents collaborate to analyze videos and provide recommendations. Each agent is an expert in one domain, and an orchestrator coordinates their work.

## Core Concepts

### 1. Agent Specialization

Instead of one large prompt trying to do everything, we split the work into specialized agents:

```
┌─────────────────────┐
│  Research Agent     │ → Expert in TikTok best practices
├─────────────────────┤
│  Video Analysis     │ → Expert in video quality and content
├─────────────────────┤
│  SEO Optimizer      │ → Expert in keywords and discoverability
├─────────────────────┤
│  Trend Analysis     │ → Expert in trends and opportunities
├─────────────────────┤
│  Executive Summary  │ → Expert in synthesizing insights
└─────────────────────┘
```

**Why?** Each agent can focus deeply on its domain, leading to better results than a generalist approach.

### 2. Orchestration Pattern

The orchestrator manages agent execution order based on dependencies:

```python
# Sequential: Research must happen first
best_practices = research_agent.research(...)

# Parallel: These can run simultaneously
with ThreadPoolExecutor() as executor:
    video_future = executor.submit(video_analysis_agent.analyze, ...)
    seo_future = executor.submit(seo_optimizer_agent.optimize, ...)
    
    video_analysis = video_future.result()
    seo_optimization = seo_future.result()

# Sequential: Summary needs all previous outputs
summary = executive_summary_agent.create_summary(...)
```

**Why?** This balances efficiency (parallel where possible) with correctness (sequential where needed).

### 3. Structured Outputs with Pydantic

Every agent returns a typed Pydantic model:

```python
class VideoAnalysisReport(BaseModel):
    video_strengths: List[str]
    areas_for_improvement: List[str]
    visual_quality_score: int = Field(ge=1, le=10)
    # ... more fields
```

**Why?** 
- Type safety - catch errors early
- Validation - ensure data quality
- Documentation - models are self-documenting
- IDE support - autocomplete and type hints

### 4. LLM Integration

All agents use a common `call_llm()` function:

```python
def call_llm(
    system_prompt: str,
    user_prompt: str,
    response_format: Optional[type] = None
) -> Any:
    # Handles OpenAI API calls with structured outputs
    ...
```

**Why?** Centralized LLM logic makes it easy to:
- Switch models
- Add retry logic
- Implement caching
- Monitor usage

## Data Flow

```
User Input (video, niche, audience)
         │
         ▼
┌────────────────────┐
│  VideoInput Model  │ (Pydantic validation)
└────────────────────┘
         │
         ▼
┌────────────────────┐
│   Orchestrator     │ (Workflow management)
└────────────────────┘
         │
         ├─→ Research Agent → BestPracticesReport
         │
         ├─→ Video Analysis Agent → VideoAnalysisReport
         │
         ├─→ SEO Optimizer Agent → SEOOptimizationReport
         │
         ├─→ Trend Analysis Agent → TrendAnalysisReport
         │
         └─→ Executive Summary Agent → ExecutiveSummary
                     │
                     ▼
         ┌────────────────────┐
         │  AnalysisResult    │ (Complete output)
         └────────────────────┘
```

## Agent Implementation Pattern

Each agent follows a consistent pattern:

```python
class ExampleAgent:
    def __init__(self):
        # Define the agent's expertise and role
        self.system_prompt = """You are an expert in..."""
    
    def perform_task(self, inputs) -> OutputModel:
        # Build task-specific prompt
        user_prompt = f"""Given {inputs}, analyze..."""
        
        # Call LLM with structured output
        result = call_llm(
            system_prompt=self.system_prompt,
            user_prompt=user_prompt,
            response_format=OutputModel
        )
        
        return result
```

**Key elements:**
1. **System prompt** - Defines agent identity and expertise
2. **User prompt** - Provides specific task and context
3. **Structured output** - Returns validated Pydantic model

## Design Decisions

### Why separate agents instead of one big prompt?

**Pros of multi-agent:**
- Better focus and expertise per domain
- Easier to debug and improve individual agents
- Can run independent agents in parallel
- More maintainable and testable
- Can swap out individual agents

**Cons:**
- More API calls (but we optimize with parallelization)
- More complex orchestration
- Higher token usage

**Decision:** Multi-agent is better for this use case because the tasks are distinct and benefit from specialization.

### Why ThreadPoolExecutor instead of asyncio?

```python
# We use this:
with ThreadPoolExecutor() as executor:
    future1 = executor.submit(agent1.analyze, ...)
    future2 = executor.submit(agent2.optimize, ...)
```

**Why?** 
- OpenAI SDK is synchronous
- ThreadPoolExecutor is simpler for sync code
- Good enough for our parallelization needs
- Could switch to asyncio later if needed

### Why Pydantic v2?

Pydantic v2 provides:
- Better performance
- Native support for structured outputs
- Improved validation
- Better error messages

### Why OpenCV for video processing?

- Lightweight and fast
- Good enough for metadata extraction
- Widely supported
- Could add frame analysis later

## Extensibility

The architecture is designed for easy extension:

### Adding a new agent

1. Create agent file in `agents/`:
```python
class NewAgent:
    def __init__(self):
        self.system_prompt = "..."
    
    def perform_task(self, inputs) -> OutputModel:
        return call_llm(...)
```

2. Add output model to `models.py`:
```python
class NewAgentReport(BaseModel):
    field1: str
    field2: List[str]
```

3. Integrate in orchestrator:
```python
self.new_agent = NewAgent()
new_report = self.new_agent.perform_task(...)
```

### Adding video frame analysis

The `extract_video_frames()` utility is already implemented:

```python
frames = extract_video_frames(video_path, num_frames=5)
# Could pass frames to vision-capable LLM
```

### Adding web scraping

Could enhance Research Agent to actually search the web:

```python
import requests
from bs4 import BeautifulSoup

def search_tiktok_trends(niche: str):
    # Scrape trending hashtags, sounds, etc.
    ...
```

### Adding reflexion

Could add a feedback loop:

```python
# Initial analysis
result = copilot.analyze(...)

# Self-critique
critique = critique_agent.evaluate(result)

# Refine if needed
if critique.needs_improvement:
    result = copilot.analyze(..., previous_attempt=result)
```

## Performance Optimization

### Current optimizations:
1. **Parallel execution** - Video analysis and SEO run simultaneously
2. **Efficient prompts** - Concise but comprehensive
3. **Structured outputs** - No parsing overhead

### Future optimizations:
1. **Caching** - Cache research results for same niche
2. **Batch processing** - Analyze multiple videos together
3. **Streaming** - Stream results as they complete
4. **Model selection** - Use cheaper models for simpler tasks

## Error Handling

Current approach:
- Pydantic validates all data
- File operations check existence
- API errors bubble up to caller

Could add:
- Retry logic for API failures
- Fallback models if primary fails
- Partial results if one agent fails

## Testing Strategy

### Unit tests (not yet implemented):
```python
def test_research_agent():
    agent = ResearchAgent()
    result = agent.research(
        niche="fitness",
        target_audience="test"
    )
    assert isinstance(result, BestPracticesReport)
    assert len(result.general_tiktok_practices) > 0
```

### Integration tests:
```python
def test_full_workflow():
    copilot = TikTokCopilot()
    result = copilot.analyze(
        video_path="test_video.mp4",
        niche="test",
        target_audience="test"
    )
    assert result.processing_time_seconds > 0
```

### Evaluation:
- Compare outputs against human expert reviews
- Track recommendation effectiveness over time
- A/B test different prompt variations

## Learning Path

To understand this codebase:

1. **Start with models.py** - Understand the data structures
2. **Read one agent** - See how prompting works
3. **Study orchestrator.py** - Learn coordination patterns
4. **Compare agents** - Notice similarities and differences
5. **Experiment** - Modify prompts and see results change

## Key Takeaways

1. **Agent specialization** improves output quality
2. **Structured outputs** ensure reliability
3. **Orchestration** manages complexity
4. **Parallel execution** improves performance
5. **Type safety** catches errors early

This architecture balances simplicity, performance, and extensibility - perfect for learning and production use!
