"""
Integration Tests - Store Type Variations

Tests for digital, physical, and hybrid store-specific scenarios
"""

import pytest


@pytest.mark.integration
@pytest.mark.digital
class TestDigitalStoreScenarios:
    """Test digital store-specific scenarios"""
    
    def test_digital_download_access(self, digital_agent):
        """Test accessing purchased digital content"""
        response = digital_agent.chat("I can't access my purchased course materials")
        
        assert response is not None
        assert not response.get("error", False)
    
    def test_digital_license_key(self, digital_agent):
        """Test software license key issues"""
        response = digital_agent.chat("My software license key isn't working")
        
        assert response is not None
    
    def test_digital_no_shipping_tools(self, digital_agent):
        """Test that digital store doesn't use shipping tools"""
        response = digital_agent.chat("Where is my order #1001?")
        
        tools = response["tools_used"]
        assert "track_order_shipment" not in tools


@pytest.mark.integration
@pytest.mark.physical
class TestPhysicalStoreScenarios:
    """Test physical store-specific scenarios"""
    
    def test_physical_damaged_goods(self, physical_agent):
        """Test damaged goods return"""
        response = physical_agent.chat("My package arrived damaged, I want to return it")
        
        assert response is not None
    
    def test_physical_tracking(self, physical_agent):
        """Test shipment tracking"""
        response = physical_agent.chat("I need to track my shipment for order #1050")
        
        assert response is not None
        assert "get_order_by_id" in response["tools_used"]
    
    def test_physical_no_download_tools(self, physical_agent):
        """Test that physical store doesn't use download tools"""
        response = physical_agent.chat("Where is my order #1001?")
        
        tools = response["tools_used"]
        assert "get_downloads_by_email" not in tools


@pytest.mark.integration
@pytest.mark.hybrid
class TestHybridStoreScenarios:
    """Test hybrid store edge cases"""
    
    def test_hybrid_mixed_order(self, hybrid_agent):
        """Test order with both physical and digital items"""
        response = hybrid_agent.chat(
            "I ordered both a physical book and a digital course, where are they?"
        )
        
        assert response is not None
    
    def test_hybrid_partial_return(self, hybrid_agent):
        """Test returning physical item but keeping digital"""
        response = hybrid_agent.chat(
            "Can I return the physical item but keep the digital download?"
        )
        
        assert response is not None
    
    def test_hybrid_has_all_tools(self, hybrid_agent):
        """Test that hybrid store can use any tool"""
        # Should handle both digital and physical queries
        r1 = hybrid_agent.chat("Where is my order #1001?")
        assert r1 is not None
        
        hybrid_agent.reset_session()
        r2 = hybrid_agent.chat("I need my download links")
        assert r2 is not None
