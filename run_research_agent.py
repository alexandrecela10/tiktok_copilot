#!/usr/bin/env python3
"""
Standalone Research Agent Runner

This script allows you to run the Research Agent independently
without going through the full TikTok Copilot pipeline.

Usage:
    python run_research_agent.py --niche "fitness" --audience "young adults 18-25"
    python run_research_agent.py --niche "cooking" --audience "busy parents" --goal-video "https://tiktok.com/..."
    python run_research_agent.py --interactive
"""

import argparse
import json
from datetime import datetime
from tiktok_copilot.agents.research_agent import ResearchAgent
from tiktok_copilot.models import BestPracticesReport


def run_research_agent(
    niche: str,
    target_audience: str,
    goal_video_url: str = None,
    verbose: bool = True
) -> BestPracticesReport:
    """
    Run the research agent standalone.
    
    Args:
        niche: Content niche (e.g., "fitness", "cooking")
        target_audience: Description of target audience
        goal_video_url: Optional URL of reference video
        verbose: Whether to print detailed output
        
    Returns:
        BestPracticesReport with research results
    """
    if verbose:
        print("\n" + "=" * 60)
        print("🔍 RESEARCH AGENT - Standalone Run")
        print("=" * 60)
        print(f"\n📍 Niche: {niche}")
        print(f"👥 Target Audience: {target_audience}")
        if goal_video_url:
            print(f"🎯 Goal Video: {goal_video_url}")
        print("\n⏳ Researching best practices...\n")
    
    # Initialize and run the agent
    agent = ResearchAgent()
    report = agent.research(
        niche=niche,
        target_audience=target_audience,
        goal_video_url=goal_video_url
    )
    
    if verbose:
        print_report(report)
    
    return report


def print_report(report: BestPracticesReport):
    """Pretty print the research report."""
    print("\n" + "=" * 60)
    print("📋 RESEARCH REPORT")
    print("=" * 60)
    
    # Print top creators first (Component 1)
    if report.top_creators and report.top_creators.top_creators:
        print("\n👑 TOP 5 CREATORS IN NICHE:")
        print("-" * 40)
        for i, creator in enumerate(report.top_creators.top_creators[:5], 1):
            print(f"  {i}. @{creator.username} ({creator.follower_count_display} followers)")
            print(f"     Profile: {creator.profile_url}")
            print(f"     Style: {creator.content_style}")
            if creator.why_successful:
                print(f"     Success: {creator.why_successful}")
            print()
        
        if report.top_creators.common_patterns:
            print(f"  📊 Common Patterns: {report.top_creators.common_patterns}")
        if report.top_creators.key_success_factors:
            print(f"  🔑 Key Success Factors: {', '.join(report.top_creators.key_success_factors)}")
    
    print("\n📌 GENERAL TIKTOK PRACTICES:")
    print("-" * 40)
    print(report.general_tiktok_practices)
    
    print("\n📌 NICHE-SPECIFIC PRACTICES:")
    print("-" * 40)
    print(report.niche_specific_practices)
    
    print("\n📌 AUDIENCE INSIGHTS:")
    print("-" * 40)
    print(report.audience_insights)
    
    if report.goal_video_analysis:
        print("\n📌 GOAL VIDEO ANALYSIS:")
        print("-" * 40)
        print(report.goal_video_analysis)
    
    print("\n📄 ARTICLE SOURCES:")
    print("-" * 40)
    if report.sources:
        for i, source in enumerate(report.sources, 1):
            print(f"  {i}. {source}")
    else:
        print("  ⚠️  No article sources provided")
    
    print("\n" + "=" * 60)
    print(f"✅ Report generated at: {report.timestamp}")
    print("=" * 60 + "\n")


def save_report(report: BestPracticesReport, filename: str = None):
    """Save report to JSON file."""
    if filename is None:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"research_report_{timestamp}.json"
    
    # Convert to dict for JSON serialization
    report_dict = report.model_dump()
    report_dict["timestamp"] = report_dict["timestamp"].isoformat()
    
    with open(filename, "w") as f:
        json.dump(report_dict, f, indent=2)
    
    print(f"💾 Report saved to: {filename}")
    return filename


def interactive_mode():
    """Run in interactive mode with prompts."""
    print("\n" + "=" * 60)
    print("🔍 RESEARCH AGENT - Interactive Mode")
    print("=" * 60)
    
    niche = input("\n📍 Enter niche (e.g., 'fitness', 'cooking'): ").strip()
    if not niche:
        print("❌ Niche is required")
        return
    
    target_audience = input("👥 Enter target audience: ").strip()
    if not target_audience:
        print("❌ Target audience is required")
        return
    
    goal_video_url = input("🎯 Enter goal video URL (optional, press Enter to skip): ").strip()
    goal_video_url = goal_video_url if goal_video_url else None
    
    save_option = input("💾 Save report to file? (y/n): ").strip().lower()
    
    report = run_research_agent(niche, target_audience, goal_video_url)
    
    if save_option == "y":
        save_report(report)


def main():
    parser = argparse.ArgumentParser(
        description="Run the Research Agent standalone",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python run_research_agent.py --niche "fitness" --audience "young adults 18-25"
  python run_research_agent.py --niche "cooking" --audience "busy parents" --save
  python run_research_agent.py --interactive
        """
    )
    
    parser.add_argument(
        "--niche", "-n",
        help="Content niche (e.g., 'fitness', 'cooking')"
    )
    parser.add_argument(
        "--audience", "-a",
        help="Target audience description"
    )
    parser.add_argument(
        "--goal-video", "-g",
        help="Optional goal video URL"
    )
    parser.add_argument(
        "--save", "-s",
        action="store_true",
        help="Save report to JSON file"
    )
    parser.add_argument(
        "--output", "-o",
        help="Output filename for saved report"
    )
    parser.add_argument(
        "--interactive", "-i",
        action="store_true",
        help="Run in interactive mode"
    )
    parser.add_argument(
        "--quiet", "-q",
        action="store_true",
        help="Minimal output (just JSON)"
    )
    
    args = parser.parse_args()
    
    if args.interactive:
        interactive_mode()
        return
    
    if not args.niche or not args.audience:
        parser.print_help()
        print("\n❌ Error: --niche and --audience are required (or use --interactive)")
        return
    
    report = run_research_agent(
        niche=args.niche,
        target_audience=args.audience,
        goal_video_url=args.goal_video,
        verbose=not args.quiet
    )
    
    if args.quiet:
        # Just output JSON
        report_dict = report.model_dump()
        report_dict["timestamp"] = report_dict["timestamp"].isoformat()
        print(json.dumps(report_dict, indent=2))
    
    if args.save:
        save_report(report, args.output)


if __name__ == "__main__":
    main()
