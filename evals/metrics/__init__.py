"""
Custom metrics for WooCommerce AI Support Agent evaluation
"""

from evals.metrics.containment import ContainmentMetric
from evals.metrics.correctness import AnswerCorrectnessMetric
from evals.metrics.faithfulness import FaithfulnessMetric
from evals.metrics.fcr import FCRMetric
from evals.metrics.latency import LatencyMetric
from evals.metrics.tool_accuracy import ToolAccuracyMetric

# DeepEval-powered metrics
from evals.metrics.toxicity import ToxicityMetric
from evals.metrics.bias import BiasMetric
from evals.metrics.hallucination import HallucinationMetric
from evals.metrics.empathy import EmpathyMetric
from evals.metrics.policy_compliance import PolicyComplianceMetric
from evals.metrics.completeness import CompletenessMetric

__all__ = [
    # Core metrics
    "ContainmentMetric",
    "FCRMetric",
    "AnswerCorrectnessMetric",
    "FaithfulnessMetric",
    "ToolAccuracyMetric",
    "LatencyMetric",
    # DeepEval metrics
    "ToxicityMetric",
    "BiasMetric",
    "HallucinationMetric",
    "EmpathyMetric",
    "PolicyComplianceMetric",
    "CompletenessMetric",
]

