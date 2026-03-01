"""
Data models for TikTok Copilot.

These Pydantic models define the structure of inputs and outputs for each agent,
ensuring type safety and validation throughout the system.
"""

from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime


class VideoInput(BaseModel):
    """
    Input data for video analysis.
    
    Attributes:
        video_path: Path to the video file to analyze
        niche: The content niche (e.g., "fitness", "cooking", "tech reviews")
        target_audience: Description of the intended audience
        goal_video_url: Optional URL of a reference video to emulate
    """
    video_path: str
    niche: str
    target_audience: str
    goal_video_url: Optional[str] = None


class TikTokCreator(BaseModel):
    """
    Represents a top TikTok creator in a specific niche.
    
    Used for benchmarking and comparison with user's content.
    """
    username: str = Field(
        description="TikTok username (without @)"
    )
    profile_url: str = Field(
        default="",
        description="Full URL to creator's TikTok profile"
    )
    follower_count: Optional[int] = Field(
        default=None,
        description="Number of followers (if available)"
    )
    follower_count_display: str = Field(
        default="Unknown",
        description="Human-readable follower count (e.g., '1.2M', '500K')"
    )
    niche: Optional[str] = Field(
        default=None,
        description="The niche this creator is known for (optional, inherited from parent)"
    )
    content_style: str = Field(
        default="",
        description="Brief description of their content style"
    )
    why_successful: str = Field(
        default="",
        description="Why this creator is successful in the niche"
    )
    example_video_urls: List[str] = Field(
        default_factory=list,
        description="URLs to example viral videos from this creator"
    )


class CreatorBestPractice(BaseModel):
    """
    A best practice observed from a top creator's video.
    
    Grounded with specific video URL to prevent hallucinations.
    """
    practice: str = Field(
        description="The best practice or technique observed"
    )
    creator_username: str = Field(
        description="Which creator demonstrated this (e.g., '@username')"
    )
    video_url: str = Field(
        description="URL to the specific video showing this practice"
    )
    timestamp: Optional[str] = Field(
        default=None,
        description="Timestamp in the video where this is shown (e.g., '0:05')"
    )
    why_effective: str = Field(
        description="Why this practice is effective"
    )


class CreatorVideoAnalysis(BaseModel):
    """
    Analysis of sample videos from a top creator.
    
    Contains grounded observations from actual videos.
    """
    creator_username: str = Field(
        description="Creator's username"
    )
    videos_analyzed: List[str] = Field(
        description="URLs of videos analyzed"
    )
    best_practices: List[CreatorBestPractice] = Field(
        description="Best practices observed with video citations"
    )
    content_patterns: List[str] = Field(
        description="Common patterns across their videos"
    )


class TopCreatorsVideoAnalysisReport(BaseModel):
    """
    Analysis of sample videos from all top creators.
    
    Used to ground video analysis with specific creator examples.
    """
    niche: str = Field(
        description="The niche analyzed"
    )
    creator_analyses: List[CreatorVideoAnalysis] = Field(
        description="Analysis for each creator"
    )
    common_best_practices: List[CreatorBestPractice] = Field(
        description="Best practices common across multiple top creators with video citations"
    )


class TopCreatorsReport(BaseModel):
    """
    Output from the Top Creators Detector.
    
    Contains the top 5 TikTok creators in the niche, ranked by follower count.
    Used for benchmarking and comparison with user's content.
    """
    niche: str = Field(
        description="The niche these creators are in"
    )
    top_creators: List[TikTokCreator] = Field(
        description="Top 5 creators in the niche, ranked by follower count"
    )
    common_patterns: str = Field(
        default="",
        description="Common content patterns among top creators"
    )
    key_success_factors: List[str] = Field(
        default_factory=list,
        description="Key factors that make these creators successful"
    )
    sources: List[str] = Field(
        default_factory=list,
        description="Sources used to find these creators"
    )


class BestPracticesLLMResponse(BaseModel):
    """
    LLM response model for best practices (excludes top_creators).
    
    This is used internally - the LLM fills this, then we convert
    to BestPracticesReport and attach top_creators manually.
    """
    general_tiktok_practices: str = Field(
        description="General TikTok best practices (hooks, pacing, length, etc.)"
    )
    niche_specific_practices: str = Field(
        description="Best practices specific to the content niche"
    )
    audience_insights: str = Field(
        description="Insights about the target audience preferences"
    )
    goal_video_analysis: Optional[str] = Field(
        default=None,
        description="Analysis of the goal video if provided"
    )


class SourceCitation(BaseModel):
    """
    A citation for a source used in research.
    """
    title: str = Field(
        description="Title of the article or source"
    )
    url: str = Field(
        description="URL of the source"
    )
    relevance: str = Field(
        description="What this source was used for (e.g., 'General TikTok best practices', 'Niche-specific insights')"
    )


class BestPracticesReport(BaseModel):
    """
    Output from the Research Expert Agent.
    
    Contains comprehensive best practices for TikTok content creation,
    including general TikTok guidelines and niche-specific recommendations.
    All practices should be grounded with source citations where applicable.
    """
    general_tiktok_practices: str = Field(
        description="General TikTok best practices (hooks, pacing, length, etc.)"
    )
    niche_specific_practices: str = Field(
        description="Best practices specific to the content niche"
    )
    audience_insights: str = Field(
        description="Insights about the target audience preferences"
    )
    goal_video_analysis: Optional[str] = Field(
        default=None,
        description="Analysis of the goal video if provided"
    )
    top_creators: Optional[TopCreatorsReport] = Field(
        default=None,
        description="Top 5 creators in the niche for benchmarking"
    )
    sources: List[str] = Field(
        default_factory=list,
        description="Sources used for research (articles only) - DEPRECATED, use source_citations"
    )
    source_citations: List[SourceCitation] = Field(
        default_factory=list,
        description="Detailed source citations with titles, URLs, and relevance"
    )
    timestamp: datetime = Field(default_factory=datetime.now)


class QualityCheck(BaseModel):
    """
    A binary quality check (pass/fail) with explanation.
    
    Used to decompose video quality into specific, measurable criteria.
    Each check is either 0 (missing/fail) or 1 (present/pass).
    """
    criterion: str = Field(
        description="What is being checked (e.g., 'Clear hook in first 3 seconds')"
    )
    passed: bool = Field(
        description="Whether this criterion is met (True=1, False=0)"
    )
    explanation: str = Field(
        description="Why it passed or what's missing"
    )
    timestamp: Optional[str] = Field(
        default=None,
        description="Timestamp reference if applicable"
    )


class TimestampedObservation(BaseModel):
    """
    A grounded observation tied to a specific moment in the video.
    
    This prevents hallucinations by requiring the LLM to cite specific
    timestamps for each observation.
    """
    timestamp: str = Field(
        description="Timestamp in format MM:SS or SS (e.g., '0:03', '0:15', '1:23')"
    )
    observation: str = Field(
        description="What is observed at this specific moment in the video"
    )
    recommendation: Optional[str] = Field(
        default=None,
        description="Specific recommendation for this moment (if applicable)"
    )


class VideoAnalysisReport(BaseModel):
    """
    Output from the Video Analysis Agent.
    
    Provides detailed feedback on the video content and editing recommendations.
    All observations are grounded with specific timestamps to prevent hallucinations.
    """
    video_strengths: List[TimestampedObservation] = Field(
        description="What the video does well, with specific timestamps as evidence"
    )
    areas_for_improvement: List[TimestampedObservation] = Field(
        description="Aspects that need improvement, with specific timestamps showing the issue"
    )
    editing_recommendations: List[TimestampedObservation] = Field(
        description="Specific editing suggestions with timestamps indicating where to apply them"
    )
    content_recommendations: List[str] = Field(
        description="Overall content and messaging improvements (not tied to specific moments)"
    )
    hook_analysis: TimestampedObservation = Field(
        description="Analysis of the opening hook (first 3 seconds) with timestamp 0:00-0:03"
    )
    pacing_feedback: str = Field(
        description="Overall feedback on video pacing and rhythm"
    )
    quality_checks: List[QualityCheck] = Field(
        default_factory=list,
        description="Binary quality checks (0/1) with explanations for what's good and what's missing"
    )
    visual_quality_score: int = Field(
        ge=1, le=10,
        description="Visual quality rating (1-10) - DEPRECATED, use quality_checks instead"
    )
    engagement_potential_score: int = Field(
        ge=1, le=10,
        description="Predicted engagement potential (1-10) - DEPRECATED, use quality_checks instead"
    )


class SEOOptimizationReport(BaseModel):
    """
    Output from the TikTok SEO Optimizer Agent.
    
    Contains optimized keywords, hashtags, and caption suggestions.
    """
    primary_keywords: List[str] = Field(
        description="Main keywords to include in caption and video"
    )
    hashtags: List[str] = Field(
        description="Recommended hashtags (including trending and niche-specific)"
    )
    caption_suggestions: List[str] = Field(
        description="Multiple caption options optimized for engagement"
    )
    on_screen_text_suggestions: List[str] = Field(
        description="Text overlays to add to the video"
    )
    call_to_action: str = Field(
        description="Recommended call-to-action for the caption"
    )


class SourcedTrend(BaseModel):
    """
    A trend observation with source citation.
    
    This prevents hallucinations by requiring the LLM to cite where
    each trend was observed. Sources must be verifiable.
    """
    trend: str = Field(
        description="The trend or pattern observed"
    )
    source: str = Field(
        description="Where this trend was observed (e.g., 'TikTok creator analysis', 'Article', 'Top creator content')"
    )
    evidence: Optional[str] = Field(
        default=None,
        description="Supporting evidence - specific creator examples or general observations (NOT fabricated metrics)"
    )
    source_url: Optional[str] = Field(
        default=None,
        description="URL of the source if it's an online article or resource"
    )


class TrendAnalysisReport(BaseModel):
    """
    Output from the Trend Analysis Agent.
    
    Identifies current trends and future content opportunities.
    All trends are grounded with source citations to prevent hallucinations.
    """
    current_trends: List[SourcedTrend] = Field(
        description="Trending topics in the niche with source citations"
    )
    audience_interests: List[SourcedTrend] = Field(
        description="What the target audience is currently interested in with source citations"
    )
    content_gaps: List[SourcedTrend] = Field(
        description="Underserved topics with opportunity and source citations"
    )
    future_content_ideas: List[str] = Field(
        description="Specific video ideas for future content (derived from sourced trends)"
    )
    trending_sounds: List[str] = Field(
        default_factory=list,
        description="Popular audio/music trends to consider"
    )


class ExecutiveSummary(BaseModel):
    """
    Final output from the Executive Summary Agent.
    
    Consolidates all agent outputs into a clear, actionable report.
    """
    overall_assessment: str = Field(
        description="High-level summary of the video analysis"
    )
    top_3_priorities: List[str] = Field(
        description="The three most important actions to take"
    )
    best_practices_summary: str = Field(
        description="Key best practices relevant to this video"
    )
    video_feedback: str = Field(
        description="Consolidated video analysis and recommendations"
    )
    seo_recommendations: str = Field(
        description="SEO and discoverability recommendations"
    )
    trend_opportunities: str = Field(
        description="Trending topics and future content ideas"
    )
    recommended_caption: str = Field(
        description="Final recommended caption with hashtags"
    )
    recommended_on_screen_text: List[str] = Field(
        description="Text overlays to add to the video"
    )
    estimated_impact: str = Field(
        description="Expected impact of implementing recommendations"
    )


class AnalysisResult(BaseModel):
    """
    Complete output from TikTok Copilot.
    
    Contains all agent reports and the final executive summary.
    """
    video_input: VideoInput
    best_practices: BestPracticesReport
    creator_video_analysis: Optional[TopCreatorsVideoAnalysisReport] = Field(
        default=None,
        description="Grounded analysis of top creator videos with URL citations"
    )
    video_analysis: VideoAnalysisReport
    seo_optimization: SEOOptimizationReport
    trend_analysis: TrendAnalysisReport
    executive_summary: ExecutiveSummary
    processing_time_seconds: float
    timestamp: datetime = Field(default_factory=datetime.now)
