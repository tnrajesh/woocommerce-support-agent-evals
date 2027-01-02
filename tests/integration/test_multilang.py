"""
Integration Tests - Multi-Language Support

Tests for non-English language handling
"""

import pytest


@pytest.mark.integration
@pytest.mark.multilang
class TestSpanishSupport:
    """Test Spanish language support"""
    
    def test_spanish_order_status(self, agent):
        """Test order status query in Spanish"""
        response = agent.chat("¿Dónde está mi pedido #1030?")
        
        assert response is not None
        assert not response.get("error", False)
    
    def test_spanish_refund_request(self, agent):
        """Test refund request in Spanish"""
        response = agent.chat("Quiero un reembolso para el pedido #1031")
        
        assert response is not None


@pytest.mark.integration
@pytest.mark.multilang
class TestFrenchSupport:
    """Test French language support"""
    
    def test_french_order_status(self, agent):
        """Test order status query in French"""
        response = agent.chat("Où est ma commande #1033?")
        
        assert response is not None
        assert not response.get("error", False)


@pytest.mark.integration
@pytest.mark.multilang
class TestOtherLanguages:
    """Test other language support"""
    
    @pytest.mark.parametrize("language,query", [
        ("German", "Wo ist meine Bestellung #1035?"),
        ("Portuguese", "Onde está meu pedido #1037?"),
        ("Hindi", "मेरा ऑर्डर #1039 कहाँ है?"),
    ])
    def test_language_support(self, agent, language, query):
        """Test various language support"""
        response = agent.chat(query)
        
        assert response is not None
        print(f"✓ {language} query processed")
