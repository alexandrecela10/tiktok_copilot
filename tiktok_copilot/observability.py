"""
Observability Module - Logs and traces the entire agent pipeline.

This module provides:
1. Structured logging for all agent operations
2. Trace IDs to follow requests end-to-end
3. Timing metrics for each step
4. Input/output capture for debugging
5. Search query and result logging

Usage:
    from tiktok_copilot.observability import get_logger, trace_agent, trace_llm_call

    logger = get_logger(__name__)
    
    with trace_agent("ResearchAgent", inputs={"niche": "fitness"}):
        # agent code here
        pass
"""

import os
import json
import time
import uuid
import logging
from datetime import datetime
from typing import Any, Dict, Optional, List
from dataclasses import dataclass, field, asdict
from contextlib import contextmanager
from functools import wraps
from pathlib import Path


# ============================================================================
# Configuration
# ============================================================================

# Set log level via environment variable (DEBUG, INFO, WARNING, ERROR)
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO").upper()

# Enable detailed tracing (shows full prompts/responses)
TRACE_ENABLED = os.getenv("TRACE_ENABLED", "true").lower() == "true"

# Save traces to file
SAVE_TRACES = os.getenv("SAVE_TRACES", "false").lower() == "true"
TRACES_DIR = Path(os.getenv("TRACES_DIR", "traces"))


# ============================================================================
# Data Classes for Structured Logging
# ============================================================================

@dataclass
class SearchTrace:
    """Captures a single search operation."""
    query: str
    api: str  # "serper", "tiktok", etc.
    num_results: int
    results: List[Dict[str, Any]] = field(default_factory=list)
    filtered_count: int = 0
    duration_ms: float = 0
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())


@dataclass
class LLMTrace:
    """Captures a single LLM call."""
    agent: str
    model: str
    system_prompt: str
    user_prompt: str
    response: Any = None
    response_format: Optional[str] = None
    temperature: float = 0.7
    duration_ms: float = 0
    tokens_used: Optional[int] = None
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())


@dataclass
class AgentTrace:
    """Captures an entire agent execution."""
    agent_name: str
    trace_id: str
    inputs: Dict[str, Any] = field(default_factory=dict)
    outputs: Dict[str, Any] = field(default_factory=dict)
    searches: List[SearchTrace] = field(default_factory=list)
    llm_calls: List[LLMTrace] = field(default_factory=list)
    duration_ms: float = 0
    status: str = "running"  # running, success, error
    error: Optional[str] = None
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())


# ============================================================================
# Global Trace Context
# ============================================================================

class TraceContext:
    """
    Global context for the current trace.
    Allows nested components to add to the current trace.
    """
    _current_trace: Optional[AgentTrace] = None
    _trace_stack: List[AgentTrace] = []
    _all_traces: List[AgentTrace] = []
    
    @classmethod
    def start_trace(cls, agent_name: str, inputs: Dict[str, Any] = None) -> AgentTrace:
        """Start a new trace for an agent."""
        trace = AgentTrace(
            agent_name=agent_name,
            trace_id=str(uuid.uuid4())[:8],
            inputs=inputs or {}
        )
        
        # Push current trace to stack if exists
        if cls._current_trace:
            cls._trace_stack.append(cls._current_trace)
        
        cls._current_trace = trace
        return trace
    
    @classmethod
    def end_trace(cls, outputs: Dict[str, Any] = None, error: str = None) -> AgentTrace:
        """End the current trace and return it."""
        if not cls._current_trace:
            return None
        
        trace = cls._current_trace
        trace.outputs = outputs or {}
        trace.status = "error" if error else "success"
        trace.error = error
        
        cls._all_traces.append(trace)
        
        # Pop previous trace from stack
        cls._current_trace = cls._trace_stack.pop() if cls._trace_stack else None
        
        return trace
    
    @classmethod
    def add_search(cls, search: SearchTrace):
        """Add a search trace to the current agent trace."""
        if cls._current_trace:
            cls._current_trace.searches.append(search)
    
    @classmethod
    def add_llm_call(cls, llm_trace: LLMTrace):
        """Add an LLM call trace to the current agent trace."""
        if cls._current_trace:
            cls._current_trace.llm_calls.append(llm_trace)
    
    @classmethod
    def get_current(cls) -> Optional[AgentTrace]:
        """Get the current trace."""
        return cls._current_trace
    
    @classmethod
    def get_all_traces(cls) -> List[AgentTrace]:
        """Get all completed traces."""
        return cls._all_traces
    
    @classmethod
    def clear(cls):
        """Clear all traces."""
        cls._current_trace = None
        cls._trace_stack = []
        cls._all_traces = []


# ============================================================================
# Logger Setup
# ============================================================================

def get_logger(name: str) -> logging.Logger:
    """
    Get a configured logger for the given module.
    
    Args:
        name: Module name (usually __name__)
        
    Returns:
        Configured logger instance
    """
    logger = logging.getLogger(name)
    
    if not logger.handlers:
        handler = logging.StreamHandler()
        formatter = logging.Formatter(
            '%(asctime)s | %(levelname)-8s | %(name)s | %(message)s',
            datefmt='%H:%M:%S'
        )
        handler.setFormatter(formatter)
        # Set handler level to DEBUG so it doesn't filter messages
        handler.setLevel(logging.DEBUG)
        logger.addHandler(handler)
    
    # Read LOG_LEVEL dynamically (not from module-level constant)
    # This allows command-line env vars to override .env file
    log_level = os.getenv("LOG_LEVEL", "INFO").upper()
    level = getattr(logging, log_level, logging.INFO)
    logger.setLevel(level)
    
    # Prevent duplicate logs by not propagating to root logger
    logger.propagate = False
    
    return logger


# Module-level logger
_logger = get_logger("observability")


# ============================================================================
# Tracing Decorators and Context Managers
# ============================================================================

@contextmanager
def trace_agent(agent_name: str, inputs: Dict[str, Any] = None):
    """
    Context manager to trace an agent's execution.
    
    Usage:
        with trace_agent("ResearchAgent", inputs={"niche": "fitness"}) as trace:
            # agent code
            trace.outputs = {"report": report}
    """
    start_time = time.time()
    trace = TraceContext.start_trace(agent_name, inputs)
    
    _logger.info(f"{'='*60}")
    _logger.info(f"🚀 AGENT START: {agent_name} [trace_id={trace.trace_id}]")
    if inputs and TRACE_ENABLED:
        _logger.info(f"📥 INPUTS: {_truncate(json.dumps(inputs, default=str), 200)}")
    
    try:
        yield trace
        trace.duration_ms = (time.time() - start_time) * 1000
        TraceContext.end_trace(trace.outputs)
        
        _logger.info(f"✅ AGENT COMPLETE: {agent_name} [{trace.duration_ms:.0f}ms]")
        if trace.outputs and TRACE_ENABLED:
            _logger.info(f"📤 OUTPUTS: {_truncate(json.dumps(trace.outputs, default=str), 200)}")
        _logger.info(f"{'='*60}")
        
    except Exception as e:
        trace.duration_ms = (time.time() - start_time) * 1000
        TraceContext.end_trace(error=str(e))
        _logger.error(f"❌ AGENT ERROR: {agent_name} - {e}")
        raise


def trace_search(query: str, api: str = "serper"):
    """
    Decorator to trace a search function.
    
    Usage:
        @trace_search("serper")
        def search_web(query: str, num_results: int = 10):
            ...
    """
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            start_time = time.time()
            actual_query = args[0] if args else kwargs.get("query", query)
            num_results = kwargs.get("num_results", 10)
            
            _logger.debug(f"🔍 SEARCH [{api}]: {actual_query}")
            
            results = func(*args, **kwargs)
            
            duration_ms = (time.time() - start_time) * 1000
            
            # Create search trace
            search_trace = SearchTrace(
                query=actual_query,
                api=api,
                num_results=len(results) if results else 0,
                results=[{"url": r.url, "title": r.title} for r in results] if results else [],
                duration_ms=duration_ms
            )
            TraceContext.add_search(search_trace)
            
            _logger.info(f"🔍 SEARCH: '{_truncate(actual_query, 50)}' → {len(results) if results else 0} results [{duration_ms:.0f}ms]")
            
            return results
        return wrapper
    return decorator


def trace_llm_call(agent: str):
    """
    Decorator to trace an LLM call.
    
    Usage:
        @trace_llm_call("ResearchAgent")
        def call_llm(system_prompt, user_prompt, ...):
            ...
    """
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            start_time = time.time()
            
            # Extract prompts from args/kwargs
            system_prompt = args[0] if len(args) > 0 else kwargs.get("system_prompt", "")
            user_prompt = args[1] if len(args) > 1 else kwargs.get("user_prompt", "")
            model = kwargs.get("model", os.getenv("GEMINI_MODEL", "gemini-2.0-flash"))
            temperature = kwargs.get("temperature", 0.7)
            response_format = kwargs.get("response_format")
            
            _logger.debug(f"🤖 LLM CALL [{agent}]: {_truncate(user_prompt, 100)}")
            
            result = func(*args, **kwargs)
            
            duration_ms = (time.time() - start_time) * 1000
            
            # Create LLM trace
            llm_trace = LLMTrace(
                agent=agent,
                model=model,
                system_prompt=system_prompt,
                user_prompt=user_prompt,
                response=_serialize_response(result),
                response_format=response_format.__name__ if response_format else None,
                temperature=temperature,
                duration_ms=duration_ms
            )
            TraceContext.add_llm_call(llm_trace)
            
            _logger.info(f"🤖 LLM: {agent} → {response_format.__name__ if response_format else 'text'} [{duration_ms:.0f}ms]")
            
            return result
        return wrapper
    return decorator


# ============================================================================
# Logging Helper Functions
# ============================================================================

def log_search_query(query: str, api: str = "serper", num_results: int = 0):
    """Log a search query and its results count."""
    _logger.info(f"🔍 SEARCH [{api}]: '{query}' → {num_results} results")


def log_search_results(results: List[Any], filtered: int = 0):
    """Log search results summary."""
    if results:
        _logger.info(f"   📋 Accepted: {len(results)} | Filtered: {filtered}")
        if TRACE_ENABLED:
            for r in results[:3]:  # Show first 3
                _logger.debug(f"      • {_truncate(r.title, 50)} ({r.url})")


def log_llm_prompt(agent: str, prompt: str, model: str = None):
    """Log an LLM prompt."""
    _logger.info(f"🤖 LLM [{agent}]: Sending prompt ({len(prompt)} chars)")
    if TRACE_ENABLED:
        _logger.debug(f"   📝 PROMPT: {_truncate(prompt, 500)}")


def log_llm_response(agent: str, response: Any, duration_ms: float = 0):
    """Log an LLM response."""
    response_str = _serialize_response(response)
    _logger.info(f"🤖 LLM [{agent}]: Response received [{duration_ms:.0f}ms]")
    if TRACE_ENABLED:
        _logger.debug(f"   📤 RESPONSE: {_truncate(response_str, 500)}")


def log_agent_step(agent: str, step: str, details: str = None):
    """Log an agent step."""
    msg = f"📍 [{agent}] {step}"
    if details:
        msg += f": {details}"
    _logger.info(msg)


# ============================================================================
# Trace Export Functions
# ============================================================================

def save_trace(trace: AgentTrace, filename: str = None):
    """Save a trace to a JSON file."""
    if not SAVE_TRACES:
        return
    
    TRACES_DIR.mkdir(exist_ok=True)
    
    if not filename:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{trace.agent_name}_{trace.trace_id}_{timestamp}.json"
    
    filepath = TRACES_DIR / filename
    
    with open(filepath, "w") as f:
        json.dump(asdict(trace), f, indent=2, default=str)
    
    _logger.info(f"💾 Trace saved: {filepath}")


def print_trace_summary(trace: AgentTrace):
    """Print a human-readable summary of a trace."""
    print("\n" + "="*70)
    print(f"📊 TRACE SUMMARY: {trace.agent_name}")
    print("="*70)
    print(f"   Trace ID: {trace.trace_id}")
    print(f"   Status: {trace.status}")
    print(f"   Duration: {trace.duration_ms:.0f}ms")
    print(f"   Timestamp: {trace.timestamp}")
    
    if trace.inputs:
        print(f"\n📥 INPUTS:")
        for k, v in trace.inputs.items():
            print(f"   • {k}: {_truncate(str(v), 60)}")
    
    if trace.searches:
        print(f"\n🔍 SEARCHES ({len(trace.searches)}):")
        for s in trace.searches:
            print(f"   • [{s.api}] '{_truncate(s.query, 40)}' → {s.num_results} results [{s.duration_ms:.0f}ms]")
    
    if trace.llm_calls:
        print(f"\n🤖 LLM CALLS ({len(trace.llm_calls)}):")
        for l in trace.llm_calls:
            print(f"   • [{l.agent}] {l.model} → {l.response_format or 'text'} [{l.duration_ms:.0f}ms]")
    
    if trace.outputs:
        print(f"\n📤 OUTPUTS:")
        for k, v in trace.outputs.items():
            print(f"   • {k}: {_truncate(str(v), 60)}")
    
    if trace.error:
        print(f"\n❌ ERROR: {trace.error}")
    
    print("="*70 + "\n")


def print_full_trace(trace: AgentTrace):
    """Print the full trace with all details (for debugging)."""
    print("\n" + "="*70)
    print(f"📊 FULL TRACE: {trace.agent_name}")
    print("="*70)
    
    print(json.dumps(asdict(trace), indent=2, default=str))
    
    print("="*70 + "\n")


# ============================================================================
# Helper Functions
# ============================================================================

def _truncate(text: str, max_length: int = 100) -> str:
    """Truncate text to max length."""
    if not text:
        return ""
    text = str(text).replace("\n", " ")
    if len(text) <= max_length:
        return text
    return text[:max_length-3] + "..."


def _serialize_response(response: Any) -> str:
    """Serialize a response object to string."""
    if response is None:
        return ""
    if isinstance(response, str):
        return response
    if hasattr(response, "model_dump"):  # Pydantic v2
        return json.dumps(response.model_dump(), default=str)
    if hasattr(response, "dict"):  # Pydantic v1
        return json.dumps(response.dict(), default=str)
    return str(response)


# ============================================================================
# Convenience Functions
# ============================================================================

def enable_debug_logging():
    """Enable debug-level logging for detailed traces."""
    global LOG_LEVEL
    LOG_LEVEL = "DEBUG"
    logging.getLogger().setLevel(logging.DEBUG)
    _logger.setLevel(logging.DEBUG)
    _logger.info("🔧 Debug logging enabled")


def enable_trace_saving(directory: str = "traces"):
    """Enable saving traces to files."""
    global SAVE_TRACES, TRACES_DIR
    SAVE_TRACES = True
    TRACES_DIR = Path(directory)
    TRACES_DIR.mkdir(exist_ok=True)
    _logger.info(f"💾 Trace saving enabled: {TRACES_DIR}")
