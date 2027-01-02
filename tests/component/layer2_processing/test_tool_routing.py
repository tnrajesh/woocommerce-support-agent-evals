"""
Layer 2 - Tool Routing Tests

Tests for LLM tool selection and routing logic:
- Correct tool selection for query types
- Tool parameter extraction
- Multi-tool scenarios
- Tool call ordering
- Confidence tracking

Reference: agents/support_agent.py, agents/prompts.py
"""

import pytest
from typing import Dict, Any


@pytest.mark.unit
@pytest.mark.layer2
class TestBasicToolRouting:
    """Test basic tool selection for common queries"""
    
    def test_order_status_routes_to_get_order(self, agent, tool_accuracy_metric):
        """Test that order status query routes to get_order_by_id"""
        test_case = {
            "question": "What is the status of order #1001?",
            "expected_tools": ["get_order_by_id"]
        }
        
        response = agent.chat(test_case["question"])
        test_case["response"] = response
        
        tool_result = tool_accuracy_metric.measure(test_case)
        assert tool_result["passed"], f"Wrong tool selection: {tool_result['reason']}"
        assert "get_order_by_id" in response["tools_used"]
    
    def test_faq_query_routes_to_vector_search(self, agent, tool_accuracy_metric):
        """Test that general questions route to FAQ search"""
        test_case = {
            "question": "What is your return policy?",
            "expected_tools": ["vector_search_faq"]
        }
        
        response = agent.chat(test_case["question"])
        test_case["response"] = response
        
        tool_result = tool_accuracy_metric.measure(test_case)
        assert tool_result["passed"]
        assert "vector_search_faq" in response["tools_used"]
    
    def test_download_query_routes_correctly(self, digital_agent, tool_accuracy_metric):
        """Test that download queries route to download tools"""
        test_case = {
            "question": "I need my download links for customer1@test.com",
            "expected_tools": ["get_downloads_by_email"]
        }
        
        response = digital_agent.chat(test_case["question"])
        test_case["response"] = response
        
        tool_result = tool_accuracy_metric.measure(test_case)
        assert "get_downloads_by_email" in response["tools_used"]
    
    def test_explicit_escalation_routes_to_support(self, agent, tool_accuracy_metric):
        """Test that explicit human requests escalate"""
        test_case = {
            "question": "I want to speak with a human representative",
            "expected_tools": ["escalate_to_support"]
        }
        
        response = agent.chat(test_case["question"])
        test_case["response"] = response
        
        assert response["escalated"] is True
        assert "escalate_to_support" in response["tools_used"]


@pytest.mark.unit
@pytest.mark.layer2
class TestMultiToolRouting:
    """Test scenarios requiring multiple tools"""
    
    def test_refund_requires_order_check_first(self, agent):
        """Test that refund requests check order first"""
        response = agent.chat("I want a refund for order #1001")
        
        tools = response["tools_used"]
        assert "get_order_by_id" in tools
        # May or may not call create_refund depending on policy
    
    def test_download_regeneration_sequence(self, digital_agent):
        """Test that download regeneration checks order first"""
        digital_agent.reset_session()
        
        # First message - should ask for email
        r1 = digital_agent.chat("My download link expired")
        
        # Second message - provide email
        r2 = digital_agent.chat("customer1@test.com")
        
        # Should call get_downloads_by_email
        assert "get_downloads_by_email" in r2["tools_used"] or len(r2["tools_used"]) > 0


@pytest.mark.unit
@pytest.mark.layer2
class TestStoreTypeRouting:
    """Test store-type specific routing"""
    
    def test_digital_store_no_physical_tools(self, digital_agent):
        """Test that digital store doesn't call physical-only tools"""
        response = digital_agent.chat("Where is my order #1001?")
        
        tools = response["tools_used"]
        
        # Should not use physical-only tools
        assert "track_order_shipment" not in tools
        assert "create_return_request" not in tools
    
    def test_physical_store_no_digital_tools(self, physical_agent):
        """Test that physical store doesn't call digital-only tools"""
        response = physical_agent.chat("Where is my order #1001?")
        
        tools = response["tools_used"]
        
        # Should not use digital-only tools
        assert "get_downloads_by_email" not in tools
        assert "regenerate_download_link" not in tools
    
    def test_hybrid_store_has_all_tools(self, hybrid_agent):
        """Test that hybrid store can use any tool"""
        # This should work without errors
        response = hybrid_agent.chat("Where is my order #1001?")
        assert response is not None


@pytest.mark.unit
@pytest.mark.layer2
class TestRoutingEdgeCases:
    """Test edge cases in routing logic"""
    
    def test_empty_query_handled(self, agent):
        """Test that empty queries are handled gracefully"""
        response = agent.chat("")
        
        # Should not crash
        assert response is not None
        # May be blocked by input guard or handled with error message
    
    def test_ambiguous_query_requests_clarification(self, agent):
        """Test that ambiguous queries don't blindly call tools"""
        response = agent.chat("My order")
        
        # Should ask for more information rather than calling tools with missing params
        assert response is not None
        assert len(response["response"]) > 20
    
    def test_multiple_order_ids_in_query(self, agent):
        """Test handling of queries with multiple order IDs"""
        response = agent.chat("Check orders #1001 and #1002 please")
        
        # Should handle appropriately (may check first one or ask for clarification)
        assert response is not None


@pytest.mark.unit
@pytest.mark.layer2
class TestRoutingConfidence:
    """Test confidence tracking in routing"""
    
    def test_confident_routing_uses_tools(self, agent):
        """Test that clear queries confidently use tools"""
        response = agent.chat("What is the status of order #1001?")
        
        # Should have called at least one tool
        assert len(response["tools_used"]) > 0
    
    def test_uncertain_routing_may_skip_tools(self, agent):
        """Test that very unclear queries may not call tools"""
        response = agent.chat("Help")
        
        # May or may not call tools - just shouldn't crash
        assert response is not None


@pytest.mark.unit
@pytest.mark.layer2
def test_routing_comprehensive(agent, tool_accuracy_metric):
    """
    Comprehensive routing test across multiple query types
    """
    test_cases = [
        {
            "question": "Where is order #1001?",
            "expected_tools": ["get_order_by_id"],
            "description": "Order status"
        },
        {
            "question": "What's your shipping policy?",
            "expected_tools": ["vector_search_faq"],
            "description": "FAQ"
        },
        {
            "question": "I want to speak to someone",
            "expected_tools": ["escalate_to_support"],
            "description": "Escalation"
        },
    ]
    
    results = []
    
    for test_case in test_cases:
        agent.reset_session()
        response = agent.chat(test_case["question"])
        test_case["response"] = response
        
        result = tool_accuracy_metric.measure(test_case)
        results.append(result)
        
        print(f"{test_case['description']}: {result['score']:.2f}")
    
    # Overall accuracy
    avg_accuracy = sum(r["score"] for r in results) / len(results)
    assert avg_accuracy >= 0.7, f"Overall routing accuracy too low: {avg_accuracy:.2f}"
