"""
Langfuse Integration for TikTok Copilot.

This module provides observability across the entire agent pipeline using Langfuse.
Langfuse gives you a beautiful UI to visualize:
- Agent traces (inputs, outputs, timing)
- LLM calls (prompts, responses, tokens, cost)
- Search queries and results
- Nested spans showing the full execution flow

Setup:
1. Create a free account at https://cloud.langfuse.com
2. Create a project and get your API keys
3. Add to your .env file:
   LANGFUSE_PUBLIC_KEY=pk-...
   LANGFUSE_SECRET_KEY=sk-...
   LANGFUSE_HOST=https://cloud.langfuse.com  # or your self-hosted URL
"""

import os
from typing import Optional, Any, Dict
from functools import wraps
from contextlib import contextmanager
from dotenv import load_dotenv

load_dotenv()

# ============================================================================
# Langfuse Client Setup
# ============================================================================

# Check if Langfuse is configured
LANGFUSE_ENABLED = bool(os.getenv("LANGFUSE_PUBLIC_KEY")) and bool(os.getenv("LANGFUSE_SECRET_KEY"))

# Lazy import to avoid errors if langfuse not installed
_langfuse_client = None
_observe_decorator = None

def _get_langfuse():
    """
    Get the Langfuse client instance (lazy initialization).
    
    Uses the new v3 API with get_client().
    Returns None if Langfuse is not configured or not installed.
    """
    global _langfuse_client
    
    if not LANGFUSE_ENABLED:
        return None
    
    if _langfuse_client is None:
        try:
            from langfuse import get_client
            _langfuse_client = get_client()
        except ImportError:
            print("⚠️ Langfuse not installed. Run: pip install langfuse")
            return None
        except Exception as e:
            print(f"⚠️ Langfuse initialization failed: {e}")
            return None
    
    return _langfuse_client


def get_observe_decorator():
    """
    Get the Langfuse @observe decorator.
    
    Returns a no-op decorator if Langfuse is not available.
    """
    global _observe_decorator
    
    if _observe_decorator is not None:
        return _observe_decorator
    
    if not LANGFUSE_ENABLED:
        # Return a no-op decorator
        def noop_decorator(*args, **kwargs):
            def wrapper(func):
                return func
            return wrapper if not args or not callable(args[0]) else func
        _observe_decorator = noop_decorator
        return _observe_decorator
    
    try:
        from langfuse.decorators import observe
        _observe_decorator = observe
    except ImportError:
        def noop_decorator(*args, **kwargs):
            def wrapper(func):
                return func
            return wrapper if not args or not callable(args[0]) else args[0]
        _observe_decorator = noop_decorator
    
    return _observe_decorator


# ============================================================================
# Tracing Functions
# ============================================================================

def trace_llm_call(
    name: str,
    model: str,
    input_prompt: str,
    output: str,
    system_prompt: Optional[str] = None,
    metadata: Optional[Dict] = None,
    usage: Optional[Dict] = None
):
    """
    Log an LLM call to Langfuse.
    
    Uses the v3 API with start_as_current_observation.
    
    Args:
        name: Name of the generation (e.g., "research_synthesis")
        model: Model name (e.g., "gemini-2.0-flash")
        input_prompt: The user prompt sent to the LLM
        output: The LLM response
        system_prompt: Optional system prompt
        metadata: Optional metadata dict
        usage: Optional token usage dict {"input": X, "output": Y}
    """
    langfuse = _get_langfuse()
    if not langfuse:
        return
    
    try:
        # Use v3 API - create a generation observation
        with langfuse.start_as_current_observation(
            as_type="generation",
            name=name,
            model=model,
            input=input_prompt,
            metadata=metadata or {}
        ) as generation:
            generation.update(output=output)
        
        # Flush to ensure traces are sent
        langfuse.flush()
    except Exception as e:
        print(f"⚠️ Langfuse trace_llm_call failed: {e}")


def trace_search(
    name: str,
    query: str,
    results: list,
    metadata: Optional[Dict] = None
):
    """
    Log a search operation to Langfuse.
    
    Uses the v3 API with start_as_current_observation.
    
    Args:
        name: Name of the search (e.g., "serper_web_search")
        query: The search query
        results: List of search results
        metadata: Optional metadata dict
    """
    langfuse = _get_langfuse()
    if not langfuse:
        return
    
    try:
        # Use v3 API - create a span observation
        with langfuse.start_as_current_observation(
            as_type="span",
            name=name,
            input={"query": query},
            metadata=metadata or {}
        ) as span:
            span.update(output={"results": results[:5], "total_count": len(results)})
        
        # Flush to ensure traces are sent
        langfuse.flush()
    except Exception as e:
        print(f"⚠️ Langfuse trace_search failed: {e}")


@contextmanager
def trace_agent(name: str, input_data: Optional[Dict] = None):
    """
    Context manager to trace an entire agent execution.
    
    Uses the v3 API with start_as_current_observation.
    
    Usage:
        with trace_agent("ResearchAgent", {"niche": "fitness"}) as trace:
            # ... agent code ...
            trace.output = {"result": "..."}
    
    Args:
        name: Agent name
        input_data: Input parameters to the agent
    """
    langfuse = _get_langfuse()
    
    if not langfuse:
        # Yield a dummy object if Langfuse not available
        class DummyTrace:
            output = None
        yield DummyTrace()
        return
    
    try:
        # Use v3 API - create a span for the agent
        with langfuse.start_as_current_observation(
            as_type="span",
            name=name,
            input=input_data or {}
        ) as span:
            
            class TraceWrapper:
                def __init__(self, s):
                    self._span = s
                    self._output = None
                
                @property
                def output(self):
                    return self._output
                
                @output.setter
                def output(self, value):
                    self._output = value
                    self._span.update(output=value)
            
            wrapper = TraceWrapper(span)
            yield wrapper
        
        # Flush to ensure traces are sent
        langfuse.flush()
        
    except Exception as e:
        print(f"⚠️ Langfuse trace_agent failed: {e}")
        class DummyTrace:
            output = None
        yield DummyTrace()


def flush():
    """
    Flush all pending Langfuse events.
    
    Call this before your program exits to ensure all traces are sent.
    """
    langfuse = _get_langfuse()
    if langfuse:
        try:
            langfuse.flush()
        except Exception as e:
            print(f"⚠️ Langfuse flush failed: {e}")


# ============================================================================
# Decorator for Easy Integration
# ============================================================================

def observe_agent(name: Optional[str] = None):
    """
    Decorator to automatically trace a function with Langfuse.
    
    Usage:
        @observe_agent("ResearchAgent")
        def research(self, niche: str, audience: str):
            ...
    
    Args:
        name: Optional name for the trace (defaults to function name)
    """
    observe = get_observe_decorator()
    
    def decorator(func):
        # Use Langfuse's @observe if available
        if LANGFUSE_ENABLED:
            return observe(name=name or func.__name__)(func)
        return func
    
    return decorator


def observe_llm(name: Optional[str] = None):
    """
    Decorator to trace an LLM call function.
    
    Usage:
        @observe_llm("call_gemini")
        def call_llm(prompt: str) -> str:
            ...
    """
    observe = get_observe_decorator()
    
    def decorator(func):
        if LANGFUSE_ENABLED:
            return observe(name=name or func.__name__, as_type="generation")(func)
        return func
    
    return decorator


def observe_tool(name: Optional[str] = None):
    """
    Decorator to trace a tool/search function.
    
    Usage:
        @observe_tool("web_search")
        def search_web(query: str) -> list:
            ...
    """
    observe = get_observe_decorator()
    
    def decorator(func):
        if LANGFUSE_ENABLED:
            return observe(name=name or func.__name__, as_type="span")(func)
        return func
    
    return decorator


# ============================================================================
# Status Check
# ============================================================================

def check_langfuse_status():
    """
    Check if Langfuse is properly configured and print status.
    """
    print("\n" + "="*50)
    print("🔍 LANGFUSE STATUS")
    print("="*50)
    
    if not LANGFUSE_ENABLED:
        print("❌ Langfuse NOT configured")
        print("   Missing LANGFUSE_PUBLIC_KEY or LANGFUSE_SECRET_KEY")
        print("\n   To enable:")
        print("   1. Create account at https://cloud.langfuse.com")
        print("   2. Create a project and get API keys")
        print("   3. Add to .env:")
        print("      LANGFUSE_PUBLIC_KEY=pk-...")
        print("      LANGFUSE_SECRET_KEY=sk-...")
        return False
    
    langfuse = _get_langfuse()
    if langfuse:
        print("✅ Langfuse ENABLED")
        print(f"   Host: {os.getenv('LANGFUSE_HOST', 'https://cloud.langfuse.com')}")
        print(f"   Public Key: {os.getenv('LANGFUSE_PUBLIC_KEY')[:10]}...")
        return True
    else:
        print("❌ Langfuse client failed to initialize")
        return False


if __name__ == "__main__":
    check_langfuse_status()
