"""
Web Search Utility for TikTok Copilot

Provides real web search capabilities using the Serper API.
This allows agents to fetch actual sources with real URLs
instead of relying on LLM training data (which can hallucinate).

Get your free API key at: https://serper.dev (2,500 free searches/month)
"""

import os
import requests
from typing import List, Dict, Any, Optional
from dataclasses import dataclass
from dotenv import load_dotenv

load_dotenv()  # Don't override command-line env vars

# Import observability
from .observability import get_logger, log_search_query, log_search_results
from .langfuse_integration import trace_search as langfuse_trace_search, LANGFUSE_ENABLED

logger = get_logger(__name__)


# =============================================================================
# SOURCE SELECTION CRITERIA
# =============================================================================
# 
# We only accept two types of sources:
#
# 1. TIKTOK VIDEOS - Must be from top creators in the niche
#    - Minimum 1000 likes required
#    - Must be from tiktok.com domain
#    - Videos are the ONLY video source allowed (no YouTube, Instagram, etc.)
#
# 2. ONLINE ARTICLES - About TikTok and niche best practices
#    - From reputable marketing/social media sites
#    - Must be about TikTok specifically
#    - Examples: Later, Hootsuite, Sprout Social, Social Media Examiner, etc.
#
# =============================================================================

# Trusted article domains for TikTok best practices
TRUSTED_ARTICLE_DOMAINS = [
    "later.com",
    "hootsuite.com",
    "sproutsocial.com",
    "socialmediaexaminer.com",
    "buffer.com",
    "hubspot.com",
    "neilpatel.com",
    "socialmediatoday.com",
    "adweek.com",
    "marketingland.com",
    "searchenginejournal.com",
    "contentmarketinginstitute.com",
    "tiktok.com",  # TikTok's own creator portal
    "newsroom.tiktok.com",
    "ads.tiktok.com",
    "forbes.com",
    "entrepreneur.com",
    "inc.com",
    "businessinsider.com",
    "theverge.com",
    "techcrunch.com",
]

# Domains to exclude (other video platforms - we only want TikTok videos)
EXCLUDED_VIDEO_DOMAINS = [
    "youtube.com",
    "youtu.be",
    "instagram.com",
    "facebook.com",
    "twitter.com",
    "x.com",
    "vimeo.com",
    "dailymotion.com",
]


class SourceType:
    """Enum-like class for source types."""
    TIKTOK_VIDEO = "tiktok_video"
    ARTICLE = "article"
    REJECTED = "rejected"


@dataclass
class SearchResult:
    """
    A single search result with title, URL, and snippet.
    
    Attributes:
        title: The title of the search result
        url: The URL of the source
        snippet: A brief excerpt from the page
        position: The ranking position in search results
        source_type: Type of source (tiktok_video, article, or rejected)
        rejection_reason: Why the source was rejected (if applicable)
    """
    title: str
    url: str
    snippet: str
    position: int
    source_type: str = "article"  # Default to article
    rejection_reason: Optional[str] = None


def get_serper_api_key() -> str:
    """
    Get the Serper API key from environment variables.
    
    Returns:
        The API key string
        
    Raises:
        ValueError: If SERPER_API_KEY is not set
    """
    api_key = os.getenv("SERPER_API_KEY")
    if not api_key:
        raise ValueError(
            "SERPER_API_KEY not found. Get your free key at https://serper.dev"
        )
    return api_key


def search_web(
    query: str,
    num_results: int = 10,
    search_type: str = "search"
) -> List[SearchResult]:
    """
    Search the web using Serper API.
    
    This function performs a real web search and returns actual URLs
    that can be cited as sources.
    
    Args:
        query: The search query string
        num_results: Number of results to return (default: 5)
        search_type: Type of search - "search", "news", or "images"
        
    Returns:
        List of SearchResult objects with real URLs
        
    Example:
        results = search_web("TikTok best practices 2024")
        for r in results:
            print(f"{r.title}: {r.url}")
    """
    api_key = get_serper_api_key()
    
    url = f"https://google.serper.dev/{search_type}"
    
    headers = {
        "X-API-KEY": api_key,
        "Content-Type": "application/json"
    }
    
    payload = {
        "q": query,
        "num": num_results
    }
    
    # Log the search query
    logger.debug(f"🔍 SERPER QUERY: '{query}' (type={search_type}, num={num_results})")
    
    try:
        response = requests.post(url, headers=headers, json=payload, timeout=10)
        response.raise_for_status()
        data = response.json()
    except requests.RequestException as e:
        logger.error(f"⚠️ Web search failed: {e}")
        print(f"⚠️ Web search failed: {e}")
        return []
    
    # Parse results based on search type
    results = []
    
    if search_type == "search":
        organic = data.get("organic", [])
        for i, item in enumerate(organic[:num_results]):
            results.append(SearchResult(
                title=item.get("title", ""),
                url=item.get("link", ""),
                snippet=item.get("snippet", ""),
                position=i + 1
            ))
    elif search_type == "news":
        news = data.get("news", [])
        for i, item in enumerate(news[:num_results]):
            results.append(SearchResult(
                title=item.get("title", ""),
                url=item.get("link", ""),
                snippet=item.get("snippet", ""),
                position=i + 1
            ))
    
    # Log results
    logger.info(f"🔍 SEARCH: '{query[:50]}...' → {len(results)} raw results")
    for r in results[:3]:
        logger.debug(f"   • {r.title[:40]}... ({r.url})")
    
    # Log to Langfuse if enabled
    if LANGFUSE_ENABLED:
        langfuse_trace_search(
            name="serper_web_search",
            query=query,
            results=[{"title": r.title, "url": r.url} for r in results],
            metadata={"search_type": search_type, "num_requested": num_results}
        )
    
    return results


def search_tiktok_best_practices(niche: str, num_results: int = 10) -> List[SearchResult]:
    """
    Search for TikTok best practices articles for a specific niche.
    
    Only returns articles from trusted domains (no video platforms
    except TikTok itself).
    
    Args:
        niche: The content niche (e.g., "fitness", "cooking")
        num_results: Number of results to return
        
    Returns:
        List of filtered SearchResult objects (articles only)
    """
    query = f"TikTok best practices {niche} content creation tips 2024"
    results = search_web(query, num_results * 2)  # Get more to filter
    
    # Filter and classify results
    filtered = filter_and_classify_results(results)
    
    return filtered[:num_results]


def search_tiktok_trends(niche: str, num_results: int = 5) -> List[SearchResult]:
    """
    Search for current TikTok trends in a specific niche.
    
    Returns both:
    - TikTok videos from top creators (viral content)
    - Articles about TikTok trends
    
    Args:
        niche: The content niche
        num_results: Number of results to return
        
    Returns:
        List of filtered SearchResult objects
    """
    query = f"TikTok trends {niche} 2024 viral content"
    results = search_web(query, num_results * 2)  # Get more to filter
    
    # Filter and classify results
    filtered = filter_and_classify_results(results)
    
    return filtered[:num_results]


def search_audience_insights(
    niche: str,
    target_audience: str,
    num_results: int = 5
) -> List[SearchResult]:
    """
    Search for audience insights and preferences.
    
    Only returns articles from trusted domains.
    
    Args:
        niche: The content niche
        target_audience: Description of target audience
        num_results: Number of results to return
        
    Returns:
        List of filtered SearchResult objects (articles only)
    """
    query = f"{target_audience} TikTok preferences {niche} content marketing"
    results = search_web(query, num_results * 2)  # Get more to filter
    
    # Filter and classify results
    filtered = filter_and_classify_results(results)
    
    return filtered[:num_results]


def format_sources_for_prompt(results: List[SearchResult]) -> str:
    """
    Format search results into a string for LLM prompts.
    
    Groups sources by type:
    - TikTok Videos (from top creators)
    - Articles (from trusted domains)
    
    Args:
        results: List of SearchResult objects
        
    Returns:
        Formatted string with sources grouped by type
    """
    if not results:
        return "No web sources found."
    
    # Separate by source type
    tiktok_videos = [r for r in results if r.source_type == SourceType.TIKTOK_VIDEO]
    articles = [r for r in results if r.source_type == SourceType.ARTICLE]
    
    lines = ["WEB SOURCES (verified and filtered):"]
    
    # TikTok videos section
    if tiktok_videos:
        lines.append("\n📹 TIKTOK VIDEOS (from top creators):")
        for i, r in enumerate(tiktok_videos, 1):
            lines.append(f"  [{i}] {r.title}")
            lines.append(f"      URL: {r.url}")
            lines.append(f"      Context: {r.snippet}")
    
    # Articles section
    if articles:
        lines.append("\n📄 ARTICLES (from trusted sources):")
        for i, r in enumerate(articles, 1):
            lines.append(f"  [{i}] {r.title}")
            lines.append(f"      URL: {r.url}")
            lines.append(f"      Summary: {r.snippet}")
    
    return "\n".join(lines)


def extract_source_urls(results: List[SearchResult]) -> List[str]:
    """
    Extract just the URLs from search results.
    
    Args:
        results: List of SearchResult objects
        
    Returns:
        List of URL strings
    """
    return [r.url for r in results]


# =============================================================================
# SOURCE CLASSIFICATION AND FILTERING
# =============================================================================

def classify_source(url: str, title: str = "", snippet: str = "") -> tuple:
    """
    Classify a source based on our selection criteria.
    
    Rules:
    1. TikTok videos (tiktok.com/@username/video/) - ACCEPTED
       - These are the ONLY video sources we accept
    2. Other video platforms (YouTube, Instagram, etc.) - REJECTED
       - We only want TikTok for video content
    3. Articles from trusted domains - ACCEPTED
    4. Other sources - REJECTED
    
    Args:
        url: The URL to classify
        title: The title of the result (for additional context)
        snippet: The snippet text (for additional context)
        
    Returns:
        Tuple of (source_type, rejection_reason or None)
    """
    url_lower = url.lower()
    
    # Check if it's a TikTok video
    if "tiktok.com" in url_lower and "/video/" in url_lower:
        return SourceType.TIKTOK_VIDEO, None
    
    # Check if it's from an excluded video platform
    for domain in EXCLUDED_VIDEO_DOMAINS:
        if domain in url_lower:
            return SourceType.REJECTED, f"Video from non-TikTok platform ({domain})"
    
    # Check if it's from a trusted article domain
    for domain in TRUSTED_ARTICLE_DOMAINS:
        if domain in url_lower:
            return SourceType.ARTICLE, None
    
    # Check if it looks like a TikTok-related article (even from unknown domain)
    combined_text = f"{title} {snippet}".lower()
    if "tiktok" in combined_text and any(word in combined_text for word in 
        ["tips", "strategy", "marketing", "best practices", "guide", "how to"]):
        return SourceType.ARTICLE, None
    
    # Default: reject unknown sources
    return SourceType.REJECTED, "Not from a trusted source domain"


def filter_and_classify_results(results: List[SearchResult]) -> List[SearchResult]:
    """
    Filter search results based on our source selection criteria.
    
    Applies the following rules:
    1. TikTok videos - ACCEPTED (only video source allowed)
    2. Other video platforms - REJECTED
    3. Articles from trusted domains - ACCEPTED
    4. Unknown sources - REJECTED
    
    Args:
        results: List of raw SearchResult objects
        
    Returns:
        List of filtered and classified SearchResult objects
    """
    filtered = []
    rejected_count = 0
    
    for result in results:
        source_type, rejection_reason = classify_source(
            result.url, result.title, result.snippet
        )
        
        result.source_type = source_type
        result.rejection_reason = rejection_reason
        
        if source_type != SourceType.REJECTED:
            filtered.append(result)
        else:
            rejected_count += 1
    
    if rejected_count > 0:
        print(f"   ⚠️ Filtered out {rejected_count} sources (not meeting criteria)")
    
    return filtered


def search_tiktok_top_creators(niche: str, num_results: int = 5) -> List[SearchResult]:
    """
    Search for top TikTok creators in a specific niche.
    
    This searches for viral TikTok videos from top creators.
    Note: We can't verify like counts via search, but we target
    "viral" and "top creator" content which typically has 1000+ likes.
    
    Args:
        niche: The content niche (e.g., "fitness", "cooking")
        num_results: Number of results to return
        
    Returns:
        List of SearchResult objects (TikTok videos only)
    """
    # Search specifically for viral TikTok videos from top creators
    query = f"site:tiktok.com viral {niche} top creator 2024"
    results = search_web(query, num_results * 2)  # Get more to filter
    
    # Filter to only TikTok videos
    tiktok_videos = []
    for r in results:
        if "tiktok.com" in r.url.lower() and "/video/" in r.url.lower():
            r.source_type = SourceType.TIKTOK_VIDEO
            tiktok_videos.append(r)
    
    return tiktok_videos[:num_results]


# Fallback for when no API key is available
def get_fallback_sources(niche: str) -> List[str]:
    """
    Return fallback source suggestions when web search is unavailable.
    
    These are well-known, reputable sources for TikTok content advice.
    The agent should be honest that these are suggested sources,
    not sources it actually consulted.
    """
    return [
        "https://www.tiktok.com/creators/creator-portal/",
        "https://ads.tiktok.com/business/creativecenter/",
        "https://later.com/blog/tiktok-marketing/",
        "https://sproutsocial.com/insights/tiktok-marketing/",
        "https://blog.hootsuite.com/tiktok-marketing/"
    ]
