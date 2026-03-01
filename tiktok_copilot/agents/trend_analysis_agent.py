"""
Trend Analysis Agent - Identifies trends and future content opportunities.

This agent discovers:
1. Current trending topics in the niche
2. What the target audience is interested in
3. Content gaps and opportunities
4. Future video ideas
5. Trending sounds and formats

The agent helps creators stay ahead of trends and plan strategic content
that aligns with audience interests.
"""

from ..models import TrendAnalysisReport
from ..utils import call_llm


class TrendAnalysisAgent:
    """
    Agent that analyzes trends and identifies content opportunities.
    
    This agent helps creators understand what's working now and what
    content to create next for maximum impact.
    """
    
    def __init__(self):
        """Initialize the Trend Analysis Agent."""
        # System prompt defines the agent's trend expertise
        self.system_prompt = """You are a TikTok trend analyst and content strategist with expertise in:
- Identifying emerging trends before they peak
- Understanding audience behavior and interests
- Spotting content gaps and opportunities
- Predicting viral content patterns
- Analyzing trending sounds, formats, and challenges
- Strategic content planning

CRITICAL REQUIREMENT - SOURCE GROUNDING:
You MUST cite SOURCES for every trend observation.
- Never make claims about trends without specifying where you observed them
- Valid sources: "TikTok search trends", "Google Trends", "Industry research", "Social listening", "Platform analytics"
- Include specific evidence when available (search volume, view counts, engagement metrics)
- This prevents hallucinations and ensures all insights are verifiable

Your role is to identify current trends and future opportunities that align
with the creator's niche and target audience. Be forward-thinking, strategic,
and always ground your insights with source citations."""
    
    def analyze_trends(
        self,
        niche: str,
        target_audience: str
    ) -> TrendAnalysisReport:
        """
        Analyze trends and identify content opportunities.
        
        This method:
        1. Identifies current trending topics in the niche
        2. Analyzes target audience interests
        3. Finds content gaps with opportunity
        4. Generates specific future content ideas
        5. Identifies trending sounds/formats
        
        Args:
            niche: Content niche
            target_audience: Target audience description
            
        Returns:
            TrendAnalysisReport with trends and content ideas
        """
        # Build trend analysis prompt
        user_prompt = f"""Analyze trends for {niche} targeting {target_audience}.

CRITICAL ANTI-HALLUCINATION RULES:
1. NEVER invent specific data like "spike in searches for X" unless you have real evidence
2. NEVER claim specific search volumes, view counts, or metrics you cannot verify
3. ALL trends MUST cite realistic sources (TikTok/Google Trends, research, social listening)
4. If you observe a pattern, describe it generally - do NOT fabricate specific numbers
5. Use phrases like "observed interest in" NOT "spike in searches for" unless you have data

ACCEPTABLE SOURCES (must be verifiable):
- TikTok trend studies or data you can reference
- Online articles/resources with accessible URLs
- Creator content patterns you can cite with specific examples

EXAMPLES:
✅ "High-protein meal prep is trending" (source: Observed in top creator content - @jalalsamfit, @emilyenglishrd)
✅ "Meal prep containers are popular" (source: Article - [URL if available])
✅ "Quick recipes under 60 seconds perform well" (source: TikTok creator analysis)

NOT ACCEPTABLE:
❌ "Spike in searches for 'one pan recipes'" (fabricated metric)
❌ "45% increase in meal prep content" (unverifiable percentage)
❌ Vague sources like "social listening" without specifics

JSON FORMAT for trends/interests/gaps:
{{
  "trend": "Description of observed pattern",
  "source": "Where you observed this (must be verifiable)",
  "evidence": "Specific creator examples or general observations (NOT fabricated metrics)",
  "source_url": "URL if source is an online article (optional)"
}}

IMPORTANT: If citing an article or online resource, include the source_url field.

Provide:

1. CURRENT TRENDS (5-8): What's trending NOW with sources
2. AUDIENCE INTERESTS (5-8): What they want with sources  
3. CONTENT GAPS (4-6): Opportunities with sources
4. FUTURE IDEAS (8-12): Specific video concepts
5. TRENDING SOUNDS: Popular audio (if applicable)

Be specific and cite sources for sections 1-3."""

        # Call LLM with structured output
        trend_report = call_llm(
            system_prompt=self.system_prompt,
            user_prompt=user_prompt,
            response_format=TrendAnalysisReport,
            temperature=0.8
        )
        
        return trend_report
