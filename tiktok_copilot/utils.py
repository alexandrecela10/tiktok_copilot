"""
Utility functions for TikTok Copilot.

Provides helper functions for video processing, API calls, and common operations.
"""

import os
import cv2
import json
import time
import re
from typing import Dict, Any, Optional, Union
from openai import OpenAI
from google import genai
from google.genai import types
from google.genai.errors import ClientError
from dotenv import load_dotenv

load_dotenv()  # Don't override command-line env vars

# Import observability (lazy import to avoid circular dependency)
_logger = None

def _get_logger():
    global _logger
    if _logger is None:
        from .observability import get_logger
        _logger = get_logger(__name__)
    return _logger


def get_openai_client() -> OpenAI:
    """
    Initialize and return an OpenAI client.
    
    Returns:
        Configured OpenAI client instance
        
    Raises:
        ValueError: If OPENAI_API_KEY is not set
    """
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise ValueError(
            "OPENAI_API_KEY not found. Please set it in your .env file."
        )
    return OpenAI(api_key=api_key)


def get_gemini_client() -> genai.Client:
    """
    Initialize and return a Gemini API client.
    
    The new google-genai package uses a Client object instead of
    global configuration. This is cleaner and more explicit.
    
    Returns:
        Configured Gemini client instance
        
    Raises:
        ValueError: If GEMINI_API_KEY is not set
    """
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise ValueError(
            "GEMINI_API_KEY not found. Please set it in your .env file."
        )
    return genai.Client(api_key=api_key)


def get_llm_provider() -> str:
    """
    Determine which LLM provider to use based on environment variables.
    
    Priority:
    1. LLM_PROVIDER env var ("openai" or "gemini")
    2. If GEMINI_API_KEY exists, use Gemini
    3. If OPENAI_API_KEY exists, use OpenAI
    4. Default to OpenAI
    
    Returns:
        "openai" or "gemini"
    """
    provider = os.getenv("LLM_PROVIDER", "").lower()
    if provider in ["openai", "gemini"]:
        return provider
    
    if os.getenv("GEMINI_API_KEY"):
        return "gemini"
    
    return "openai"


def get_video_metadata(video_path: str) -> Dict[str, Any]:
    """
    Extract basic metadata from a video file.
    
    This function uses OpenCV to read video properties like duration,
    frame count, resolution, and FPS.
    
    Args:
        video_path: Path to the video file
        
    Returns:
        Dictionary containing video metadata:
        - duration_seconds: Video length in seconds
        - frame_count: Total number of frames
        - fps: Frames per second
        - width: Video width in pixels
        - height: Video height in pixels
        - aspect_ratio: Width/height ratio
        
    Raises:
        FileNotFoundError: If video file doesn't exist
        ValueError: If video cannot be read
    """
    if not os.path.exists(video_path):
        raise FileNotFoundError(f"Video file not found: {video_path}")
    
    # Open the video file
    cap = cv2.VideoCapture(video_path)
    
    if not cap.isOpened():
        raise ValueError(f"Cannot open video file: {video_path}")
    
    # Extract metadata
    fps = cap.get(cv2.CAP_PROP_FPS)
    frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    
    # Calculate duration
    duration_seconds = frame_count / fps if fps > 0 else 0
    
    # Calculate aspect ratio
    aspect_ratio = width / height if height > 0 else 0
    
    cap.release()
    
    return {
        "duration_seconds": duration_seconds,
        "frame_count": frame_count,
        "fps": fps,
        "width": width,
        "height": height,
        "aspect_ratio": aspect_ratio
    }


def extract_video_frames(video_path: str, num_frames: int = 5) -> list:
    """
    Extract evenly-spaced frames from a video for analysis.
    
    This helps agents "see" the video content by sampling key frames.
    
    Args:
        video_path: Path to the video file
        num_frames: Number of frames to extract (default: 5)
        
    Returns:
        List of frame data (as numpy arrays)
        
    Raises:
        FileNotFoundError: If video file doesn't exist
        ValueError: If video cannot be read
    """
    if not os.path.exists(video_path):
        raise FileNotFoundError(f"Video file not found: {video_path}")
    
    cap = cv2.VideoCapture(video_path)
    
    if not cap.isOpened():
        raise ValueError(f"Cannot open video file: {video_path}")
    
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    
    # Calculate frame indices to extract (evenly spaced)
    frame_indices = [int(i * total_frames / num_frames) for i in range(num_frames)]
    
    frames = []
    for idx in frame_indices:
        cap.set(cv2.CAP_PROP_POS_FRAMES, idx)
        ret, frame = cap.read()
        if ret:
            frames.append(frame)
    
    cap.release()
    
    return frames


def call_llm(
    system_prompt: str,
    user_prompt: str,
    model: Optional[str] = None,
    temperature: float = 0.7,
    response_format: Optional[type] = None
) -> Any:
    """
    Make a call to the LLM API (OpenAI or Gemini) with structured output support.
    
    This is the core function used by all agents to interact with the LLM.
    It supports both text responses and structured Pydantic model outputs.
    Automatically detects which provider to use based on environment variables.
    
    Args:
        system_prompt: System message defining agent behavior
        user_prompt: User message with the task/question
        model: Model to use (defaults to env var or provider default)
        temperature: Sampling temperature (0-2, default: 0.7)
        response_format: Optional Pydantic model for structured output
        
    Returns:
        Either a string (text response) or Pydantic model instance
        
    Example:
        # Text response
        response = call_llm(
            system_prompt="You are a helpful assistant",
            user_prompt="What is TikTok?"
        )
        
        # Structured response
        response = call_llm(
            system_prompt="Analyze this video",
            user_prompt="Video: ...",
            response_format=VideoAnalysisReport
        )
    """
    provider = get_llm_provider()
    logger = _get_logger()
    
    # Log the LLM call
    start_time = time.time()
    response_type = response_format.__name__ if response_format else "text"
    model_name = model or os.getenv("GEMINI_MODEL" if provider == "gemini" else "OPENAI_MODEL", "unknown")
    logger.info(f"🤖 LLM CALL [{provider}]: {response_type} (prompt: {len(user_prompt)} chars)")
    logger.debug(f"   📝 SYSTEM: {system_prompt[:100]}...")
    logger.debug(f"   📝 USER: {user_prompt[:200]}...")
    
    if provider == "gemini":
        result = _call_gemini(
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            model=model,
            temperature=temperature,
            response_format=response_format
        )
    else:
        result = _call_openai(
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            model=model,
            temperature=temperature,
            response_format=response_format
        )
    
    duration_ms = (time.time() - start_time) * 1000
    logger.info(f"🤖 LLM RESPONSE [{provider}]: {response_type} [{duration_ms:.0f}ms]")
    
    # Log to Langfuse if enabled
    try:
        from .langfuse_integration import trace_llm_call, LANGFUSE_ENABLED
        if LANGFUSE_ENABLED:
            output_str = str(result) if result else ""
            trace_llm_call(
                name=f"call_llm_{response_type}",
                model=model_name,
                input_prompt=user_prompt,
                output=output_str[:2000],  # Truncate for Langfuse
                system_prompt=system_prompt,
                metadata={"provider": provider, "temperature": temperature}
            )
    except ImportError:
        pass  # Langfuse not installed
    
    return result


def _call_openai(
    system_prompt: str,
    user_prompt: str,
    model: Optional[str] = None,
    temperature: float = 0.7,
    response_format: Optional[type] = None
) -> Any:
    """
    Call OpenAI API.
    
    This function handles OpenAI-specific API calls with structured outputs.
    """
    client = get_openai_client()
    
    model = model or os.getenv("OPENAI_MODEL", "gpt-4o")
    
    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_prompt}
    ]
    
    if response_format:
        completion = client.beta.chat.completions.parse(
            model=model,
            messages=messages,
            temperature=temperature,
            response_format=response_format
        )
        return completion.choices[0].message.parsed
    else:
        completion = client.chat.completions.create(
            model=model,
            messages=messages,
            temperature=temperature
        )
        return completion.choices[0].message.content


def _call_gemini(
    system_prompt: str,
    user_prompt: str,
    model: Optional[str] = None,
    temperature: float = 0.7,
    response_format: Optional[type] = None,
    max_retries: int = 3
) -> Any:
    """
    Call Gemini API using the new google-genai package.
    
    This function handles Gemini-specific API calls with automatic retry
    for rate limit errors (429). It will wait and retry up to max_retries times.
    
    The new google-genai package uses:
    - Client object instead of global config
    - client.models.generate_content() instead of GenerativeModel
    - types.GenerateContentConfig for configuration
    """
    client = get_gemini_client()
    
    # Use model from parameter, env var, or default to gemini-2.0-flash
    model = model or os.getenv("GEMINI_MODEL", "gemini-2.0-flash")
    
    # Combine system and user prompts
    combined_prompt = f"{system_prompt}\n\n{user_prompt}"
    
    # Build the prompt (with JSON schema if structured output needed)
    if response_format:
        # Get schema and extract just the field definitions (not the full schema)
        schema = response_format.model_json_schema()
        
        # Build a simpler field description for the model
        fields_desc = []
        properties = schema.get("properties", {})
        required = schema.get("required", [])
        
        for field_name, field_info in properties.items():
            field_type = field_info.get("type", "string")
            field_desc = field_info.get("description", "")
            is_required = "required" if field_name in required else "optional"
            
            if field_type == "array":
                item_type = field_info.get("items", {}).get("type", "string")
                fields_desc.append(f'  - "{field_name}": array of {item_type}s ({is_required}) - {field_desc}')
            else:
                fields_desc.append(f'  - "{field_name}": {field_type} ({is_required}) - {field_desc}')
        
        fields_text = "\n".join(fields_desc)
        
        prompt = f"""{combined_prompt}

YOUR RESPONSE MUST BE A VALID JSON OBJECT with these fields:
{fields_text}

CRITICAL INSTRUCTIONS:
1. Return ONLY a JSON object with actual data values
2. Do NOT return the schema definition - return real content
3. No markdown, no code blocks, no explanations - just the JSON
4. All array fields should contain actual string items, not empty arrays
5. Generate creative, relevant content based on the task above

Example format (use your own content):
{{"field1": "actual value", "field2": ["item1", "item2"]}}
"""
    else:
        prompt = combined_prompt
    
    # Retry loop for rate limit handling
    for attempt in range(max_retries):
        try:
            response = client.models.generate_content(
                model=model,
                contents=prompt,
                config=types.GenerateContentConfig(
                    temperature=temperature,
                )
            )
            
            # Success! Process the response
            if response_format:
                response_text = response.text.strip()
                
                # Strip markdown code blocks if present
                if response_text.startswith("```json"):
                    response_text = response_text.split("```json")[1].split("```")[0].strip()
                elif response_text.startswith("```"):
                    response_text = response_text.split("```")[1].split("```")[0].strip()
                
                try:
                    json_data = json.loads(response_text)
                    return response_format(**json_data)
                except json.JSONDecodeError as e:
                    raise ValueError(f"Failed to parse Gemini response as JSON: {e}\nResponse: {response_text}")
                except Exception as e:
                    raise ValueError(f"Failed to create Pydantic model from Gemini response: {e}\nData: {json_data}")
            else:
                return response.text
                
        except ClientError as e:
            # Check if it's a rate limit error (429)
            if e.code == 429:
                # Extract retry delay from error message
                retry_match = re.search(r'retry in (\d+(?:\.\d+)?)', str(e).lower())
                if retry_match:
                    wait_time = float(retry_match.group(1)) + 2  # Add 2 seconds buffer
                else:
                    wait_time = 45  # Default wait time
                
                if attempt < max_retries - 1:
                    print(f"⏳ Rate limit hit. Waiting {wait_time:.0f} seconds before retry ({attempt + 1}/{max_retries})...")
                    time.sleep(wait_time)
                    continue
                else:
                    raise ValueError(f"Rate limit exceeded after {max_retries} retries. Please wait a minute and try again.")
            else:
                # Re-raise non-rate-limit errors
                raise


def format_duration(seconds: float) -> str:
    """
    Format duration in seconds to human-readable string.
    
    Args:
        seconds: Duration in seconds
        
    Returns:
        Formatted string (e.g., "1m 30s" or "45s")
    """
    minutes = int(seconds // 60)
    secs = int(seconds % 60)
    
    if minutes > 0:
        return f"{minutes}m {secs}s"
    return f"{secs}s"
