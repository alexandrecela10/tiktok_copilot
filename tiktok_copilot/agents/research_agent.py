"""
Research Expert Agent - Gathers TikTok and niche-specific best practices.

This agent has TWO main components:

1. TOP CREATORS DETECTOR
   - Finds top 5 TikTok creators in the niche
   - Ranks them by follower count
   - Used for benchmarking in Video Analysis Agent

2. ARTICLE RESEARCH
   - Searches for best practices articles from trusted sources
   - Gathers niche-specific guidelines
   - Provides audience insights

The agent uses REAL web search to gather actual sources with URLs.
"""

import os
from typing import Optional, List
from ..models import BestPracticesReport, BestPracticesLLMResponse, TopCreatorsReport
from ..utils import call_llm
from ..observability import get_logger, trace_agent as local_trace_agent, log_agent_step
from ..langfuse_integration import observe_agent, LANGFUSE_ENABLED, flush as langfuse_flush

logger = get_logger(__name__)

# Import Top Creators Detector
from .top_creators_detector import TopCreatorsDetector, format_creators_for_prompt

# Try to import web search - gracefully degrade if not available
try:
    from ..web_search import (
        search_tiktok_best_practices,
        search_tiktok_trends,
        search_audience_insights,
        format_sources_for_prompt,
        extract_source_urls,
        get_fallback_sources,
        SearchResult,
        SourceType
    )
    WEB_SEARCH_AVAILABLE = True
except ImportError:
    WEB_SEARCH_AVAILABLE = False


class ResearchAgent:
    """
    Agent that researches TikTok best practices and niche-specific guidelines.
    
    This agent has TWO main components:
    1. Top Creators Detector - Finds top 5 creators by follower count
    2. Article Research - Gathers best practices from trusted sources
    
    The top creators are passed to the Video Analysis Agent for comparison.
    """
    
    def __init__(self, use_web_search: bool = True):
        """
        Initialize the Research Agent.
        
        Args:
            use_web_search: Whether to use real web search (requires SERPER_API_KEY)
        """
        self.use_web_search = use_web_search and WEB_SEARCH_AVAILABLE
        
        # Check if Serper API key is available
        if self.use_web_search and not os.getenv("SERPER_API_KEY"):
            print("⚠️ SERPER_API_KEY not found. Web search disabled.")
            print("   Get your free key at: https://serper.dev")
            self.use_web_search = False
        
        # Initialize the Top Creators Detector (Component 1)
        self.top_creators_detector = TopCreatorsDetector(use_web_search=self.use_web_search)
        
        # System prompt defines the agent's role and expertise
        self.system_prompt = """You are a TikTok content research expert with deep knowledge of:
- TikTok algorithm mechanics and ranking factors
- Viral content patterns and engagement drivers
- Platform-specific best practices (hooks, pacing, length, captions)
- Niche-specific content strategies across various industries
- Audience psychology and behavior patterns

Your role is to research and compile comprehensive best practices that will guide
video content creation and optimization. Be specific, actionable, and data-driven."""
    
    def _search_articles(self, niche: str, target_audience: str) -> tuple:
        """
        Component 2: Search for articles from trusted sources.
        
        Source Selection Criteria:
        - Articles ONLY from trusted marketing/social media domains
        - NO videos (those come from Top Creators Detector)
        
        Returns:
            Tuple of (formatted_sources_text, list_of_urls)
        """
        all_results = []
        
        # Search for best practices articles
        print("   📄 Searching for TikTok best practices articles...")
        results = search_tiktok_best_practices(niche, num_results=4)
        all_results.extend(results)
        
        # Search for trends articles
        print("   📄 Searching for trend articles...")
        results = search_tiktok_trends(niche, num_results=3)
        all_results.extend(results)
        
        # Search for audience insights articles
        print("   📄 Searching for audience insights...")
        results = search_audience_insights(niche, target_audience, num_results=3)
        all_results.extend(results)
        
        if all_results:
            # Filter to articles only (no videos)
            articles = [r for r in all_results if r.source_type == SourceType.ARTICLE]
            
            # Store for later use in building source citations
            self._last_search_results = articles
            
            sources_text = format_sources_for_prompt(articles)
            source_urls = extract_source_urls(articles)
            
            print(f"   ✅ Found {len(articles)} verified article sources")
            
            return sources_text, source_urls
        else:
            self._last_search_results = []
            print("   ⚠️ No article results found, using fallback sources")
            return "", get_fallback_sources(niche)
    
    def research(
        self,
        niche: str,
        target_audience: str,
        goal_video_url: Optional[str] = None
    ) -> BestPracticesReport:
        """
        Research TikTok best practices for the given niche and audience.
        
        This method runs TWO components:
        1. Top Creators Detector - Finds top 5 creators by follower count
        2. Article Research - Gathers best practices from trusted sources
        
        Args:
            niche: Content niche (e.g., "fitness", "cooking")
            target_audience: Description of target audience
            goal_video_url: Optional URL of reference video
            
        Returns:
            BestPracticesReport with top creators and article sources
        """
        # Use local trace_agent for console logging + Langfuse for UI
        with local_trace_agent("ResearchAgent", inputs={
            "niche": niche,
            "target_audience": target_audience,
            "goal_video_url": goal_video_url
        }) as trace:
            
            print("\n" + "="*60)
            print("📚 RESEARCH AGENT - Two-Part Analysis")
            print("="*60)
            logger.info(f"Starting research for niche='{niche}', audience='{target_audience}'")
            
            # =====================================================================
            # COMPONENT 1: Top Creators Detection
            # =====================================================================
            print("\n🔹 PART 1: Top Creators Detection")
            print("-" * 40)
            log_agent_step("ResearchAgent", "Top Creators Detection", f"niche={niche}")
            
            top_creators_report = None
            if self.use_web_search:
                top_creators_report = self.top_creators_detector.detect(niche)
            else:
                print("   ⚠️ Web search disabled - skipping top creators detection")
                logger.warning("Web search disabled - skipping top creators detection")
            
            # =====================================================================
            # COMPONENT 2: Article Research
            # =====================================================================
            print("\n🔹 PART 2: Article Research")
            print("-" * 40)
            log_agent_step("ResearchAgent", "Article Research", f"niche={niche}")
            
            web_sources_text = ""
            source_urls = []
            
            if self.use_web_search:
                web_sources_text, source_urls = self._search_articles(niche, target_audience)
            
            # Include top creators info in the prompt for context
            creators_context = ""
            if top_creators_report:
                creators_context = format_creators_for_prompt(top_creators_report)
            
            # Build the research prompt with real sources
            user_prompt = f"""Research and compile best practices for TikTok content creation.

NICHE: {niche}
TARGET AUDIENCE: {target_audience}
{f"GOAL VIDEO URL: {goal_video_url}" if goal_video_url else ""}

{creators_context if creators_context else ""}

{web_sources_text if web_sources_text else ""}

Based on the top creators above, the article sources, and your knowledge, provide comprehensive, actionable best practices covering:

1. GENERAL TIKTOK BEST PRACTICES:
   - Optimal video length and pacing
   - Hook strategies (first 3 seconds)
   - Visual quality and editing style
   - Audio/music usage
   - Text overlay best practices
   - Caption structure and CTAs
   - Hashtag strategies
   - Posting timing and frequency

2. NICHE-SPECIFIC PRACTICES:
   - Content formats that work well in {niche}
   - Common mistakes to avoid in {niche}
   - Successful content patterns in {niche}
   - Key topics and themes that resonate
   - Visual style preferences for {niche}
   - What the top creators in this niche do differently

3. TARGET AUDIENCE INSIGHTS:
   - What {target_audience} responds to
   - Content consumption patterns
   - Engagement triggers
   - Language and tone preferences
   - Pain points and interests

{f'''4. GOAL VIDEO ANALYSIS:
   - Analyze what makes {goal_video_url} successful
   - Identify replicable elements
   - Note unique strengths''' if goal_video_url else ''}

Be specific with numbers, examples, and actionable recommendations."""

            # Call LLM with structured output (using simpler model without top_creators)
            print("\n   🤖 Synthesizing research...")
            log_agent_step("ResearchAgent", "LLM Synthesis", "Generating best practices report")
            llm_response = call_llm(
                system_prompt=self.system_prompt,
                user_prompt=user_prompt,
                response_format=BestPracticesLLMResponse,  # Use simpler model
                temperature=0.7
            )
            
            # Build source citations from web search results
            from ..models import SourceCitation
            source_citations = []
            if self.use_web_search and hasattr(self, '_last_search_results'):
                for result in self._last_search_results:
                    # Handle source_type - could be enum or string
                    relevance = "Research"
                    if hasattr(result, 'source_type'):
                        if hasattr(result.source_type, 'value'):
                            relevance = result.source_type.value
                        else:
                            relevance = str(result.source_type)
                    
                    source_citations.append(SourceCitation(
                        title=result.title,
                        url=result.url,
                        relevance=relevance
                    ))
            
            # Convert to full BestPracticesReport and attach additional data
            report = BestPracticesReport(
                general_tiktok_practices=llm_response.general_tiktok_practices,
                niche_specific_practices=llm_response.niche_specific_practices,
                audience_insights=llm_response.audience_insights,
                goal_video_analysis=llm_response.goal_video_analysis,
                top_creators=top_creators_report,  # Attach top creators
                sources=source_urls if source_urls else [],  # Deprecated
                source_citations=source_citations  # New detailed citations
            )
            
            # Set trace outputs for observability
            trace.outputs = {
                "top_creators_count": len(top_creators_report.top_creators) if top_creators_report else 0,
                "article_sources_count": len(source_urls),
                "has_goal_video_analysis": bool(report.goal_video_analysis)
            }
            
            print("\n" + "="*60)
            print("✅ Research complete!")
            print(f"   👑 Top creators: {len(top_creators_report.top_creators) if top_creators_report else 0}")
            print(f"   📄 Article sources: {len(source_urls)}")
            print("="*60)
            
            return report
