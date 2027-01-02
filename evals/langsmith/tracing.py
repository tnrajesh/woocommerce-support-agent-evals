"""
LangSmith Tracing Integration

Provides decorators and utilities for tracing agent calls to LangSmith
for debugging, observability, and performance monitoring.
"""

import os
import time
from typing import Dict, Any, Optional, Callable
from functools import wraps
from datetime import datetime


class LangSmithTracer:
    """
    LangSmith tracer for agent calls
    
    Traces agent interactions to LangSmith for:
    - Debugging (see inputs, outputs, intermediate steps)
    - Performance monitoring (latency, token usage)
    - Cost tracking (token costs per query)
    - Error analysis (failure traces)
    """
    
    def __init__(self, project_name: Optional[str] = None, enabled: bool = True):
        """
        Initialize LangSmith tracer
        
        Args:
            project_name: LangSmith project name (defaults to env var)
            enabled: Whether tracing is enabled
        """
        self.enabled = enabled and os.getenv("LANGCHAIN_TRACING_V2", "false").lower() == "true"
        self.project_name = project_name or os.getenv("LANGCHAIN_PROJECT", "woo-evals-test")
        
        if self.enabled:
            try:
                from langsmith import Client
                self.client = Client(api_key=os.getenv("LANGCHAIN_API_KEY"))
                self._validate_connection()
            except ImportError:
                print("Warning: langsmith not installed. Install with: pip install langsmith")
                self.enabled = False
            except Exception as e:
                print(f"Warning: Could not connect to LangSmith: {e}")
                self.enabled = False
    
    def _validate_connection(self):
        """Validate LangSmith connection"""
        try:
            self.client.list_datasets(limit=1)
        except Exception as e:
            print(f"Warning: LangSmith connection validation failed: {e}")
            self.enabled = False
    
    def trace_agent_call(
        self,
        name: str,
        inputs: Dict[str, Any],
        outputs: Dict[str, Any],
        metadata: Optional[Dict[str, Any]] = None,
        tags: Optional[list] = None,
        error: Optional[Exception] = None
    ) -> Optional[str]:
        """
        Trace an agent call to LangSmith
        
        Args:
            name: Name of the operation (e.g., "agent_chat", "tool_call")
            inputs: Input data
            outputs: Output data
            metadata: Additional metadata
            tags: Tags for filtering
            error: Exception if call failed
            
        Returns:
            Run ID if successful, None otherwise
        """
        if not self.enabled:
            return None
        
        try:
            from langsmith import traceable
            
            # Create run
            run = self.client.create_run(
                name=name,
                run_type="chain",
                inputs=inputs,
                outputs=outputs if not error else {"error": str(error)},
                project_name=self.project_name,
                tags=tags or [],
                extra=metadata or {},
                error=str(error) if error else None
            )
            
            return str(run.id)
        except Exception as e:
            print(f"Warning: Failed to trace to LangSmith: {e}")
            return None


def trace_agent_call(
    name: Optional[str] = None,
    project_name: Optional[str] = None,
    tags: Optional[list] = None,
    metadata: Optional[Dict[str, Any]] = None
):
    """
    Decorator to trace agent function calls to LangSmith
    
    Usage:
        @trace_agent_call(name="empathy_check", tags=["empathy", "customer-experience"])
        def check_empathy(agent, question):
            response = agent.chat(question)
            return response
    
    Args:
        name: Name for the trace (defaults to function name)
        project_name: LangSmith project (defaults to env var)
        tags: Tags for filtering
        metadata: Additional metadata
    """
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(*args, **kwargs):
            tracer = LangSmithTracer(project_name=project_name)
            
            if not tracer.enabled:
                # Tracing disabled, just run function
                return func(*args, **kwargs)
            
            trace_name = name or func.__name__
            start_time = time.time()
            
            # Prepare inputs
            inputs = {
                "args": [str(arg) for arg in args],
                "kwargs": {k: str(v) for k, v in kwargs.items()}
            }
            
            try:
                # Run function
                result = func(*args, **kwargs)
                
                # Prepare outputs
                outputs = {
                    "result": result,
                    "duration_ms": round((time.time() - start_time) * 1000, 2)
                }
                
                # Trace to LangSmith
                run_metadata = metadata or {}
                run_metadata["function"] = func.__name__
                run_metadata["duration_ms"] = outputs["duration_ms"]
                
                tracer.trace_agent_call(
                    name=trace_name,
                    inputs=inputs,
                    outputs=outputs,
                    metadata=run_metadata,
                    tags=tags
                )
                
                return result
                
            except Exception as e:
                # Trace error
                outputs = {
                    "error": str(e),
                    "error_type": type(e).__name__,
                    "duration_ms": round((time.time() - start_time) * 1000, 2)
                }
                
                run_metadata = metadata or {}
                run_metadata["function"] = func.__name__
                run_metadata["error"] = True
                
                tracer.trace_agent_call(
                    name=trace_name,
                    inputs=inputs,
                    outputs=outputs,
                    metadata=run_metadata,
                    tags=tags,
                    error=e
                )
                
                raise
        
        return wrapper
    return decorator


class AgentCallTracer:
    """
    Context manager for tracing agent calls
    
    Usage:
        with AgentCallTracer("agent_chat", inputs={"question": q}) as tracer:
            response = agent.chat(q)
            tracer.set_outputs({"response": response})
    """
    
    def __init__(
        self,
        name: str,
        inputs: Dict[str, Any],
        project_name: Optional[str] = None,
        tags: Optional[list] = None,
        metadata: Optional[Dict[str, Any]] = None
    ):
        self.name = name
        self.inputs = inputs
        self.tracer = LangSmithTracer(project_name=project_name)
        self.tags = tags or []
        self.metadata = metadata or {}
        self.outputs = {}
        self.start_time = None
        self.run_id = None
    
    def __enter__(self):
        self.start_time = time.time()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        if not self.tracer.enabled:
            return
        
        duration_ms = round((time.time() - self.start_time) * 1000, 2)
        self.metadata["duration_ms"] = duration_ms
        
        if exc_val:
            # Error occurred
            self.outputs["error"] = str(exc_val)
            self.outputs["error_type"] = type(exc_val).__name__
            error = exc_val
        else:
            error = None
        
        # Trace to LangSmith
        self.run_id = self.tracer.trace_agent_call(
            name=self.name,
            inputs=self.inputs,
            outputs=self.outputs,
            metadata=self.metadata,
            tags=self.tags,
            error=error
        )
    
    def set_outputs(self, outputs: Dict[str, Any]):
        """Set outputs for the trace"""
        self.outputs.update(outputs)
    
    def add_metadata(self, key: str, value: Any):
        """Add metadata to the trace"""
        self.metadata[key] = value
    
    def add_tag(self, tag: str):
        """Add a tag to the trace"""
        if tag not in self.tags:
            self.tags.append(tag)
    
    def link_to_agent_trace(self, agent_response: Dict[str, Any]):
        """
        Link this evaluation trace to the agent's internal trace
        
        Args:
            agent_response: Agent response containing run_id
        """
        agent_run_id = agent_response.get("run_id")
        if agent_run_id:
            self.add_metadata("agent_run_id", agent_run_id)
            self.add_metadata("agent_trace_url", get_trace_url(agent_run_id, "woo-support-agent"))
            self.add_tag("linked_to_agent")


def get_trace_url(run_id: str, project_name: Optional[str] = None) -> str:
    """
    Get LangSmith trace URL for a run ID
    
    Args:
        run_id: LangSmith run ID
        project_name: Project name (defaults to env var)
    
    Returns:
        URL to view trace in LangSmith
    """
    project = project_name or os.getenv("LANGCHAIN_PROJECT", "woo-evals-test")
    return f"https://smith.langchain.com/o/default/projects/p/{project}/r/{run_id}"
