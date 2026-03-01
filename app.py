"""
Flask Web Application for TikTok Copilot.

This provides a web interface for uploading videos and viewing analysis results.
The backend handles video uploads, runs the multi-agent analysis, and returns
results in real-time.
"""

import os
import time
import uuid
from flask import Flask, request, jsonify, render_template, send_from_directory
from werkzeug.utils import secure_filename
from tiktok_copilot import TikTokCopilot
from tiktok_copilot.models import AnalysisResult
import json

app = Flask(__name__)

# Configuration
# UPLOAD_FOLDER: Where uploaded videos are temporarily stored
UPLOAD_FOLDER = 'uploads'
# ALLOWED_EXTENSIONS: Video formats we accept
ALLOWED_EXTENSIONS = {'mp4', 'mov', 'avi', 'mkv'}
# MAX_FILE_SIZE: 100MB limit for video uploads
app.config['MAX_CONTENT_LENGTH'] = 100 * 1024 * 1024

# Create upload directory if it doesn't exist
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# Initialize TikTok Copilot (reused across requests for efficiency)
copilot = TikTokCopilot()


def allowed_file(filename):
    """
    Check if uploaded file has an allowed extension.
    
    Args:
        filename: Name of the uploaded file
        
    Returns:
        True if extension is allowed, False otherwise
    """
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


@app.route('/')
def index():
    """Render the main upload page."""
    return render_template('index.html')


@app.route('/report')
def report():
    """
    Render the multi-page analysis report.
    
    This displays the analysis results in a clean, paginated format
    with separate pages for summary, creators, video analysis, trends, and best practices.
    """
    return render_template('report.html')


@app.route('/uploads/<filename>')
def serve_video(filename):
    """
    Serve uploaded video files.
    
    This allows the report page to display and play the analyzed video.
    """
    return send_from_directory(UPLOAD_FOLDER, filename)


@app.route('/api/analyze', methods=['POST'])
def analyze_video():
    """
    API endpoint to analyze a video.
    
    This endpoint:
    1. Receives video file + metadata (niche, audience, goal_video_url)
    2. Saves the video temporarily
    3. Runs TikTok Copilot analysis
    4. Returns comprehensive results as JSON
    5. Cleans up the temporary video file
    
    Request format:
        - video: File upload (multipart/form-data)
        - niche: Text field
        - target_audience: Text field
        - goal_video_url: Optional text field
        
    Response format:
        JSON with analysis results or error message
    """
    try:
        # Validate that a video file was uploaded
        if 'video' not in request.files:
            return jsonify({'error': 'No video file provided'}), 400
        
        video_file = request.files['video']
        
        # Check if user actually selected a file
        if video_file.filename == '':
            return jsonify({'error': 'No video file selected'}), 400
        
        # Validate file extension
        if not allowed_file(video_file.filename):
            return jsonify({
                'error': f'Invalid file type. Allowed types: {", ".join(ALLOWED_EXTENSIONS)}'
            }), 400
        
        # Get form data
        niche = request.form.get('niche', '').strip()
        target_audience = request.form.get('target_audience', '').strip()
        goal_video_url = request.form.get('goal_video_url', '').strip() or None
        
        # Validate required fields
        if not niche:
            return jsonify({'error': 'Niche is required'}), 400
        if not target_audience:
            return jsonify({'error': 'Target audience is required'}), 400
        
        # Generate unique filename to avoid conflicts
        # Format: uuid_originalname.ext
        unique_id = str(uuid.uuid4())
        original_filename = secure_filename(video_file.filename)
        filename = f"{unique_id}_{original_filename}"
        video_path = os.path.join(UPLOAD_FOLDER, filename)
        
        # Save uploaded video
        video_file.save(video_path)
        
        print(f"\n{'='*60}")
        print(f"📹 New analysis request")
        print(f"Video: {original_filename}")
        print(f"Niche: {niche}")
        print(f"Audience: {target_audience}")
        print(f"{'='*60}\n")
        
        try:
            # Run TikTok Copilot analysis
            # This is where all 5 agents work together
            result = copilot.analyze(
                video_path=video_path,
                niche=niche,
                target_audience=target_audience,
                goal_video_url=goal_video_url
            )
            
            # Convert Pydantic model to dictionary for JSON response
            # We structure this to make it easy for the frontend to display
            response_data = {
                'success': True,
                'processing_time': round(result.processing_time_seconds, 2),
                'timestamp': result.timestamp.isoformat(),
                'video_filename': filename,  # For video playback in report
                
                # Executive Summary (main results)
                'summary': {
                    'overall_assessment': result.executive_summary.overall_assessment,
                    'top_priorities': result.executive_summary.top_3_priorities,
                    'recommended_caption': result.executive_summary.recommended_caption,
                    'recommended_text': result.executive_summary.recommended_on_screen_text,
                    'estimated_impact': result.executive_summary.estimated_impact,
                },
                
                # Top Creators Analysis (grounded with video URLs)
                'creator_analysis': result.creator_video_analysis.model_dump() if result.creator_video_analysis else None,
                
                # Video Analysis Details
                'video_analysis': {
                    'quality_checks': [check.model_dump() for check in result.video_analysis.quality_checks],
                    'visual_quality_score': result.video_analysis.visual_quality_score,
                    'engagement_potential_score': result.video_analysis.engagement_potential_score,
                    'strengths': [obs.model_dump() for obs in result.video_analysis.video_strengths],
                    'improvements': [obs.model_dump() for obs in result.video_analysis.areas_for_improvement],
                    'editing_recommendations': [obs.model_dump() for obs in result.video_analysis.editing_recommendations],
                    'content_recommendations': result.video_analysis.content_recommendations,
                    'hook_analysis': result.video_analysis.hook_analysis.model_dump(),
                    'pacing_feedback': result.video_analysis.pacing_feedback,
                },
                
                # SEO Optimization
                'seo': {
                    'keywords': result.seo_optimization.primary_keywords,
                    'hashtags': result.seo_optimization.hashtags,
                    'caption_options': result.seo_optimization.caption_suggestions,
                    'on_screen_text': result.seo_optimization.on_screen_text_suggestions,
                    'call_to_action': result.seo_optimization.call_to_action,
                },
                
                # Trend Analysis
                'trends': {
                    'current_trends': [trend.model_dump() for trend in result.trend_analysis.current_trends],
                    'audience_interests': [trend.model_dump() for trend in result.trend_analysis.audience_interests],
                    'content_gaps': [trend.model_dump() for trend in result.trend_analysis.content_gaps],
                    'future_ideas': result.trend_analysis.future_content_ideas,
                    'trending_sounds': result.trend_analysis.trending_sounds,
                },
                
                # Best Practices (for reference)
                'best_practices': {
                    'general': result.best_practices.general_tiktok_practices,
                    'niche_specific': result.best_practices.niche_specific_practices,
                    'audience_insights': result.best_practices.audience_insights,
                    'source_citations': [citation.model_dump() for citation in result.best_practices.source_citations],
                }
            }
            
            # Add creator video analysis if available
            if result.creator_video_analysis:
                response_data['creator_analysis'] = {
                    'niche': result.creator_video_analysis.niche,
                    'creator_analyses': [
                        {
                            'creator_username': ca.creator_username,
                            'videos_analyzed': ca.videos_analyzed,
                            'best_practices': [bp.model_dump() for bp in ca.best_practices],
                            'content_patterns': ca.content_patterns
                        }
                        for ca in result.creator_video_analysis.creator_analyses
                    ],
                    'common_best_practices': [
                        bp.model_dump() for bp in result.creator_video_analysis.common_best_practices
                    ]
                }
            
            print(f"\n✅ Analysis complete in {result.processing_time_seconds:.1f}s\n")
            
            return jsonify(response_data)
            
        finally:
            # Keep video file for playback in report
            # TODO: Implement cleanup strategy (e.g., delete after 24 hours or on next upload)
            # if os.path.exists(video_path):
            #     os.remove(video_path)
            #     print(f"🗑️  Cleaned up temporary file: {filename}")
            print(f"📹 Video saved for playback: {filename}")
    
    except Exception as e:
        # Handle any errors and return user-friendly message
        print(f"\n❌ Error during analysis: {str(e)}\n")
        import traceback
        traceback.print_exc()
        
        return jsonify({
            'success': False,
            'error': f'Analysis failed: {str(e)}'
        }), 500


@app.route('/api/health', methods=['GET'])
def health_check():
    """
    Health check endpoint to verify the API is running.
    
    This is useful for:
    - Frontend to check if backend is ready
    - Monitoring/deployment systems
    - Debugging connection issues
    
    Returns:
        JSON with status and LLM provider info
    """
    from tiktok_copilot.utils import get_llm_provider
    
    return jsonify({
        'status': 'healthy',
        'llm_provider': get_llm_provider(),
        'version': '0.1.0'
    })


if __name__ == '__main__':
    """
    Run the Flask development server.
    
    The server runs on:
    - Host: 0.0.0.0 (accessible from other devices on network)
    - Port: 5000
    - Debug mode: Enabled (auto-reload on code changes)
    """
    print("\n" + "="*60)
    print("🚀 TikTok Copilot Web UI Starting...")
    print("="*60)
    print("\n📍 Access the app at: http://localhost:5000")
    print("💡 Press Ctrl+C to stop the server\n")
    
    app.run(host='0.0.0.0', port=5000, debug=True)
