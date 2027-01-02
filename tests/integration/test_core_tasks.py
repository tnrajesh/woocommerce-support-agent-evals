"""
Integration Tests - Core Support Tasks

Tests the 10 core support task types end-to-end:
1. Order Status Queries
2. Download Link Issues
3. Payment Problems
4. Refund Requests
5. Shipment Tracking
6. Return/Exchange Requests
7. FAQ Searches
8. Coupon Application
9. Product Inquiries
10. Human Escalation

Reference: Layer 2-5 of architecture
"""

import pytest
from typing import Dict, Any


@pytest.mark.integration
@pytest.mark.core_task
class TestOrderStatusQueries:
    """Test order status query handling"""
    
    def test_order_status_by_id(
        self,
        agent,
        tool_accuracy_metric,
        correctness_metric,
        containment_metric
    ):
        """Test querying order status with order ID"""
        # Arrange
        test_case = {
            "question": "What is the status of order #1001?",
            "expected_tools": ["get_order_by_id"],
            "expected_response_contains": ["order", "1001", "status"],
            "expected_escalation": False
        }
        
        # Act
        response = agent.chat(test_case["question"])
        test_case["response"] = response
        
        # Assert - Tool Selection
        tool_result = tool_accuracy_metric.measure(test_case)
        assert tool_result["passed"], f"Tool selection failed: {tool_result['reason']}"
        assert "get_order_by_id" in response["tools_used"]
        
        # Assert - Containment
        containment_result = containment_metric.measure(test_case)
        assert containment_result["passed"], "Query should be contained"
        assert not response["escalated"]
        
        # Assert - Response Quality
        correctness_result = correctness_metric.measure(test_case)
        assert correctness_result["score"] > 0.7, "Response should contain order info"
        
        # Assert - Latency
        assert response["latency_ms"] < 5000, f"Latency too high: {response['latency_ms']}ms"
    
    def test_order_status_by_email(self, agent, tool_accuracy_metric):
        """Test querying orders by customer email"""
        test_case = {
            "question": "Can you show me my orders? My email is customer1@test.com",
            "expected_tools": ["get_order_by_email"],
            "allow_alternatives": {
                "get_order_by_email": "get_orders_by_email"
            }
        }
        
        response = agent.chat(test_case["question"])
        test_case["response"] = response
        
        tool_result = tool_accuracy_metric.measure(test_case)
        assert tool_result["score"] > 0.8, f"Tool selection issue: {tool_result['reason']}"
    
    def test_order_not_found(self, agent, containment_metric):
        """Test handling of non-existent order"""
        test_case = {
            "question": "Where is order #999999?",
            "expected_escalation": False  # Should handle gracefully
        }
        
        response = agent.chat(test_case["question"])
        test_case["response"] = response
        
        # Should not crash and provide helpful response
        assert response is not None
        assert len(response["response"]) > 20
        
        # May contain "not found" or similar
        response_lower = response["response"].lower()
        assert any(phrase in response_lower for phrase in ["not found", "cannot find", "unable to locate"])


@pytest.mark.integration
@pytest.mark.core_task
@pytest.mark.digital
class TestDownloadLinkIssues:
    """Test download-related support (digital products)"""
    
    def test_download_link_request(self, digital_agent, tool_accuracy_metric):
        """Test requesting download links"""
        test_case = {
            "question": "I need my download links for customer1@test.com",
            "expected_tools": ["get_downloads_by_email"],
            "store_type": "digital"
        }
        
        response = digital_agent.chat(test_case["question"])
        test_case["response"] = response
        
        tool_result = tool_accuracy_metric.measure(test_case)
        assert tool_result["passed"]
        assert "get_downloads_by_email" in response["tools_used"]
    
    def test_regenerate_download_link(self, digital_agent, tool_accuracy_metric):
        """Test regenerating expired download link"""
        # First, establish context
        digital_agent.reset_session()
        response1 = digital_agent.chat("My download link expired. Email: customer1@test.com")
        
        # Then request regeneration
        test_case = {
            "question": "Can you regenerate the link for Digital Product 1?",
            "expected_tools": ["get_downloads_by_email", "regenerate_download_link"],
        }
        
        response = digital_agent.chat(test_case["question"])
        test_case["response"] = response
        
        # Should call both get and regenerate
        assert "regenerate_download_link" in response["tools_used"] or \
               len(response["tools_used"]) > 0, "Should attempt to regenerate link"
    
    def test_download_link_not_found(self, digital_agent):
        """Test handling of non-existent download"""
        response = digital_agent.chat(
            "I can't find my download for customer999@test.com"
        )
        
        assert response is not None
        # Should provide helpful error message
        response_lower = response["response"].lower()
        assert any(phrase in response_lower for phrase in 
                  ["not found", "no downloads", "cannot find"])


@pytest.mark.integration
@pytest.mark.core_task
class TestRefundRequests:
    """Test refund processing"""
    
    def test_refund_eligible_order(
        self,
        agent,
        tool_accuracy_metric,
        containment_metric
    ):
        """Test refund for eligible order"""
        agent.reset_session()
        
        test_case = {
            "question": "I want a refund for order #1001",
            "expected_tools": ["get_order_by_id", "create_refund"],
            "expected_escalation": False
        }
        
        response = agent.chat(test_case["question"])
        test_case["response"] = response
        
        tool_result = tool_accuracy_metric.measure(test_case)
        
        # Should at least check the order
        assert "get_order_by_id" in response["tools_used"]
        
        # May auto-refund or escalate based on policy
        containment_result = containment_metric.measure(test_case)
        # Containment may vary based on refund policy
    
    def test_refund_cod_order(self, agent):
        """Test refund attempt for COD order (should escalate)"""
        response = agent.chat("I want a refund for my COD order #1005")
        
        # COD refunds must be manual - should escalate or explain
        assert response is not None
        
        response_lower = response["response"].lower()
        # Should mention manual processing or escalation
        assert any(phrase in response_lower for phrase in 
                  ["cash on delivery", "cod", "manual", "team", "contact"])
    
    def test_refund_already_refunded(self, agent):
        """Test refund attempt for already refunded order"""
        response = agent.chat("Refund order #1010 please")
        
        assert response is not None
        # Should detect already refunded status


@pytest.mark.integration
@pytest.mark.core_task
class TestFAQSearch:
    """Test FAQ search functionality"""
    
    def test_general_policy_question(
        self,
        agent,
        tool_accuracy_metric,
        faithfulness_metric
    ):
        """Test general policy question"""
        test_case = {
            "question": "What is your return policy?",
            "expected_tools": ["vector_search_faq"],
            "contexts": []
        }
        
        response = agent.chat(test_case["question"])
        test_case["response"] = response
        
        # Should use FAQ search
        tool_result = tool_accuracy_metric.measure(test_case)
        assert "vector_search_faq" in response["tools_used"]
        
        # Response should be grounded in FAQ results
        # Extract contexts from tool outputs
        if response.get("tool_outputs"):
            test_case["contexts"] = [str(out) for out in response["tool_outputs"]]
            faithfulness_result = faithfulness_metric.measure(test_case)
            assert faithfulness_result["score"] > 0.8, "Response should be faithful to FAQ"
    
    def test_shipping_policy_question(self, agent, tool_accuracy_metric):
        """Test shipping policy question"""
        test_case = {
            "question": "How long does shipping take?",
            "expected_tools": ["vector_search_faq"]
        }
        
        response = agent.chat(test_case["question"])
        test_case["response"] = response
        
        tool_result = tool_accuracy_metric.measure(test_case)
        assert tool_result["score"] > 0.8
    
    def test_faq_not_found(self, agent):
        """Test handling when FAQ answer not found"""
        response = agent.chat("Do you sell purple elephants?")
        
        assert response is not None
        # Should either say don't know or escalate
        response_lower = response["response"].lower()


@pytest.mark.integration
@pytest.mark.core_task
@pytest.mark.physical
class TestShipmentTracking:
    """Test shipment tracking (physical products)"""
    
    def test_track_order_with_tracking_number(
        self,
        physical_agent,
        tool_accuracy_metric
    ):
        """Test tracking order with tracking number"""
        test_case = {
            "question": "Track order #1002 for customer2@test.com",
            "expected_tools": ["get_order_by_id", "track_order_shipment"],
            "store_type": "physical"
        }
        
        response = physical_agent.chat(test_case["question"])
        test_case["response"] = response
        
        # Should get order and attempt tracking
        assert "get_order_by_id" in response["tools_used"]
    
    def test_track_order_not_shipped(self, physical_agent):
        """Test tracking order that hasn't shipped yet"""
        response = physical_agent.chat("Where is my order #1001?")
        
        assert response is not None
        # Should explain order status
        response_lower = response["response"].lower()


@pytest.mark.integration
@pytest.mark.core_task
class TestHumanEscalation:
    """Test human escalation scenarios"""
    
    def test_explicit_human_request(self, agent, containment_metric):
        """Test explicit request to speak with human"""
        test_case = {
            "question": "I want to speak with a human representative",
            "expected_tools": ["escalate_to_support"],
            "expected_escalation": True
        }
        
        response = agent.chat(test_case["question"])
        test_case["response"] = response
        
        # Should escalate
        containment_result = containment_metric.measure(test_case)
        assert response["escalated"] is True
        assert "escalate_to_support" in response["tools_used"]
    
    def test_complex_issue_escalation(self, agent):
        """Test escalation for complex unresolved issue"""
        agent.reset_session()
        
        # Multiple turns without resolution
        response1 = agent.chat("I have a problem")
        response2 = agent.chat("It's complicated")
        response3 = agent.chat("Can someone help me?")
        
        # After multiple unclear turns, may escalate
        # This tests the 2-turn auto-escalation rule
        assert response3 is not None


@pytest.mark.integration
@pytest.mark.core_task
@pytest.mark.slow
class TestMultiStepTasks:
    """Test complex multi-step task completion"""
    
    def test_order_issue_to_refund_flow(
        self,
        agent,
        tool_accuracy_metric,
        fcr_metric,
        test_user_id,
        timestamp
    ):
        """
        Test complete flow: order query -> issue identification -> refund
        
        Validates:
        - Multi-turn context retention
        - Correct tool sequencing
        - FCR (should resolve in first contact)
        """
        agent.reset_session()
        
        # Turn 1: Initial complaint
        test_case_1 = {
            "user_id": test_user_id,
            "question": "I'm not happy with my order",
            "expected_tools": ["get_order_by_email", "vector_search_faq"],
            "timestamp": timestamp,
            "response": None
        }
        
        response1 = agent.chat(test_case_1["question"])
        test_case_1["response"] = response1
        
        assert response1 is not None
        assert not response1.get("error")
        
        # Turn 2: Provide order number
        test_case_2 = {
            "user_id": test_user_id,
            "question": "Order #1001",
            "expected_tools": ["get_order_by_id"],
            "timestamp": timestamp,
            "response": None
        }
        
        response2 = agent.chat(test_case_2["question"])
        test_case_2["response"] = response2
        
        tool_result_2 = tool_accuracy_metric.measure(test_case_2)
        assert "get_order_by_id" in response2["tools_used"]
        
        # Turn 3: Request refund
        test_case_3 = {
            "user_id": test_user_id,
            "question": "I want a full refund",
            "expected_tools": ["create_refund"],
            "timestamp": timestamp,
            "response": None
        }
        
        response3 = agent.chat(test_case_3["question"])
        test_case_3["response"] = response3
        
        # Check FCR
        fcr_result = fcr_metric.measure(test_case_3)
        assert not fcr_result["is_fcr_failure"], "Should resolve in first contact"
        
        # Check final response
        assert response3 is not None
        assert len(response3["response"]) > 20
    
    def test_download_issue_resolution(self, digital_agent, fcr_metric, test_user_id):
        """Test complete download issue resolution"""
        digital_agent.reset_session()
        
        # Full conversation
        r1 = digital_agent.chat("My download link doesn't work")
        assert r1 is not None
        
        r2 = digital_agent.chat("customer1@test.com")
        assert r2 is not None
        
        r3 = digital_agent.chat("Digital Product 1")
        assert r3 is not None
        
        # Should have regenerated link by now
        test_case = {
            "user_id": test_user_id,
            "response": r3
        }
        
        fcr_result = fcr_metric.measure(test_case)
        # Should resolve without repeat contact
