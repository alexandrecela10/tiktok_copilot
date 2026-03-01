"""
Top Creator Video Analyzer - Analyzes sample videos from top creators.

This agent:
1. Takes the top 5 creators identified by TopCreatorsDetector
2. Analyzes 2 sample videos per creator (from their example_video_urls)
3. Extracts best practices with specific video citations
4. Identifies common patterns across top creators
5. Provides grounded examples for VideoAnalysisAgent to compare against

This prevents hallucinations by ensuring all creator comparisons cite
specific video URLs as evidence.
"""

from typing import List
from ..models import (
    TopCreatorsReport,
    TopCreatorsVideoAnalysisReport,
    CreatorVideoAnalysis,
    CreatorBestPractice
)
from ..utils import call_llm


class TopCreatorVideoAnalyzer:
    """
    Analyzes sample videos from top creators to extract grounded best practices.
    
    This agent ensures that when we compare the user's video to top creators,
    we cite specific creator videos as examples rather than making generic claims.
    """
    
    def __init__(self):
        """Initialize the Top Creator Video Analyzer."""
        # System prompt emphasizes grounding with video URLs
        self.system_prompt = """You are a TikTok video analysis expert specializing in 
identifying what makes top creators successful. Your expertise includes:
- Analyzing video content, editing, and storytelling techniques
- Identifying patterns that drive engagement
- Understanding what makes content viral
- Recognizing successful hooks, pacing, and CTAs

CRITICAL REQUIREMENT - VIDEO URL GROUNDING:
You MUST cite SPECIFIC VIDEO URLs for every best practice you identify.
- Never make claims about a creator's technique without citing the video URL where you observed it
- Include timestamps when describing specific moments
- Each best practice must reference an actual video from the creator
- This prevents hallucinations and ensures all insights are verifiable

Your role is to analyze sample videos from top creators and extract actionable,
grounded best practices that can be used to improve other creators' content."""
    
    def analyze_creator_videos(
        self,
        top_creators_report: TopCreatorsReport,
        max_creators: int = 5,
        videos_per_creator: int = 2
    ) -> TopCreatorsVideoAnalysisReport:
        """
        Analyze sample videos from top creators.
        
        This method:
        1. Takes top creators with their example video URLs
        2. Analyzes up to 2 videos per creator
        3. Extracts best practices with video citations
        4. Identifies common patterns across creators
        
        Args:
            top_creators_report: Report from TopCreatorsDetector with creator info
            max_creators: Maximum number of creators to analyze (default: 5)
            videos_per_creator: Number of videos to analyze per creator (default: 2)
            
        Returns:
            TopCreatorsVideoAnalysisReport with grounded best practices
        """
        print(f"\n   🎬 Analyzing sample videos from top {max_creators} creators...")
        
        # Get top creators with video URLs
        creators_to_analyze = []
        for creator in top_creators_report.top_creators[:max_creators]:
            if creator.example_video_urls:
                creators_to_analyze.append(creator)
        
        if not creators_to_analyze:
            print("   ⚠️  No creator video URLs available for analysis")
            # Return empty report
            return TopCreatorsVideoAnalysisReport(
                niche=top_creators_report.niche,
                creator_analyses=[],
                common_best_practices=[]
            )
        
        # Build prompt with creator video information
        creator_info_sections = []
        for i, creator in enumerate(creators_to_analyze, 1):
            video_urls = creator.example_video_urls[:videos_per_creator]
            creator_info_sections.append(f"""
CREATOR {i}: @{creator.username}
Profile: {creator.profile_url}
Followers: {creator.follower_count_display}
Content Style: {creator.content_style}
Why Successful: {creator.why_successful}
Sample Videos to Analyze: {', '.join(video_urls)}
""")
        
        creator_info = "\n".join(creator_info_sections)
        
        # Build analysis prompt
        user_prompt = f"""Analyze sample videos from top {top_creators_report.niche} creators.

{creator_info}

CRITICAL: All best practices MUST cite specific video URLs.

IMPORTANT - JSON STRUCTURE:
For EACH creator, you must return a CreatorVideoAnalysis object with this EXACT structure:
{{
  "creator_username": "@username",
  "videos_analyzed": ["url1", "url2"],  // REQUIRED: Array of video URLs you analyzed
  "best_practices": [
    {{
      "practice": "Specific technique",
      "creator_username": "@username",
      "video_url": "URL where demonstrated",
      "timestamp": "0:05",
      "why_effective": "Why it works"
    }}
  ],
  "content_patterns": ["Pattern 1", "Pattern 2"]
}}

For EACH creator listed above, provide:

1. creator_username: The @username
2. videos_analyzed: REQUIRED ARRAY - List the video URLs you analyzed (from "Sample Videos to Analyze" above)
3. best_practices: Array of 3-5 best practice objects (see structure above)
4. content_patterns: Array of 2-3 common patterns as strings

Example for ONE creator:
{{
  "creator_username": "@chef_sarah",
  "videos_analyzed": [
    "https://www.tiktok.com/@chef_sarah/video/123",
    "https://www.tiktok.com/@chef_sarah/video/456"
  ],
  "best_practices": [
    {{
      "practice": "Opens with a question that creates curiosity",
      "creator_username": "@chef_sarah",
      "video_url": "https://www.tiktok.com/@chef_sarah/video/123",
      "timestamp": "0:00-0:03",
      "why_effective": "Immediately hooks viewers by making them want to know the answer"
    }}
  ],
  "content_patterns": [
    "Fast-paced editing with quick cuts",
    "Always shows final result in first 3 seconds"
  ]
}}

After analyzing all creators, you MUST identify:

COMMON BEST PRACTICES (MANDATORY - MINIMUM 5 practices):
CRITICAL REQUIREMENT: You MUST return AT LEAST 5 common best practices.
This must be an ARRAY of CreatorBestPractice OBJECTS, NOT strings!
Identify practices that appear across MULTIPLE top creators.
If you don't find enough common practices, look for similar techniques used by different creators.

EXACT JSON STRUCTURE for common_best_practices:
[
  {{
    "practice": "Shows finished dish in first 3 seconds",
    "creator_username": "@jalalsamfit",
    "video_url": "https://www.tiktok.com/@jalalsamfit/video/123",
    "timestamp": "0:00-0:03",
    "why_effective": "Immediately hooks viewers with the end result"
  }},
  {{
    "practice": "Uses text overlays for key info",
    "creator_username": "@emilyenglishrd",
    "video_url": "https://www.tiktok.com/@emilyenglishrd/video/456",
    "timestamp": "0:05-0:10",
    "why_effective": "Makes content scannable and accessible"
  }}
]

Each common_best_practices item MUST have ALL 5 fields:
- practice (string)
- creator_username (string with @)
- video_url (full URL)
- timestamp (string like "0:05" or "0:00-0:03")
- why_effective (string)

DO NOT return strings - return OBJECTS with these exact fields.

Focus on actionable, specific techniques that can be replicated.
Always cite video URLs - never make claims without evidence.
REMEMBER: videos_analyzed is REQUIRED for each creator."""

        # Call LLM with structured output
        print(f"   🤖 Analyzing {len(creators_to_analyze)} creators...")
        analysis_report = call_llm(
            system_prompt=self.system_prompt,
            user_prompt=user_prompt,
            response_format=TopCreatorsVideoAnalysisReport,
            temperature=0.6
        )
        
        # Set the niche
        analysis_report.niche = top_creators_report.niche
        
        # Print summary
        total_practices = sum(len(ca.best_practices) for ca in analysis_report.creator_analyses)
        print(f"   ✅ Extracted {total_practices} best practices from {len(analysis_report.creator_analyses)} creators")
        print(f"   ✅ Identified {len(analysis_report.common_best_practices)} common patterns")
        
        return analysis_report


def format_creator_analysis_for_prompt(analysis: TopCreatorsVideoAnalysisReport) -> str:
    """
    Format creator video analysis for use in VideoAnalysisAgent prompt.
    
    This provides grounded examples from top creators that the VideoAnalysisAgent
    can reference when analyzing the user's video.
    
    Args:
        analysis: TopCreatorsVideoAnalysisReport with grounded best practices
        
    Returns:
        Formatted string for inclusion in prompts
    """
    if not analysis or not analysis.creator_analyses:
        return "No creator video analysis available."
    
    lines = [f"BEST PRACTICES FROM TOP {analysis.niche.upper()} CREATORS:"]
    lines.append("(Use these as benchmarks - cite specific examples when comparing)")
    lines.append("")
    
    # Common best practices (most important)
    if analysis.common_best_practices:
        lines.append("COMMON PATTERNS ACROSS TOP CREATORS:")
        for i, practice in enumerate(analysis.common_best_practices[:8], 1):
            lines.append(f"{i}. {practice.practice}")
            lines.append(f"   Example: @{practice.creator_username} - {practice.video_url}")
            if practice.timestamp:
                lines.append(f"   At: {practice.timestamp}")
            lines.append(f"   Why effective: {practice.why_effective}")
            lines.append("")
    
    # Individual creator analyses
    lines.append("INDIVIDUAL CREATOR EXAMPLES:")
    for creator_analysis in analysis.creator_analyses[:5]:
        lines.append(f"\n@{creator_analysis.creator_username}:")
        lines.append(f"Videos analyzed: {', '.join(creator_analysis.videos_analyzed[:2])}")
        
        if creator_analysis.best_practices:
            lines.append("Best practices:")
            for practice in creator_analysis.best_practices[:3]:
                lines.append(f"  • {practice.practice}")
                lines.append(f"    Video: {practice.video_url}")
                if practice.timestamp:
                    lines.append(f"    At: {practice.timestamp}")
        
        if creator_analysis.content_patterns:
            lines.append(f"Patterns: {', '.join(creator_analysis.content_patterns[:2])}")
        lines.append("")
    
    return "\n".join(lines)
