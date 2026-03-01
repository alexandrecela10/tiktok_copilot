"""
TikTok SEO Optimizer Agent - Generates keywords, hashtags, and captions.

This agent optimizes discoverability by:
1. Identifying relevant keywords for the niche and content
2. Selecting trending and niche-specific hashtags
3. Crafting engaging, SEO-optimized captions
4. Suggesting on-screen text overlays
5. Creating effective calls-to-action

The agent balances SEO optimization with natural, engaging language
that resonates with the target audience.
"""

from ..models import BestPracticesReport, SEOOptimizationReport
from ..utils import call_llm


class SEOOptimizerAgent:
    """
    Agent that optimizes video discoverability through keywords and captions.
    
    This agent focuses on maximizing reach through TikTok's search and
    recommendation algorithms while maintaining authentic engagement.
    """
    
    def __init__(self):
        """Initialize the SEO Optimizer Agent."""
        # System prompt defines the agent's SEO expertise
        self.system_prompt = """You are a TikTok SEO and discoverability expert with deep knowledge of:
- TikTok's search and recommendation algorithms
- Keyword research and optimization
- Hashtag strategy (trending, niche, and branded)
- Caption writing that balances SEO and engagement
- On-screen text that drives retention
- Call-to-action best practices

Your role is to maximize video discoverability while maintaining authentic,
engaging content that resonates with the target audience. Be strategic and data-driven."""
    
    def optimize(
        self,
        niche: str,
        target_audience: str,
        best_practices: BestPracticesReport,
        video_context: str = ""
    ) -> SEOOptimizationReport:
        """
        Generate SEO-optimized keywords, hashtags, and captions.
        
        This method creates:
        1. Primary keywords for search optimization
        2. Strategic hashtag mix (trending + niche + specific)
        3. Multiple caption options
        4. On-screen text suggestions
        5. Effective call-to-action
        
        Args:
            niche: Content niche
            target_audience: Target audience description
            best_practices: Research report with SEO guidelines
            video_context: Optional context about the video content
            
        Returns:
            SEOOptimizationReport with keywords, hashtags, and captions
        """
        # Build optimization prompt
        user_prompt = f"""Generate SEO-optimized content for a TikTok video.

NICHE: {niche}
TARGET AUDIENCE: {target_audience}
{f"VIDEO CONTEXT: {video_context}" if video_context else ""}

BEST PRACTICES:
{best_practices.general_tiktok_practices}

Create comprehensive SEO optimization:

1. PRIMARY KEYWORDS (5-8 keywords):
   - Main search terms for this niche
   - Terms the target audience searches for
   - Balance between search volume and specificity
   - Include in caption and on-screen text

2. HASHTAGS (8-12 hashtags):
   - Mix of trending, niche-specific, and targeted hashtags
   - Include 2-3 broad hashtags (high volume)
   - Include 3-4 niche hashtags (medium volume)
   - Include 3-4 specific hashtags (low volume, high relevance)
   - Consider current trending hashtags in {niche}

3. CAPTION SUGGESTIONS (3 different options):
   - Each 100-150 characters (TikTok sweet spot)
   - Hook in the first line
   - Natural keyword integration
   - Engaging and conversational tone
   - Question or statement that drives comments
   - Include relevant emojis strategically

4. ON-SCREEN TEXT SUGGESTIONS (5-7 text overlays):
   - Text to display at key moments in the video
   - Attention-grabbing phrases
   - Keyword-rich but natural
   - Formatted for readability (short, punchy)

5. CALL-TO-ACTION:
   - Specific action for viewers to take
   - Drives engagement (comment, share, follow, stitch, duet)
   - Aligned with content goals

Optimize for both discoverability AND engagement. Make it authentic to {niche}."""

        # Call LLM with structured output
        seo_report = call_llm(
            system_prompt=self.system_prompt,
            user_prompt=user_prompt,
            response_format=SEOOptimizationReport,
            temperature=0.8
        )
        
        return seo_report
