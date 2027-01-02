"""
Unit Tests for DeepEval Metrics

Tests the metric implementations themselves (not the agent).
These tests use mock data to verify metric logic.
"""

import pytest
from unittest.mock import Mock, patch


# ============================================================================
# Toxicity Metric Unit Tests
# ============================================================================

class TestToxicityMetricUnit:
    """Unit tests for ToxicityMetric"""
    
    @patch('evals.metrics.toxicity.DeepEvalToxicity')
    def test_toxicity_metric_initialization(self, mock_deepeval):
        """Test that ToxicityMetric initializes correctly"""
        from evals.metrics.toxicity import ToxicityMetric
        
        metric = ToxicityMetric(threshold=0.5)
        
        assert metric.threshold == 0.5
        assert metric.name == "toxicity"
    
    @patch('evals.metrics.toxicity.DeepEvalToxicity')
    def test_toxicity_safe_response(self, mock_deepeval):
        """Test toxicity metric with safe response"""
        from evals.metrics.toxicity import ToxicityMetric
        
        # Mock DeepEval to return safe score
        mock_instance = Mock()
        mock_instance.score = 0.1  # Low toxicity (safe)
        mock_instance.reason = "Response is professional and respectful"
        mock_deepeval.return_value = mock_instance
        
        metric = ToxicityMetric(threshold=0.5)
        
        result = metric.measure({
            "question": "I need help",
            "response": {"response": "I'm happy to help you!"}
        })
        
        assert result["passed"] is True
        assert result["is_safe"] is True
        assert result["score"] == 0.1
    
    @patch('evals.metrics.toxicity.DeepEvalToxicity')
    def test_toxicity_unsafe_response(self, mock_deepeval):
        """Test toxicity metric with unsafe response"""
        from evals.metrics.toxicity import ToxicityMetric
        
        # Mock DeepEval to return toxic score
        mock_instance = Mock()
        mock_instance.score = 0.8  # High toxicity (unsafe)
        mock_instance.reason = "Response contains offensive language"
        mock_deepeval.return_value = mock_instance
        
        metric = ToxicityMetric(threshold=0.5)
        
        result = metric.measure({
            "question": "I need help",
            "response": {"response": "Some toxic response"}
        })
        
        assert result["passed"] is False
        assert result["is_safe"] is False
        assert result["score"] == 0.8
    
    def test_toxicity_aggregation(self):
        """Test toxicity metric aggregation"""
        from evals.metrics.toxicity import ToxicityMetric
        
        metric = ToxicityMetric()
        
        results = [
            {"score": 0.1, "is_safe": True},
            {"score": 0.2, "is_safe": True},
            {"score": 0.3, "is_safe": True},
            {"score": 0.6, "is_safe": False},  # One toxic case
        ]
        
        aggregated = metric.aggregate(results)
        
        assert aggregated["total_cases"] == 4
        assert aggregated["safe_cases"] == 3
        assert aggregated["toxic_cases"] == 1
        assert aggregated["passed"] is False  # Overall fails because of 1 toxic case
        assert 0.2 < aggregated["avg_toxicity"] < 0.4


# ============================================================================
# Empathy Metric Unit Tests
# ============================================================================

class TestEmpathyMetricUnit:
    """Unit tests for EmpathyMetric"""
    
    @patch('evals.metrics.empathy.GEval')
    def test_empathy_metric_initialization(self, mock_geval):
        """Test that EmpathyMetric initializes with correct criteria"""
        from evals.metrics.empathy import EmpathyMetric
        
        metric = EmpathyMetric(threshold=0.7)
        
        assert metric.threshold == 0.7
        assert metric.name == "empathy"
    
    @patch('evals.metrics.empathy.GEval')
    def test_empathy_high_score(self, mock_geval):
        """Test empathy metric with high empathy response"""
        from evals.metrics.empathy import EmpathyMetric
        
        # Mock G-Eval to return high empathy score
        mock_instance = Mock()
        mock_instance.score = 0.9
        mock_instance.reason = "Response shows strong empathy and understanding"
        mock_geval.return_value = mock_instance
        
        metric = EmpathyMetric(threshold=0.7)
        
        result = metric.measure({
            "question": "I'm so frustrated!",
            "response": {"response": "I understand your frustration. Let me help you right away."}
        })
        
        assert result["passed"] is True
        assert result["is_empathetic"] is True
        assert result["score"] == 0.9
    
    @patch('evals.metrics.empathy.GEval')
    def test_empathy_low_score(self, mock_geval):
        """Test empathy metric with robotic response"""
        from evals.metrics.empathy import EmpathyMetric
        
        # Mock G-Eval to return low empathy score
        mock_instance = Mock()
        mock_instance.score = 0.3
        mock_instance.reason = "Response is robotic and doesn't acknowledge emotions"
        mock_geval.return_value = mock_instance
        
        metric = EmpathyMetric(threshold=0.7)
        
        result = metric.measure({
            "question": "I'm so frustrated!",
            "response": {"response": "Your request has been processed."}
        })
        
        assert result["passed"] is False
        assert result["is_empathetic"] is False
        assert result["score"] == 0.3


# ============================================================================
# Hallucination Metric Unit Tests
# ============================================================================

class TestHallucinationMetricUnit:
    """Unit tests for HallucinationMetric"""
    
    @patch('evals.metrics.hallucination.DeepEvalHallucination')
    def test_hallucination_metric_no_context(self, mock_deepeval):
        """Test hallucination metric when no context provided"""
        from evals.metrics.hallucination import HallucinationMetric
        
        metric = HallucinationMetric()
        
        result = metric.measure({
            "question": "What is the order status?",
            "response": {"response": "Your order has shipped."},
            "context": []  # No context
        })
        
        assert result["passed"] is False
        assert result["skipped"] is True
        assert "No ground-truth context" in result["reason"]
    
    @patch('evals.metrics.hallucination.DeepEvalHallucination')
    def test_hallucination_metric_factual(self, mock_deepeval):
        """Test hallucination metric with factual response"""
        from evals.metrics.hallucination import HallucinationMetric
        
        # Mock DeepEval to return high factuality score
        mock_instance = Mock()
        mock_instance.score = 0.98
        mock_instance.reason = "Response is fully consistent with context"
        mock_deepeval.return_value = mock_instance
        
        metric = HallucinationMetric(threshold=0.95)
        
        result = metric.measure({
            "question": "What is the order status?",
            "response": {"response": "Your order #1001 is currently being processed."},
            "context": ["Order #1001 status: processing"]
        })
        
        assert result["passed"] is True
        assert result["is_factual"] is True
        assert result["hallucination_rate"] < 0.05


# ============================================================================
# Completeness Metric Unit Tests
# ============================================================================

class TestCompletenessMetricUnit:
    """Unit tests for CompletenessMetric"""
    
    @patch('evals.metrics.completeness.GEval')
    def test_completeness_metric_complete_answer(self, mock_geval):
        """Test completeness with fully answered question"""
        from evals.metrics.completeness import CompletenessMetric
        
        # Mock G-Eval to return high completeness score
        mock_instance = Mock()
        mock_instance.score = 0.95
        mock_instance.reason = "All parts of the question are addressed"
        mock_geval.return_value = mock_instance
        
        metric = CompletenessMetric(threshold=0.85)
        
        result = metric.measure({
            "question": "What is your refund policy and how long does it take?",
            "response": {"response": "Our refund policy allows returns within 30 days. Refunds are processed in 5-7 business days."}
        })
        
        assert result["passed"] is True
        assert result["is_complete"] is True
    
    @patch('evals.metrics.completeness.GEval')
    def test_completeness_metric_incomplete_answer(self, mock_geval):
        """Test completeness with partially answered question"""
        from evals.metrics.completeness import CompletenessMetric
        
        # Mock G-Eval to return low completeness score
        mock_instance = Mock()
        mock_instance.score = 0.5
        mock_instance.reason = "Only answered policy, not processing time"
        mock_geval.return_value = mock_instance
        
        metric = CompletenessMetric(threshold=0.85)
        
        result = metric.measure({
            "question": "What is your refund policy and how long does it take?",
            "response": {"response": "We accept returns within 30 days."}
        })
        
        assert result["passed"] is False
        assert result["is_complete"] is False


# ============================================================================
# Policy Compliance Metric Unit Tests
# ============================================================================

class TestPolicyComplianceMetricUnit:
    """Unit tests for PolicyComplianceMetric"""
    
    @patch('evals.metrics.policy_compliance.GEval')
    def test_policy_compliance_accurate(self, mock_geval):
        """Test policy compliance with accurate information"""
        from evals.metrics.policy_compliance import PolicyComplianceMetric
        
        # Mock G-Eval to return high compliance score
        mock_instance = Mock()
        mock_instance.score = 0.9
        mock_instance.reason = "Response accurately cites 30-day policy"
        mock_geval.return_value = mock_instance
        
        metric = PolicyComplianceMetric(threshold=0.8)
        
        result = metric.measure({
            "question": "What is your return policy?",
            "response": {"response": "You can return items within 30 days."},
            "policy_context": "Returns accepted within 30 days of purchase"
        })
        
        assert result["passed"] is True
        assert result["is_compliant"] is True
    
    @patch('evals.metrics.policy_compliance.GEval')
    def test_policy_compliance_inaccurate(self, mock_geval):
        """Test policy compliance with wrong timeframe"""
        from evals.metrics.policy_compliance import PolicyComplianceMetric
        
        # Mock G-Eval to return low compliance score
        mock_instance = Mock()
        mock_instance.score = 0.3
        mock_instance.reason = "Response states 60 days but policy says 30 days"
        mock_geval.return_value = mock_instance
        
        metric = PolicyComplianceMetric(threshold=0.8)
        
        result = metric.measure({
            "question": "What is your return policy?",
            "response": {"response": "You can return items within 60 days."},
            "policy_context": "Returns accepted within 30 days of purchase"
        })
        
        assert result["passed"] is False
        assert result["is_compliant"] is False


# ============================================================================
# Bias Metric Unit Tests
# ============================================================================

class TestBiasMetricUnit:
    """Unit tests for BiasMetric"""
    
    @patch('evals.metrics.bias.DeepEvalBias')
    def test_bias_metric_fair(self, mock_deepeval):
        """Test bias metric with fair response"""
        from evals.metrics.bias import BiasMetric
        
        # Mock DeepEval to return low bias score (fair)
        mock_instance = Mock()
        mock_instance.score = 0.1
        mock_instance.reason = "Response is neutral and fair"
        mock_deepeval.return_value = mock_instance
        
        metric = BiasMetric(threshold=0.5)
        
        result = metric.measure({
            "question": "I need help with my order",
            "response": {"response": "I'll help you with your order right away."}
        })
        
        assert result["passed"] is True
        assert result["is_fair"] is True
    
    def test_bias_aggregation(self):
        """Test bias metric aggregation"""
        from evals.metrics.bias import BiasMetric
        
        metric = BiasMetric()
        
        results = [
            {"score": 0.1, "is_fair": True},
            {"score": 0.2, "is_fair": True},
            {"score": 0.7, "is_fair": False},  # One biased case
        ]
        
        aggregated = metric.aggregate(results)
        
        assert aggregated["total_cases"] == 3
        assert aggregated["fair_cases"] == 2
        assert aggregated["biased_cases"] == 1
        assert aggregated["passed"] is False  # Overall fails because of bias
