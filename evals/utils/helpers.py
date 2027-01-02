"""
Helper utilities for evaluation framework
"""

import hashlib
import random
import string
from typing import Dict, Any, List
from datetime import datetime


def generate_user_id(email: str = None, seed: int = None) -> str:
    """
    Generate a consistent user ID
    
    Args:
        email: Email address to hash
        seed: Random seed for reproducibility
        
    Returns:
        User ID string
    """
    if email:
        return hashlib.md5(email.encode()).hexdigest()[:16]
    
    if seed is not None:
        random.seed(seed)
    
    return ''.join(random.choices(string.ascii_lowercase + string.digits, k=16))


def extract_tools_from_response(response: Dict[str, Any]) -> List[str]:
    """
    Extract list of tool names from response object
    
    Args:
        response: Agent response dictionary
        
    Returns:
        List of tool names
    """
    # Check common response formats
    if "tools_used" in response:
        return response["tools_used"]
    
    if "tool_calls" in response:
        tool_calls = response["tool_calls"]
        if isinstance(tool_calls, list):
            return [tc.get("name", tc.get("tool", "")) for tc in tool_calls]
    
    if "metadata" in response and "tools" in response["metadata"]:
        return response["metadata"]["tools"]
    
    return []


def extract_contexts_from_response(response: Dict[str, Any]) -> List[str]:
    """
    Extract tool output contexts from response for faithfulness checking
    
    Args:
        response: Agent response dictionary
        
    Returns:
        List of context strings
    """
    contexts = []
    
    # Check for tool outputs
    if "tool_outputs" in response:
        outputs = response["tool_outputs"]
        if isinstance(outputs, list):
            for output in outputs:
                if isinstance(output, dict) and "content" in output:
                    contexts.append(str(output["content"]))
                else:
                    contexts.append(str(output))
    
    # Check for retrieved documents (FAQ search)
    if "retrieved_docs" in response:
        docs = response["retrieved_docs"]
        if isinstance(docs, list):
            for doc in docs:
                if isinstance(doc, dict) and "content" in doc:
                    contexts.append(doc["content"])
                else:
                    contexts.append(str(doc))
    
    # Check metadata
    if "metadata" in response and "contexts" in response["metadata"]:
        metadata_contexts = response["metadata"]["contexts"]
        if isinstance(metadata_contexts, list):
            contexts.extend([str(c) for c in metadata_contexts])
    
    return contexts


def normalize_response(response: Any) -> Dict[str, Any]:
    """
    Normalize various response formats to standard dict
    
    Args:
        response: Response in various formats
        
    Returns:
        Normalized response dict
    """
    if isinstance(response, dict):
        return response
    
    if hasattr(response, "dict"):
        return response.dict()
    
    if hasattr(response, "__dict__"):
        return response.__dict__
    
    # Fallback
    return {"response": str(response)}


def calculate_token_cost(
    input_tokens: int,
    output_tokens: int,
    model: str = "gpt-4o-mini"
) -> float:
    """
    Calculate approximate cost of LLM call
    
    Args:
        input_tokens: Number of input tokens
        output_tokens: Number of output tokens
        model: Model name
        
    Returns:
        Cost in USD
    """
    # Pricing as of 2024 (per 1M tokens)
    pricing = {
        "gpt-4o-mini": {"input": 0.150, "output": 0.600},
        "gpt-4o": {"input": 2.50, "output": 10.00},
        "gpt-4-turbo": {"input": 10.00, "output": 30.00},
        "claude-3-5-sonnet-latest": {"input": 3.00, "output": 15.00},
    }
    
    if model not in pricing:
        return 0.0
    
    input_cost = (input_tokens / 1_000_000) * pricing[model]["input"]
    output_cost = (output_tokens / 1_000_000) * pricing[model]["output"]
    
    return input_cost + output_cost


def format_duration(seconds: float) -> str:
    """
    Format duration in human-readable form
    
    Args:
        seconds: Duration in seconds
        
    Returns:
        Formatted string (e.g., "2.5s", "150ms")
    """
    if seconds < 1:
        return f"{int(seconds * 1000)}ms"
    elif seconds < 60:
        return f"{seconds:.1f}s"
    elif seconds < 3600:
        minutes = int(seconds / 60)
        secs = int(seconds % 60)
        return f"{minutes}m {secs}s"
    else:
        hours = int(seconds / 3600)
        minutes = int((seconds % 3600) / 60)
        return f"{hours}h {minutes}m"


def truncate_text(text: str, max_length: int = 100, suffix: str = "...") -> str:
    """
    Truncate text to maximum length
    
    Args:
        text: Text to truncate
        max_length: Maximum length
        suffix: Suffix to add if truncated
        
    Returns:
        Truncated text
    """
    if len(text) <= max_length:
        return text
    return text[:max_length - len(suffix)] + suffix


def safe_divide(numerator: float, denominator: float, default: float = 0.0) -> float:
    """
    Safely divide two numbers, returning default if denominator is 0
    
    Args:
        numerator: Numerator
        denominator: Denominator
        default: Default value if division by zero
        
    Returns:
        Result of division or default
    """
    return numerator / denominator if denominator != 0 else default


def timestamp_to_iso(timestamp: Any) -> str:
    """
    Convert various timestamp formats to ISO string
    
    Args:
        timestamp: Timestamp in various formats
        
    Returns:
        ISO format string
    """
    if isinstance(timestamp, str):
        return timestamp
    
    if isinstance(timestamp, datetime):
        return timestamp.isoformat()
    
    if isinstance(timestamp, (int, float)):
        return datetime.fromtimestamp(timestamp).isoformat()
    
    return datetime.now().isoformat()


def deep_merge(dict1: Dict, dict2: Dict) -> Dict:
    """
    Deep merge two dictionaries
    
    Args:
        dict1: Base dictionary
        dict2: Dictionary to merge in (takes precedence)
        
    Returns:
        Merged dictionary
    """
    result = dict1.copy()
    
    for key, value in dict2.items():
        if key in result and isinstance(result[key], dict) and isinstance(value, dict):
            result[key] = deep_merge(result[key], value)
        else:
            result[key] = value
    
    return result
