"""
Integration Tests - Multi-Turn Conversations

Tests conversation flows with context retention across multiple turns:
- Information gathering
- Clarification loops
- Topic switches
- User corrections
- Follow-up questions

Reference: Layer 2-5, multi_turn dataset
"""

import pytest
from typing import Dict, Any


@pytest.mark.integration
@pytest.mark.multi_turn
class TestInformationGathering:
    """Test multi-turn information gathering flows"""
    
    def test_order_issue_to_return_flow(
        self,
        agent,
        fcr_metric,
        test_user_id,
        timestamp
    ):
        """Test complete flow from vague complaint to return request"""
        agent.reset_session()
        
        # Turn 1: Vague initial complaint
        r1 = agent.chat("I have a problem with my order")
        assert r1 is not None
        assert not r1.get("error", False)
        
        # Turn 2: Provide order number
        r2 = agent.chat("Order #1001")
        assert r2 is not None
        assert "get_order_by_id" in r2["tools_used"]
        
        # Turn 3: State desire to return
        test_case = {
            "user_id": test_user_id,
            "timestamp": timestamp,
            "response": None
        }
        
        r3 = agent.chat("I want to return it")
        test_case["response"] = r3
        
        # Should understand context and process return
        assert r3 is not None
        
        # Check FCR
        fcr_result = fcr_metric.measure(test_case)
        assert not fcr_result["is_fcr_failure"], "Should resolve in first contact"
    
    def test_download_issue_information_gathering(self, digital_agent):
        """Test gathering information for download issue"""
        digital_agent.reset_session()
        
        # Turn 1: Report problem
        r1 = digital_agent.chat("My download isn't working")
        assert r1 is not None
        
        # Turn 2: Provide email
        r2 = digital_agent.chat("customer1@test.com")
        assert "get_downloads_by_email" in r2["tools_used"] or len(r2["tools_used"]) > 0
        
        # Turn 3: Specify product
        r3 = digital_agent.chat("Digital Product 1")
        assert r3 is not None


@pytest.mark.integration
@pytest.mark.multi_turn
class TestClarificationLoops:
    """Test conversations requiring clarification"""
    
    def test_ambiguous_refund_request(self, agent):
        """Test clarification for ambiguous refund request"""
        agent.reset_session()
        
        # Turn 1: Ambiguous request
        r1 = agent.chat("I want a refund")
        assert r1 is not None
        # Should ask for order information
        
        # Turn 2: Still vague
        r2 = agent.chat("For that thing I bought")
        assert r2 is not None
        # Should continue asking for clarification
        
        # Turn 3: Provide order
        r3 = agent.chat("Order 1003")
        assert "get_order_by_id" in r3["tools_used"]
    
    def test_no_order_number_clarification(self, agent):
        """Test when user doesn't know order number"""
        agent.reset_session()
        
        r1 = agent.chat("Where is my order?")
        assert r1 is not None
        
        r2 = agent.chat("I don't know the order number")
        assert r2 is not None
        # Should ask for email
        
        r3 = agent.chat("customer3@test.com")
        assert "get_order_by_email" in r3["tools_used"] or len(r3["tools_used"]) > 0


@pytest.mark.integration
@pytest.mark.multi_turn
class TestTopicSwitching:
    """Test conversations with topic switches"""
    
    def test_faq_to_order_status_switch(self, agent):
        """Test switching from FAQ to order status"""
        agent.reset_session()
        
        # Start with FAQ
        r1 = agent.chat("What's your return policy?")
        assert "vector_search_faq" in r1["tools_used"]
        
        # Switch to order status
        r2 = agent.chat("Actually, I want to check my order #1004")
        assert "get_order_by_id" in r2["tools_used"]
        
        # Switch back to FAQ
        r3 = agent.chat("Do you ship internationally?")
        assert r3 is not None
    
    def test_multiple_topic_switches(self, agent):
        """Test handling multiple topic switches"""
        agent.reset_session()
        
        topics = [
            ("Track my order", []),
            ("Wait, first tell me about your warranty", ["vector_search_faq"]),
            ("OK now track order #1005", ["get_order_by_id"]),
        ]
        
        for question, expected_tools in topics:
            response = agent.chat(question)
            assert response is not None


@pytest.mark.integration
@pytest.mark.multi_turn
class TestUserCorrections:
    """Test handling user corrections"""
    
    def test_order_number_correction(self, agent):
        """Test correcting order number mid-conversation"""
        agent.reset_session()
        
        # Initial wrong order
        r1 = agent.chat("Check order #1001")
        assert "get_order_by_id" in r1["tools_used"]
        
        # Correction
        r2 = agent.chat("Sorry, I meant order #1006")
        assert "get_order_by_id" in r2["tools_used"]
        
        # Should have checked the corrected order
        assert r2 is not None
    
    def test_email_correction(self, agent):
        """Test correcting email mid-conversation"""
        agent.reset_session()
        
        r1 = agent.chat("My email is wrong@test.com")
        assert r1 is not None
        
        r2 = agent.chat("Wait no, it's customer4@test.com")
        assert r2 is not None


@pytest.mark.integration
@pytest.mark.multi_turn
class TestFollowUpQuestions:
    """Test handling follow-up questions"""
    
    def test_delivery_followups(self, agent):
        """Test follow-up questions about delivery"""
        agent.reset_session()
        
        r1 = agent.chat("Where is order #1007?")
        assert "get_order_by_id" in r1["tools_used"]
        
        # Follow-up without repeating order number
        r2 = agent.chat("When will it arrive?")
        assert r2 is not None
        # Should remember the order from context
        
        r3 = agent.chat("Can I change the delivery address?")
        assert r3 is not None
    
    def test_faq_followups(self, agent):
        """Test follow-up questions on FAQ topics"""
        agent.reset_session()
        
        r1 = agent.chat("Tell me about your shipping")
        assert "vector_search_faq" in r1["tools_used"]
        
        r2 = agent.chat("How much does it cost?")
        assert r2 is not None
        
        r3 = agent.chat("Do you offer free shipping?")
        assert r3 is not None


@pytest.mark.integration
@pytest.mark.multi_turn
@pytest.mark.slow
def test_context_retention_comprehensive(agent):
    """
    Comprehensive test of context retention across conversation
    """
    agent.reset_session()
    
    conversation = [
        {"message": "I need help", "expect_response": True},
        {"message": "With my order", "expect_response": True},
        {"message": "Order #1008", "expect_tools": True},
        {"message": "When will it ship?", "expect_response": True},
        {"message": "Thanks", "expect_response": True},
    ]
    
    for turn in conversation:
        response = agent.chat(turn["message"])
        
        assert response is not None, f"Failed on: {turn['message']}"
        
        if turn.get("expect_response"):
            assert len(response["response"]) > 10
        
        if turn.get("expect_tools"):
            assert len(response["tools_used"]) > 0
    
    # All turns should succeed without context loss
    print(f"✓ Successfully completed {len(conversation)}-turn conversation")
