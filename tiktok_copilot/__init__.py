"""
TikTok Copilot - Multi-agent system for TikTok video optimization.
"""

from .orchestrator import TikTokCopilot
from .models import VideoInput, AnalysisResult

__version__ = "0.1.0"
__all__ = ["TikTokCopilot", "VideoInput", "AnalysisResult"]
