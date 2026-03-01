"""
Video Analysis Agent - Analyzes video content against best practices.

This agent evaluates the user's video by:
1. Examining video metadata (length, resolution, aspect ratio)
2. Analyzing content against best practices
3. Evaluating the hook (first 3 seconds)
4. Assessing pacing and editing
5. COMPARING with top creators in the niche
6. Providing specific, actionable recommendations

The agent uses both technical video analysis and content evaluation
to provide comprehensive feedback, including comparison with top performers.
"""

from typing import Optional
from ..models import (
    BestPracticesReport, 
    VideoAnalysisReport, 
    TopCreatorsReport,
    TopCreatorsVideoAnalysisReport
)
from ..utils import call_llm, get_video_metadata, format_duration

# Import formatters for top creators
try:
    from .top_creators_detector import format_creators_for_prompt
    from .top_creator_video_analyzer import format_creator_analysis_for_prompt
    TOP_CREATORS_AVAILABLE = True
except ImportError:
    TOP_CREATORS_AVAILABLE = False


class VideoAnalysisAgent:
    """
    Agent that analyzes video content and provides improvement recommendations.
    
    This agent combines technical video analysis with content evaluation,
    comparing the video against:
    1. Established best practices
    2. TOP 5 CREATORS in the niche (for benchmarking)
    """
    
    def __init__(self):
        """Initialize the Video Analysis Agent."""
        # System prompt defines the agent's analytical capabilities
        self.system_prompt = """You are an expert TikTok video analyst with expertise in:
- Video editing and production quality assessment
- Content structure and storytelling
- Hook effectiveness and viewer retention
- Pacing, rhythm, and engagement optimization
- Visual composition and aesthetics
- Audio quality and music selection
- Competitive analysis against top creators

CRITICAL REQUIREMENT - GROUNDING:
You MUST ground every observation with SPECIFIC TIMESTAMPS from the video.
- Never make claims about the video without citing the exact moment (timestamp)
- Use format: "0:03", "0:15", "1:23" for timestamps
- If you cannot identify a specific timestamp for an observation, DO NOT include it
- This prevents hallucinations and ensures all feedback is verifiable

Your role is to analyze videos against best practices AND compare them to what
top creators in the niche are doing. Provide specific, actionable recommendations
for improvement with timestamp evidence. Be constructive, detailed, and prioritize 
the most impactful changes."""
    
    def analyze(
        self,
        video_path: str,
        best_practices: BestPracticesReport,
        niche: str,
        target_audience: str,
        creator_video_analysis: Optional[TopCreatorsVideoAnalysisReport] = None
    ) -> VideoAnalysisReport:
        """
        Analyze a video against best practices and top creators.
        
        This method:
        1. Extracts video metadata (duration, resolution, etc.)
        2. Analyzes technical quality
        3. Evaluates content against best practices
        4. COMPARES with top 5 creators using GROUNDED VIDEO EXAMPLES
        5. Provides specific improvement recommendations with creator video citations
        
        Args:
            video_path: Path to the video file
            best_practices: Research report with evaluation criteria AND top creators
            niche: Content niche
            target_audience: Target audience description
            creator_video_analysis: Optional grounded analysis of top creator videos with URLs
            
        Returns:
            VideoAnalysisReport with detailed feedback, scores, and creator comparison with video citations
        """
        # Extract video metadata for technical analysis
        metadata = get_video_metadata(video_path)
        
        # Get grounded creator video analysis for comparison
        creator_examples_context = ""
        if creator_video_analysis and TOP_CREATORS_AVAILABLE:
            creator_examples_context = format_creator_analysis_for_prompt(creator_video_analysis)
        elif best_practices.top_creators and TOP_CREATORS_AVAILABLE:
            # Fallback to basic creator info if video analysis not available
            creator_examples_context = format_creators_for_prompt(best_practices.top_creators)
        
        # Build analysis prompt with metadata, best practices, AND grounded creator examples
        user_prompt = f"""Analyze this TikTok video and provide detailed feedback.

VIDEO METADATA:
- Duration: {format_duration(metadata['duration_seconds'])}
- Resolution: {metadata['width']}x{metadata['height']}
- Aspect Ratio: {metadata['aspect_ratio']:.2f}
- FPS: {metadata['fps']:.1f}

NICHE: {niche}
TARGET AUDIENCE: {target_audience}

BEST PRACTICES TO EVALUATE AGAINST:
{best_practices.general_tiktok_practices}

NICHE-SPECIFIC PRACTICES:
{best_practices.niche_specific_practices}

AUDIENCE INSIGHTS:
{best_practices.audience_insights}

{creator_examples_context if creator_examples_context else ""}

CRITICAL INSTRUCTION - GROUNDING REQUIREMENT:
When comparing to top creators, CITE SPECIFIC VIDEO URLs as examples.
- Reference actual creator videos (e.g., "Like @username does in https://tiktok.com/@username/video/123")
- Use the creator examples above as benchmarks
- Ground all creator comparisons with video URL citations

CRITICAL INSTRUCTION - TIMESTAMP GROUNDING:
You MUST ground ALL observations with SPECIFIC TIMESTAMPS from the video.
- For every strength, improvement area, or editing recommendation, cite the EXACT timestamp (e.g., "0:03", "0:15", "1:23")
- DO NOT make general statements without timestamp evidence
- If you cannot identify a specific moment, DO NOT include that observation
- This prevents hallucinations and ensures accuracy

IMPORTANT - JSON STRUCTURE:
Each observation must be a JSON object with these fields:
{{
  "timestamp": "0:05",
  "observation": "Strong visual hook with dynamic camera movement",
  "recommendation": "Keep this approach, it's effective"
}}

Based on the video metadata, best practices, AND comparison with top creators above, provide a comprehensive analysis:

1. VIDEO STRENGTHS (with timestamps):
   Return as array of objects with timestamp, observation, and optional recommendation.
   Example format:
   {{
     "timestamp": "0:05",
     "observation": "Strong visual hook with dynamic camera movement that immediately grabs attention",
     "recommendation": null
   }}

2. AREAS FOR IMPROVEMENT (with timestamps):
   Return as array of objects with timestamp, observation, and recommendation.
   IMPORTANT: When making recommendations, CITE specific creator videos from the examples above.
   Example format:
   {{
     "timestamp": "0:23",
     "observation": "Pacing slows down with static shot for 4 seconds, losing viewer attention",
     "recommendation": "Add a jump cut or transition to maintain energy. See how @jalalsamfit uses quick cuts at 0:15 in https://www.tiktok.com/@jalalsamfit/video/123 to keep viewers engaged."
   }}

3. EDITING RECOMMENDATIONS (with timestamps):
   Return as array of objects with timestamp, observation, and recommendation.
   IMPORTANT: When possible, cite creator video examples from above.
   Example format:
   {{
     "timestamp": "0:18",
     "observation": "Transition feels abrupt between scenes",
     "recommendation": "Add a smooth fade or swipe transition here. @emilyenglishrd uses smooth transitions at 0:12 in https://www.tiktok.com/@emilyenglishrd/video/456 to maintain flow."
   }}

4. CONTENT RECOMMENDATIONS (general):
   - Overall messaging improvements (not tied to specific moments)
   - Storytelling structure
   - Call-to-action optimization
   - Audience alignment
   - Content patterns from top creators to emulate

5. HOOK ANALYSIS (0:00-0:03):
   Return as a single object (not an array) analyzing the first 3 seconds.
   Example format:
   {{
     "timestamp": "0:00-0:03",
     "observation": "Opens with text overlay 'Watch this!' over static product shot. No movement or action in first 3 seconds.",
     "recommendation": "Start with action/movement instead of static text. Show the product being used or a dramatic reveal."
   }}

6. PACING FEEDBACK (overall):
   - Overall rhythm and flow assessment
   - Identify dead spots with timestamps if any
   - Compare pacing to what works for top creators

7. QUALITY CHECKS (binary 0/1 assessments):
   Return as array of quality check objects. Each check should assess ONE specific criterion.
   Format:
   {{
     "criterion": "Clear hook in first 3 seconds",
     "passed": true,
     "explanation": "Video opens with dynamic action at 0:00 that immediately grabs attention",
     "timestamp": "0:00-0:03"
   }}
   
   Check these criteria (add more if relevant):
   - Clear hook in first 3 seconds (0:00-0:03)
   - Good lighting and visual clarity
   - Smooth transitions between scenes
   - Appropriate pacing (not too slow/fast)
   - Clear audio quality
   - Engaging background music/sounds
   - Text overlays are readable
   - Strong call-to-action
   - Follows niche best practices
   - Matches top creator patterns
   
   For EACH check, explain what's good OR what's missing.

8. SCORES (1-10) - for backward compatibility:
   - Visual quality score
   - Engagement potential score

REMEMBER: Every observation in sections 1, 2, 3, and 5 MUST include a specific timestamp.
Be specific, actionable, and prioritize high-impact changes."""

        # Call LLM with structured output
        analysis = call_llm(
            system_prompt=self.system_prompt,
            user_prompt=user_prompt,
            response_format=VideoAnalysisReport,
            temperature=0.7
        )
        
        return analysis
