"""
Top Creators Detector - Finds top 5 TikTok creators in a niche.

This agent is responsible for:
1. Finding the top 5 TikTok creators in a specific niche
2. Ranking them by follower count
3. Analyzing their content style and success factors
4. Providing example video URLs for comparison

The detected creators are used by the Video Analysis Agent
to compare the user's video against top performers.
"""

import os
from typing import Optional, List
from ..models import TopCreatorsReport, TikTokCreator
from ..utils import call_llm
from ..langfuse_integration import observe_agent, LANGFUSE_ENABLED

# Try to import web search
try:
    from ..web_search import (
        search_web,
        SearchResult,
        SourceType
    )
    WEB_SEARCH_AVAILABLE = True
except ImportError:
    WEB_SEARCH_AVAILABLE = False


class TopCreatorsDetector:
    """
    Detects and ranks top TikTok creators in a specific niche.
    
    This agent searches for top creators, ranks them by follower count,
    and analyzes their content patterns for benchmarking purposes.
    """
    
    def __init__(self, use_web_search: bool = True):
        """
        Initialize the Top Creators Detector.
        
        Args:
            use_web_search: Whether to use web search (requires SERPER_API_KEY)
        """
        self.use_web_search = use_web_search and WEB_SEARCH_AVAILABLE
        
        # Check if Serper API key is available
        if self.use_web_search and not os.getenv("SERPER_API_KEY"):
            print("⚠️ SERPER_API_KEY not found. Web search disabled.")
            self.use_web_search = False
        
        # System prompt for the LLM to analyze and structure creator data
        self.system_prompt = """You are a TikTok expert who specializes in identifying 
top creators in specific niches. You have deep knowledge of:
- Popular TikTok creators across various niches
- Follower counts and engagement metrics
- Content styles and success patterns
- What makes creators successful in their niche

Your role is to identify the TOP 10 creators in a given niche, ranked by follower count.
Be accurate with usernames and provide real, verifiable TikTok creators."""

    def _search_top_creators(self, niche: str) -> List[SearchResult]:
        """
        Search for top TikTok creators in the niche.
        
        Args:
            niche: The content niche to search for
            
        Returns:
            List of search results about top creators
        """
        if not self.use_web_search:
            return []
        
        all_results = []
        
        # Search 1: Top creators lists
        print("   🔍 Searching for top creator lists...")
        query1 = f"top TikTok creators {niche} 2024 most followers"
        results = search_web(query1, num_results=5)
        all_results.extend(results)
        
        # Search 2: Influencer rankings
        print("   🔍 Searching for influencer rankings...")
        query2 = f"best TikTok influencers {niche} follower count ranking"
        results = search_web(query2, num_results=5)
        all_results.extend(results)
        
        # Search 3: Niche-specific creators
        print("   🔍 Searching for niche-specific creators...")
        query3 = f"most popular {niche} TikTokers to follow 2024"
        results = search_web(query3, num_results=5)
        all_results.extend(results)
        
        return all_results
    
    def _format_search_results(self, results: List[SearchResult]) -> str:
        """Format search results for the LLM prompt."""
        if not results:
            return "No web search results available."
        
        lines = ["WEB SEARCH RESULTS ABOUT TOP CREATORS:"]
        for i, r in enumerate(results[:10], 1):  # Limit to top 10
            lines.append(f"\n[{i}] {r.title}")
            lines.append(f"    URL: {r.url}")
            lines.append(f"    Info: {r.snippet}")
        
        return "\n".join(lines)
    
    def detect(self, niche: str) -> TopCreatorsReport:
        """
        Detect the top 5 TikTok creators in a niche.
        
        This method:
        1. Searches the web for top creator lists and rankings
        2. Uses LLM to identify and rank the top 5 creators
        3. Analyzes their content patterns and success factors
        
        Args:
            niche: The content niche (e.g., "fitness", "cooking")
            
        Returns:
            TopCreatorsReport with top 5 creators ranked by follower count
        """
        print(f"\n   👑 Detecting top creators in '{niche}' niche...")
        
        # Search for top creators
        search_results = self._search_top_creators(niche)
        search_text = self._format_search_results(search_results)
        source_urls = [r.url for r in search_results[:5]]
        
        # Build the prompt
        user_prompt = f"""Identify the TOP 5 TikTok creators in the "{niche}" niche.

{search_text}

Based on the search results above and your knowledge, provide:

1. TOP 10 CREATORS (ranked by follower count, highest first):
   For each creator, provide:
   - Username (exact TikTok username without @)
   - Profile URL (https://www.tiktok.com/@username)
   - Follower count (as a number if known, or estimate)
   - Follower count display (e.g., "2.5M", "800K")
   - Content style (brief description of their typical content)
   - Why they're successful (key factors)
   - Example video URLs (1-2 viral videos if available)

2. COMMON PATTERNS:
   - What content patterns do these top creators share?
   - What makes their content successful?

3. KEY SUCCESS FACTORS:
   - List 3-5 key factors that make these creators successful

IMPORTANT:
- Only include REAL TikTok creators with verifiable accounts
- Rank by follower count (highest first)
- Focus on creators specifically known for {niche} content
- Provide actual TikTok profile URLs"""

        # Call LLM to analyze and structure the data
        report = call_llm(
            system_prompt=self.system_prompt,
            user_prompt=user_prompt,
            response_format=TopCreatorsReport,
            temperature=0.5  # Lower temperature for more factual output
        )
        
        # Add source URLs
        report.sources = source_urls
        report.niche = niche
        
        # Print summary
        print(f"   ✅ Found {len(report.top_creators)} top creators:")
        for i, creator in enumerate(report.top_creators[:5], 1):
            print(f"      {i}. @{creator.username} ({creator.follower_count_display} followers)")
        
        return report


def format_creators_for_prompt(report: TopCreatorsReport) -> str:
    """
    Format top creators report for use in other agent prompts.
    
    Args:
        report: TopCreatorsReport with top creators
        
    Returns:
        Formatted string for inclusion in prompts
    """
    if not report or not report.top_creators:
        return "No top creators data available."
    
    lines = [f"TOP 5 TIKTOK CREATORS IN {report.niche.upper()} NICHE:"]
    lines.append("(Ranked by follower count - use these as benchmarks)")
    lines.append("")
    
    for i, creator in enumerate(report.top_creators[:5], 1):
        lines.append(f"{i}. @{creator.username} ({creator.follower_count_display} followers)")
        lines.append(f"   Profile: {creator.profile_url}")
        lines.append(f"   Style: {creator.content_style}")
        lines.append(f"   Success factors: {creator.why_successful}")
        if creator.example_video_urls:
            lines.append(f"   Example videos: {', '.join(creator.example_video_urls[:2])}")
        lines.append("")
    
    if report.common_patterns:
        lines.append(f"COMMON PATTERNS: {report.common_patterns}")
    
    if report.key_success_factors:
        lines.append(f"KEY SUCCESS FACTORS: {', '.join(report.key_success_factors)}")
    
    return "\n".join(lines)
