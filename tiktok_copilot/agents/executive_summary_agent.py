"""
Executive Summary Agent - Compiles all insights into actionable report.

This agent synthesizes outputs from all other agents into:
1. Clear, prioritized recommendations
2. Actionable next steps
3. Final caption and text suggestions
4. Expected impact assessment

The agent acts as the final layer, making complex analysis accessible
and immediately actionable for the creator.
"""

from ..models import (
    BestPracticesReport,
    VideoAnalysisReport,
    SEOOptimizationReport,
    TrendAnalysisReport,
    ExecutiveSummary
)
from ..utils import call_llm


class ExecutiveSummaryAgent:
    """
    Agent that compiles all analysis into a clear, actionable summary.
    
    This agent is the final step, transforming detailed reports into
    a concise, prioritized action plan.
    """
    
    def __init__(self):
        """Initialize the Executive Summary Agent."""
        # System prompt defines the agent's synthesis role
        self.system_prompt = """You are an executive content strategist who synthesizes complex
analysis into clear, actionable recommendations. Your expertise includes:
- Prioritizing recommendations by impact
- Communicating insights clearly and concisely
- Creating actionable next steps
- Balancing multiple perspectives into coherent strategy

Your role is to take detailed reports from multiple agents and create a
comprehensive yet digestible summary that creators can immediately act on.
Be clear, prioritized, and action-oriented."""
    
    def _format_timestamped_observations(self, observations):
        """
        Format a list of TimestampedObservation objects into readable text.
        
        Args:
            observations: List of TimestampedObservation objects
            
        Returns:
            Formatted string with each observation on a new line
        """
        if not observations:
            return "None"
        
        formatted = []
        for obs in observations:
            text = f"  [{obs.timestamp}] {obs.observation}"
            if obs.recommendation:
                text += f" → {obs.recommendation}"
            formatted.append(text)
        
        return '\n'.join(formatted)
    
    def _format_single_observation(self, observation):
        """
        Format a single TimestampedObservation object into readable text.
        
        Args:
            observation: TimestampedObservation object
            
        Returns:
            Formatted string
        """
        text = f"  [{observation.timestamp}] {observation.observation}"
        if observation.recommendation:
            text += f"\n  → Recommendation: {observation.recommendation}"
        return text
    
    def _format_sourced_trends(self, trends):
        """
        Format a list of SourcedTrend objects into readable text.
        
        Args:
            trends: List of SourcedTrend objects
            
        Returns:
            Formatted string with each trend on a new line
        """
        if not trends:
            return "None"
        
        formatted = []
        for trend in trends:
            text = f"  • {trend.trend}"
            text += f"\n    Source: {trend.source}"
            if trend.evidence:
                text += f"\n    Evidence: {trend.evidence}"
            formatted.append(text)
        
        return '\n'.join(formatted)
    
    def create_summary(
        self,
        best_practices: BestPracticesReport,
        video_analysis: VideoAnalysisReport,
        seo_optimization: SEOOptimizationReport,
        trend_analysis: TrendAnalysisReport,
        niche: str,
        target_audience: str
    ) -> ExecutiveSummary:
        """
        Create executive summary from all agent reports.
        
        This method:
        1. Synthesizes insights from all agents
        2. Prioritizes recommendations by impact
        3. Creates final caption and text suggestions
        4. Assesses expected impact
        
        Args:
            best_practices: Research agent output
            video_analysis: Video analysis agent output
            seo_optimization: SEO optimizer agent output
            trend_analysis: Trend analysis agent output
            niche: Content niche
            target_audience: Target audience description
            
        Returns:
            ExecutiveSummary with consolidated, actionable recommendations
        """
        # Build comprehensive summary prompt
        user_prompt = f"""Create an executive summary from the following analysis reports.

NICHE: {niche}
TARGET AUDIENCE: {target_audience}

=== BEST PRACTICES RESEARCH ===
General TikTok Practices: {best_practices.general_tiktok_practices}
Niche-Specific: {best_practices.niche_specific_practices}
Audience Insights: {best_practices.audience_insights}

=== VIDEO ANALYSIS ===
Strengths:
{self._format_timestamped_observations(video_analysis.video_strengths)}

Improvements Needed:
{self._format_timestamped_observations(video_analysis.areas_for_improvement)}

Editing Recommendations:
{self._format_timestamped_observations(video_analysis.editing_recommendations)}

Content Recommendations: {', '.join(video_analysis.content_recommendations)}

Hook Analysis:
{self._format_single_observation(video_analysis.hook_analysis)}

Pacing: {video_analysis.pacing_feedback}
Visual Quality: {video_analysis.visual_quality_score}/10
Engagement Potential: {video_analysis.engagement_potential_score}/10

=== SEO OPTIMIZATION ===
Keywords: {', '.join(seo_optimization.primary_keywords)}
Hashtags: {' '.join(seo_optimization.hashtags)}
Caption Options: {seo_optimization.caption_suggestions}
On-Screen Text: {seo_optimization.on_screen_text_suggestions}
CTA: {seo_optimization.call_to_action}

=== TREND ANALYSIS ===
Current Trends:
{self._format_sourced_trends(trend_analysis.current_trends)}

Audience Interests:
{self._format_sourced_trends(trend_analysis.audience_interests)}

Content Gaps:
{self._format_sourced_trends(trend_analysis.content_gaps)}

Future Ideas: {', '.join(trend_analysis.future_content_ideas[:5])}

Create a comprehensive executive summary:

1. OVERALL ASSESSMENT (2-3 sentences):
   - High-level evaluation of the video
   - Current state and potential

2. TOP 3 PRIORITIES (most important actions):
   - The 3 changes that will have the biggest impact
   - Specific and immediately actionable
   - Ordered by priority

3. BEST PRACTICES SUMMARY (1 paragraph):
   - Key best practices most relevant to this video
   - What to focus on

4. VIDEO FEEDBACK (2 paragraphs):
   - Consolidated analysis of strengths and weaknesses
   - Specific editing and content recommendations
   - Prioritized by impact

5. SEO RECOMMENDATIONS (1 paragraph):
   - How to optimize for discoverability
   - Key keywords and hashtag strategy

6. TREND OPPORTUNITIES (1 paragraph):
   - How to leverage current trends
   - Future content direction

7. RECOMMENDED CAPTION:
   - Choose the BEST caption from the options
   - Include hashtags
   - Final, ready-to-use version

8. RECOMMENDED ON-SCREEN TEXT (3-5 items):
   - Most impactful text overlays
   - When/where to display them

9. ESTIMATED IMPACT:
   - Expected results if recommendations are implemented
   - Realistic projections for reach and engagement

Be clear, concise, and action-oriented. Make this immediately useful."""

        # Call LLM with structured output
        summary = call_llm(
            system_prompt=self.system_prompt,
            user_prompt=user_prompt,
            response_format=ExecutiveSummary,
            temperature=0.7
        )
        
        return summary
