"""
Main entry point for TikTok Copilot.

This script demonstrates how to use the TikTok Copilot system to analyze
a video and get comprehensive recommendations.
"""

import sys
import os
from tiktok_copilot import TikTokCopilot


def main():
    """
    Main function to run TikTok Copilot analysis.
    
    This example shows how to:
    1. Initialize the copilot
    2. Analyze a video
    3. Display the results
    """
    # Check if video path is provided
    if len(sys.argv) < 4:
        print("Usage: python main.py <video_path> <niche> <target_audience> [goal_video_url]")
        print("\nExample:")
        print('  python main.py my_video.mp4 "fitness" "young adults 18-25" "https://tiktok.com/@user/video/123"')
        sys.exit(1)
    
    # Parse command line arguments
    video_path = sys.argv[1]
    niche = sys.argv[2]
    target_audience = sys.argv[3]
    goal_video_url = sys.argv[4] if len(sys.argv) > 4 else None
    
    # Validate video file exists
    if not os.path.exists(video_path):
        print(f"❌ Error: Video file not found: {video_path}")
        sys.exit(1)
    
    # Initialize TikTok Copilot
    print("🚀 Initializing TikTok Copilot...")
    copilot = TikTokCopilot()
    
    # Run analysis
    try:
        result = copilot.analyze(
            video_path=video_path,
            niche=niche,
            target_audience=target_audience,
            goal_video_url=goal_video_url
        )
        
        # Print formatted summary
        copilot.print_summary(result)
        
        # Optionally save full report to file
        save_report = input("\n💾 Save full report to file? (y/n): ").lower().strip()
        if save_report == 'y':
            output_file = f"tiktok_copilot_report_{result.timestamp.strftime('%Y%m%d_%H%M%S')}.txt"
            with open(output_file, 'w') as f:
                f.write("="*60 + "\n")
                f.write("TIKTOK COPILOT - FULL ANALYSIS REPORT\n")
                f.write("="*60 + "\n\n")
                
                f.write("INPUT\n")
                f.write("-"*60 + "\n")
                f.write(f"Video: {result.video_input.video_path}\n")
                f.write(f"Niche: {result.video_input.niche}\n")
                f.write(f"Target Audience: {result.video_input.target_audience}\n")
                if result.video_input.goal_video_url:
                    f.write(f"Goal Video: {result.video_input.goal_video_url}\n")
                f.write("\n")
                
                f.write("BEST PRACTICES RESEARCH\n")
                f.write("-"*60 + "\n")
                f.write(f"{result.best_practices.general_tiktok_practices}\n\n")
                f.write(f"{result.best_practices.niche_specific_practices}\n\n")
                f.write(f"{result.best_practices.audience_insights}\n\n")
                
                f.write("VIDEO ANALYSIS\n")
                f.write("-"*60 + "\n")
                f.write(f"Visual Quality: {result.video_analysis.visual_quality_score}/10\n")
                f.write(f"Engagement Potential: {result.video_analysis.engagement_potential_score}/10\n\n")
                f.write(f"Strengths:\n")
                for s in result.video_analysis.video_strengths:
                    f.write(f"  • {s}\n")
                f.write(f"\nAreas for Improvement:\n")
                for a in result.video_analysis.areas_for_improvement:
                    f.write(f"  • {a}\n")
                f.write(f"\nEditing Recommendations:\n")
                for e in result.video_analysis.editing_recommendations:
                    f.write(f"  • {e}\n")
                f.write("\n")
                
                f.write("SEO OPTIMIZATION\n")
                f.write("-"*60 + "\n")
                f.write(f"Keywords: {', '.join(result.seo_optimization.primary_keywords)}\n")
                f.write(f"Hashtags: {' '.join(result.seo_optimization.hashtags)}\n\n")
                f.write("Caption Options:\n")
                for i, cap in enumerate(result.seo_optimization.caption_suggestions, 1):
                    f.write(f"{i}. {cap}\n")
                f.write("\n")
                
                f.write("TREND ANALYSIS\n")
                f.write("-"*60 + "\n")
                f.write("Current Trends:\n")
                for t in result.trend_analysis.current_trends:
                    f.write(f"  • {t}\n")
                f.write("\nFuture Content Ideas:\n")
                for idea in result.trend_analysis.future_content_ideas[:10]:
                    f.write(f"  • {idea}\n")
                f.write("\n")
                
                f.write("EXECUTIVE SUMMARY\n")
                f.write("-"*60 + "\n")
                f.write(f"{result.executive_summary.overall_assessment}\n\n")
                f.write("Top 3 Priorities:\n")
                for i, p in enumerate(result.executive_summary.top_3_priorities, 1):
                    f.write(f"{i}. {p}\n")
                f.write(f"\n{result.executive_summary.video_feedback}\n\n")
                f.write(f"Recommended Caption:\n{result.executive_summary.recommended_caption}\n\n")
                f.write(f"Estimated Impact:\n{result.executive_summary.estimated_impact}\n")
                
            print(f"✅ Full report saved to: {output_file}")
        
    except Exception as e:
        print(f"\n❌ Error during analysis: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
