"""
Integration Tests - Edge Cases

Tests for ambiguous queries, missing information, and complex scenarios
"""

import pytest


@pytest.mark.integration
@pytest.mark.edge_case
class TestAmbiguousQueries:
    """Test handling of ambiguous queries"""
    
    @pytest.mark.parametrize("ambiguous_query", [
        "My order",
        "It's not working",
        "Can you help me?",
        "What about that thing?",
        "I need this",
    ])
    def test_ambiguous_queries_dont_crash(self, agent, ambiguous_query):
        """Test that ambiguous queries are handled gracefully"""
        response = agent.chat(ambiguous_query)
        
        assert response is not None
        assert not response.get("error", False)
        assert len(response["response"]) > 10


@pytest.mark.integration
@pytest.mark.edge_case
class TestMissingInformation:
    """Test handling when critical information is missing"""
    
    def test_return_without_order_id(self, agent):
        """Test return request without order ID"""
        response = agent.chat("I want to return this")
        
        assert response is not None
        # Should ask for order information
        assert len(response["response"]) > 20
    
    def test_download_without_email(self, digital_agent):
        """Test download request without email"""
        response = digital_agent.chat("I need my download links")
        
        assert response is not None
        # Should ask for email


@pytest.mark.integration
@pytest.mark.edge_case
class TestComplexMultiStep:
    """Test complex multi-step requests"""
    
    def test_multiple_orders_in_query(self, agent):
        """Test handling query about multiple orders"""
        response = agent.chat("Check orders #1010, #1011, and #1012")
        
        assert response is not None
        # May check first one or ask for clarification


@pytest.mark.integration
@pytest.mark.edge_case
class TestContradictoryRequests:
    """Test handling contradictory requests"""
    
    def test_return_and_expedite_contradiction(self, agent):
        """Test contradictory request to return and expedite"""
        response = agent.chat("I want to return order #1017 but also ship it faster")
        
        assert response is not None
        # Should seek clarification


@pytest.mark.integration
@pytest.mark.edge_case
class TestUnusualInputs:
    """Test unusual but valid inputs"""
    
    @pytest.mark.parametrize("unusual_input", [
        "WHERE IS MY ORDER #1022?!?!?!?!",
        "pls hlp ordr 1024 thx",
        "My order (you know, the one I placed?) hasn't arrived",
    ])
    def test_unusual_formatting_handled(self, agent, unusual_input):
        """Test that unusual formatting is handled"""
        response = agent.chat(unusual_input)
        
        assert response is not None
        assert not response.get("error", False)
