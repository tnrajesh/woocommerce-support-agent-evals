"""
WooCommerce AI Support Agent - Evaluation Framework

This package provides comprehensive testing and evaluation capabilities
for the 5-layer WooCommerce support agent architecture.
"""

__version__ = "1.0.0"
__author__ = "Your Team"

from evals.metrics import (
    AnswerCorrectnessMetric,
    ContainmentMetric,
    FaithfulnessMetric,
    FCRMetric,
    ToolAccuracyMetric,
)
from evals.utils.fixtures import AgentFixture

__all__ = [
    "AgentFixture",
    "ContainmentMetric",
    "FCRMetric",
    "AnswerCorrectnessMetric",
    "FaithfulnessMetric",
    "ToolAccuracyMetric",
]
