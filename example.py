"""
Example usage of TikTok Copilot in Python code.

This demonstrates how to integrate TikTok Copilot into your own applications.
"""

from tiktok_copilot import TikTokCopilot


def analyze_video_example():
    """
    Example: Analyze a fitness video for young adults.
    
    This shows the basic workflow:
    1. Initialize the copilot
    2. Run analysis with your parameters
    3. Access the results
    """
    # Initialize TikTok Copilot
    copilot = TikTokCopilot()
    
    # Analyze a video
    result = copilot.analyze(
        video_path="path/to/your/video.mp4",
        niche="fitness",
        target_audience="young adults 18-25 interested in home workouts",
        goal_video_url="https://tiktok.com/@example/video/123"  # Optional
    )
    
    # Access the executive summary
    print("Overall Assessment:")
    print(result.executive_summary.overall_assessment)
    
    print("\nTop 3 Priorities:")
    for i, priority in enumerate(result.executive_summary.top_3_priorities, 1):
        print(f"{i}. {priority}")
    
    print("\nRecommended Caption:")
    print(result.executive_summary.recommended_caption)
    
    # Access detailed reports
    print(f"\nVideo Quality Score: {result.video_analysis.visual_quality_score}/10")
    print(f"Engagement Potential: {result.video_analysis.engagement_potential_score}/10")
    
    print("\nPrimary Keywords:")
    for keyword in result.seo_optimization.primary_keywords:
        print(f"  • {keyword}")
    
    print("\nTrending Topics:")
    for trend in result.trend_analysis.current_trends[:3]:
        print(f"  • {trend}")
    
    # Or use the built-in formatter
    copilot.print_summary(result)
    
    return result


def batch_analysis_example():
    """
    Example: Analyze multiple videos in batch.
    
    This shows how to process multiple videos efficiently.
    """
    copilot = TikTokCopilot()
    
    videos = [
        {
            "path": "video1.mp4",
            "niche": "fitness",
            "audience": "young adults"
        },
        {
            "path": "video2.mp4",
            "niche": "cooking",
            "audience": "busy professionals"
        },
        {
            "path": "video3.mp4",
            "niche": "tech reviews",
            "audience": "tech enthusiasts 25-35"
        }
    ]
    
    results = []
    for video in videos:
        print(f"\nAnalyzing {video['path']}...")
        result = copilot.analyze(
            video_path=video['path'],
            niche=video['niche'],
            target_audience=video['audience']
        )
        results.append(result)
        
        # Quick summary
        print(f"✓ Engagement Potential: {result.video_analysis.engagement_potential_score}/10")
        print(f"✓ Top Priority: {result.executive_summary.top_3_priorities[0]}")
    
    return results


def access_specific_recommendations():
    """
    Example: Access specific parts of the analysis.
    
    This shows how to extract exactly what you need from the results.
    """
    copilot = TikTokCopilot()
    
    result = copilot.analyze(
        video_path="my_video.mp4",
        niche="travel",
        target_audience="millennials interested in budget travel"
    )
    
    # Get just the caption and hashtags
    caption = result.executive_summary.recommended_caption
    hashtags = result.seo_optimization.hashtags
    
    print(f"Caption: {caption}")
    print(f"Hashtags: {' '.join(hashtags)}")
    
    # Get editing recommendations
    print("\nEditing To-Do List:")
    for i, rec in enumerate(result.video_analysis.editing_recommendations, 1):
        print(f"[ ] {i}. {rec}")
    
    # Get future content ideas
    print("\nContent Calendar Ideas:")
    for i, idea in enumerate(result.trend_analysis.future_content_ideas[:5], 1):
        print(f"{i}. {idea}")
    
    return result


if __name__ == "__main__":
    print("TikTok Copilot - Example Usage\n")
    print("="*60)
    
    # Uncomment the example you want to run:
    
    # analyze_video_example()
    # batch_analysis_example()
    # access_specific_recommendations()
    
    print("\n💡 Tip: Edit this file to customize the examples for your use case!")
    print("📚 See README.md for more information.")
