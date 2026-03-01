"""
TikTok Copilot Orchestrator - Coordinates the multi-agent workflow.

The orchestrator manages the execution flow:
1. Research Expert Agent (sequential - foundation for others)
2. Video Analysis Agent (depends on research)
3. SEO Optimizer Agent (parallel with video analysis after research)
4. Trend Analysis Agent (parallel - independent)
5. Executive Summary Agent (sequential - depends on all others)

This design balances efficiency (parallel execution where possible) with
dependencies (sequential when one agent needs another's output).
"""

import time
import asyncio
from typing import Optional
from concurrent.futures import ThreadPoolExecutor

from .models import VideoInput, AnalysisResult
from .agents import (
    ResearchAgent,
    VideoAnalysisAgent,
    SEOOptimizerAgent,
    TrendAnalysisAgent,
    ExecutiveSummaryAgent
)
from .agents.top_creator_video_analyzer import TopCreatorVideoAnalyzer


class TikTokCopilot:
    """
    Main orchestrator for the TikTok Copilot multi-agent system.
    
    This class coordinates the workflow between specialized agents,
    managing dependencies and parallel execution for optimal performance.
    """
    
    def __init__(self):
        """
        Initialize the TikTok Copilot with all agents.
        
        Each agent is instantiated once and reused for multiple analyses.
        This is efficient since agents are stateless.
        """
        # Initialize all agents
        self.research_agent = ResearchAgent()
        self.video_analysis_agent = VideoAnalysisAgent()
        self.seo_optimizer_agent = SEOOptimizerAgent()
        self.trend_analysis_agent = TrendAnalysisAgent()
        self.executive_summary_agent = ExecutiveSummaryAgent()
        self.top_creator_video_analyzer = TopCreatorVideoAnalyzer()
        
        print("✓ TikTok Copilot initialized with 6 specialized agents")
    
    def analyze(
        self,
        video_path: str,
        niche: str,
        target_audience: str,
        goal_video_url: Optional[str] = None
    ) -> AnalysisResult:
        """
        Analyze a TikTok video and generate comprehensive recommendations.
        
        This is the main entry point for the system. It orchestrates the
        entire workflow, managing agent execution order and data flow.
        
        Workflow:
        1. Research best practices (sequential - needed by others)
        2. Run video analysis + SEO optimization in parallel (both need research)
        3. Run trend analysis in parallel (independent)
        4. Generate executive summary (needs all previous outputs)
        
        Args:
            video_path: Path to the video file to analyze
            niche: Content niche (e.g., "fitness", "cooking")
            target_audience: Description of target audience
            goal_video_url: Optional reference video URL
            
        Returns:
            AnalysisResult containing all agent outputs and executive summary
            
        Example:
            copilot = TikTokCopilot()
            result = copilot.analyze(
                video_path="my_video.mp4",
                niche="fitness",
                target_audience="young adults interested in home workouts"
            )
            print(result.executive_summary.overall_assessment)
        """
        start_time = time.time()
        
        # Create input model
        video_input = VideoInput(
            video_path=video_path,
            niche=niche,
            target_audience=target_audience,
            goal_video_url=goal_video_url
        )
        
        print(f"\n🎬 Analyzing video: {video_path}")
        print(f"📍 Niche: {niche}")
        print(f"👥 Target Audience: {target_audience}")
        if goal_video_url:
            print(f"🎯 Goal Video: {goal_video_url}")
        print("\n" + "="*60)
        
        # STEP 1: Research best practices (sequential - foundation)
        best_practices = self.research_agent.research(
            niche=niche,
            target_audience=target_audience,
            goal_video_url=goal_video_url
        )
        print("✓ Best practices compiled")
        
        # STEP 2: Analyze top creator videos (sequential - needs research output)
        # This extracts grounded best practices from actual creator videos
        print("\n[2/6] 🎬 Top Creator Video Analyzer: Analyzing sample videos from top creators...")
        creator_video_analysis = None
        if best_practices.top_creators and best_practices.top_creators.top_creators:
            creator_video_analysis = self.top_creator_video_analyzer.analyze_creator_videos(
                top_creators_report=best_practices.top_creators,
                max_creators=5,
                videos_per_creator=2
            )
            print("✓ Creator video analysis complete")
        else:
            print("⚠️  No top creators found, skipping creator video analysis")
        
        # STEP 3: Run video analysis and SEO optimization in parallel
        # Both need the research output but are independent of each other
        print("\n[3/6] 🎥 Video Analysis Agent: Analyzing video content...")
        print("[4/6] 🔎 SEO Optimizer Agent: Generating keywords and captions...")
        
        # Use ThreadPoolExecutor for parallel execution
        # This runs both agents simultaneously to save time
        with ThreadPoolExecutor(max_workers=2) as executor:
            # Submit both tasks
            video_future = executor.submit(
                self.video_analysis_agent.analyze,
                video_path=video_path,
                best_practices=best_practices,
                niche=niche,
                target_audience=target_audience,
                creator_video_analysis=creator_video_analysis  # Pass grounded creator examples
            )
            
            seo_future = executor.submit(
                self.seo_optimizer_agent.optimize,
                niche=niche,
                target_audience=target_audience,
                best_practices=best_practices
            )
            
            # Wait for both to complete
            video_analysis = video_future.result()
            seo_optimization = seo_future.result()
        
        print("✓ Video analysis complete")
        print("✓ SEO optimization complete")
        
        # STEP 4: Trend analysis (can run independently)
        print("\n[5/6] 📈 Trend Analysis Agent: Identifying opportunities...")
        trend_analysis = self.trend_analysis_agent.analyze_trends(
            niche=niche,
            target_audience=target_audience
        )
        print("✓ Trend analysis complete")
        
        # STEP 5: Generate executive summary (needs all previous outputs)
        print("\n[6/6] 📋 Executive Summary Agent: Compiling final report...")
        executive_summary = self.executive_summary_agent.create_summary(
            best_practices=best_practices,
            video_analysis=video_analysis,
            seo_optimization=seo_optimization,
            trend_analysis=trend_analysis,
            niche=niche,
            target_audience=target_audience
        )
        print("✓ Executive summary complete")
        
        # Calculate total processing time
        processing_time = time.time() - start_time
        
        print("\n" + "="*60)
        print(f"✅ Analysis complete in {processing_time:.1f} seconds")
        print("="*60)
        
        # Compile final result
        result = AnalysisResult(
            video_input=video_input,
            best_practices=best_practices,
            creator_video_analysis=creator_video_analysis,
            video_analysis=video_analysis,
            seo_optimization=seo_optimization,
            trend_analysis=trend_analysis,
            executive_summary=executive_summary,
            processing_time_seconds=processing_time
        )
        
        return result
    
    def print_summary(self, result: AnalysisResult):
        """
        Print a formatted summary of the analysis results.
        
        This helper method displays the key findings in a readable format,
        perfect for quick review of the recommendations.
        
        Args:
            result: AnalysisResult from the analyze() method
        """
        summary = result.executive_summary
        
        print("\n" + "="*60)
        print("📊 TIKTOK COPILOT ANALYSIS SUMMARY")
        print("="*60)
        
        print(f"\n🎯 OVERALL ASSESSMENT")
        print(f"{summary.overall_assessment}")
        
        print(f"\n⭐ TOP 3 PRIORITIES")
        for i, priority in enumerate(summary.top_3_priorities, 1):
            print(f"{i}. {priority}")
        
        print(f"\n📹 VIDEO FEEDBACK")
        print(f"{summary.video_feedback}")
        
        print(f"\n🔍 SEO RECOMMENDATIONS")
        print(f"{summary.seo_recommendations}")
        
        print(f"\n📈 TREND OPPORTUNITIES")
        print(f"{summary.trend_opportunities}")
        
        print(f"\n✍️ RECOMMENDED CAPTION")
        print(f"{summary.recommended_caption}")
        
        print(f"\n💬 RECOMMENDED ON-SCREEN TEXT")
        for i, text in enumerate(summary.recommended_on_screen_text, 1):
            print(f"{i}. {text}")
        
        print(f"\n📊 ESTIMATED IMPACT")
        print(f"{summary.estimated_impact}")
        
        print(f"\n⏱️ Processing Time: {result.processing_time_seconds:.1f}s")
        print("="*60)
