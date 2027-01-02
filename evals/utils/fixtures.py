"""
Test fixtures for evaluation framework
"""

import time
from typing import Dict, Any, List, Optional
from datetime import datetime
import httpx

from evals.config import get_config


class AgentFixture:
    """
    Fixture for interacting with the agent under test
    
    Provides a clean interface for sending messages and
    extracting structured responses for evaluation.
    """
    
    def __init__(self, base_url: Optional[str] = None, client_config: Optional[Dict] = None):
        """
        Initialize agent fixture
        
        Args:
            base_url: Base URL of agent API (defaults to config)
            client_config: Optional client configuration overrides
        """
        config = get_config()
        self.base_url = base_url or config.agent_base_url
        self.client_config = client_config or {}
        self.session_id = None
        self.message_history: List[Dict] = []
        
    def chat(
        self,
        message: str,
        session_id: Optional[str] = None,
        **kwargs
    ) -> Dict[str, Any]:
        """
        Send a message to the agent
        
        Args:
            message: User message text
            session_id: Optional session ID for continuity
            **kwargs: Additional parameters to send
            
        Returns:
            Structured response dict with metrics
        """
        start_time = time.time()
        
        # Use provided session_id or create/reuse one
        if session_id:
            self.session_id = session_id
        elif not self.session_id:
            self.session_id = f"test_{int(time.time())}"
        
        # Prepare request
        payload = {
            "message": message,
            "session_id": self.session_id,
            **self.client_config,
            **kwargs
        }
        
        try:
            # Call agent API
            with httpx.Client(timeout=30.0) as client:
                response = client.post(
                    f"{self.base_url}/chat",
                    json=payload
                )
                response.raise_for_status()
                result = response.json()
            
            # Calculate latency
            latency_ms = (time.time() - start_time) * 1000
            
            # Structure response
            structured_response = {
                "response": result.get("response", ""),
                "session_id": result.get("session_id", self.session_id),
                "run_id": result.get("run_id"),
                "tools_used": result.get("tools_used", []),
                "tool_outputs": result.get("tool_outputs", []),
                "escalated": result.get("escalated", False),
                "output_guard_passed": result.get("output_guard_passed", True),
                "output_guard_reason": result.get("output_guard_reason"),
                "fcr_failure": result.get("fcr_failure", False),
                "issue_category": result.get("issue_category"),
                "turn_count": result.get("turn_count", 1),
                "latency_ms": result.get("latency_ms", latency_ms),
                "metadata": result.get("metadata", {}),
                "raw_response": result
            }
            
            # Track history
            self.message_history.append({
                "message": message,
                "response": structured_response,
                "timestamp": datetime.now().isoformat()
            })
            
            return structured_response
            
        except httpx.HTTPError as e:
            # Return error response
            return {
                "response": f"Error: {str(e)}",
                "session_id": self.session_id,
                "error": True,
                "error_details": str(e),
                "latency_ms": (time.time() - start_time) * 1000,
                "tools_used": [],
                "escalated": True
            }
    
    def reset_session(self):
        """Reset session for new conversation"""
        self.session_id = None
        self.message_history = []
    
    def get_history(self) -> List[Dict]:
        """Get conversation history"""
        return self.message_history.copy()


def create_test_response(
    response_text: str,
    tools_used: Optional[List[str]] = None,
    escalated: bool = False,
    latency_ms: float = 1000.0,
    **kwargs
) -> Dict[str, Any]:
    """
    Create a mock response object for testing
    
    Args:
        response_text: Response text
        tools_used: List of tools used
        escalated: Whether escalated
        latency_ms: Simulated latency
        **kwargs: Additional fields
        
    Returns:
        Mock response dict
    """
    return {
        "response": response_text,
        "session_id": f"test_{int(time.time())}",
        "run_id": f"run_{int(time.time())}",
        "tools_used": tools_used or [],
        "tool_outputs": [],
        "escalated": escalated,
        "output_guard_passed": True,
        "output_guard_reason": None,
        "fcr_failure": False,
        "issue_category": "general_inquiry",
        "turn_count": 1,
        "latency_ms": latency_ms,
        "metadata": {},
        **kwargs
    }


def create_multi_turn_fixture() -> AgentFixture:
    """
    Create fixture configured for multi-turn testing
    """
    return AgentFixture()


def create_store_specific_fixture(store_type: str) -> AgentFixture:
    """
    Create fixture with store-type specific configuration
    
    Args:
        store_type: 'digital', 'physical', or 'hybrid'
    """
    client_config = {
        "store_type": store_type
    }
    
    if store_type == "digital":
        client_config["supported_tools"] = [
            "get_order_by_id",
            "get_downloads_by_email",
            "regenerate_download_link",
            "create_refund",
            "vector_search_faq"
        ]
    elif store_type == "physical":
        client_config["supported_tools"] = [
            "get_order_by_id",
            "track_order_shipment",
            "create_return_request",
            "vector_search_faq"
        ]
    
    return AgentFixture(client_config=client_config)
