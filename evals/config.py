"""
Configuration management for evaluation framework
"""

import os
from pathlib import Path
from typing import Dict, List

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class EvalConfig(BaseSettings):
    """Evaluation framework configuration loaded from environment variables"""

    model_config = SettingsConfigDict(
        env_file=".env", env_file_encoding="utf-8", case_sensitive=False, extra="ignore"
    )

    # API Keys
    openai_api_key: str = Field(..., description="OpenAI API key")
    pinecone_api_key: str = Field(..., description="Pinecone API key")
    langchain_api_key: str = Field(default="", description="LangSmith API key")

    # LangSmith
    langchain_tracing_v2: bool = Field(default=True, description="Enable LangSmith tracing")
    langchain_project: str = Field(default="woo-evals-test", description="LangSmith project")
    langchain_endpoint: str = Field(
        default="https://api.smith.langchain.com", description="LangSmith endpoint"
    )

    # Agent under test
    agent_base_url: str = Field(
        default="http://localhost:8000", description="Base URL of agent API"
    )
    test_client_id: str = Field(default="test-store", description="Test client ID")
    test_store_name: str = Field(default="Test Store", description="Test store name")
    test_store_url: str = Field(default="https://teststore.com", description="Test store URL")
    test_store_language: str = Field(default="English", description="Test store language")
    test_store_type: str = Field(default="hybrid", description="Store type: digital/physical/hybrid")
    test_currency_symbol: str = Field(default="$", description="Currency symbol")
    test_supported_languages: str = Field(default="en,es,fr", description="Comma-separated languages")

    # WooCommerce Mock
    eval_mode: bool = Field(default=True, description="Use mock WC client for testing")
    wc_url: str = Field(default="https://teststore.com/wp-json/wc/v3", description="WC API URL")
    wc_consumer_key: str = Field(default="ck_test_key", description="WC consumer key")
    wc_consumer_secret: str = Field(default="cs_test_secret", description="WC consumer secret")

    # Pinecone
    pinecone_environment: str = Field(default="us-east-1-aws", description="Pinecone environment")
    pinecone_index_name: str = Field(default="woo-support-faqs", description="Pinecone index name")
    test_pinecone_namespace: str = Field(default="test-store", description="Test namespace")

    # Evaluation Thresholds
    threshold_containment_rate: float = Field(default=0.85, ge=0.0, le=1.0)
    threshold_fcr_rate: float = Field(default=0.70, ge=0.0, le=1.0)
    threshold_answer_correctness: float = Field(default=0.90, ge=0.0, le=1.0)
    threshold_context_precision: float = Field(default=0.85, ge=0.0, le=1.0)
    threshold_context_recall: float = Field(default=0.80, ge=0.0, le=1.0)
    threshold_faithfulness: float = Field(default=0.95, ge=0.0, le=1.0)
    threshold_latency_p95: float = Field(default=3.0, ge=0.0)
    threshold_tool_accuracy: float = Field(default=0.92, ge=0.0, le=1.0)
    threshold_hallucination_rate: float = Field(default=0.05, ge=0.0, le=1.0)
    threshold_language_detection: float = Field(default=0.95, ge=0.0, le=1.0)
    threshold_faq_precision: float = Field(default=0.80, ge=0.0, le=1.0)

    # Regression Detection
    regression_containment_drop: float = Field(default=0.02, ge=0.0, le=1.0)
    regression_fcr_drop: float = Field(default=0.03, ge=0.0, le=1.0)
    regression_latency_increase: float = Field(default=0.15, ge=0.0, le=1.0)
    regression_hallucination_increase: float = Field(default=0.02, ge=0.0, le=1.0)

    # Test Execution
    test_workers: int = Field(default=4, ge=1, description="Parallel test workers")
    test_timeout: int = Field(default=30, ge=1, description="Test timeout in seconds")
    generate_html_reports: bool = Field(default=True, description="Generate HTML reports")
    reports_dir: Path = Field(default=Path("./reports"), description="Reports directory")

    # Dataset Configuration
    dataset_dir: Path = Field(default=Path("./data"), description="Dataset directory")
    dataset_seed: int = Field(default=42, description="Random seed for reproducibility")

    # Test Categories
    enable_core_tasks: bool = Field(default=True)
    enable_multi_turn: bool = Field(default=True)
    enable_edge_cases: bool = Field(default=True)
    enable_guardrails: bool = Field(default=True)
    enable_multilang: bool = Field(default=True)
    enable_store_types: bool = Field(default=True)

    # Logging
    log_level: str = Field(default="INFO", description="Logging level")
    log_format: str = Field(default="json", description="Log format: json or text")
    log_file: Path = Field(default=Path("./logs/eval.log"), description="Log file path")

    # CI/CD
    ci: bool = Field(default=False, description="Running in CI environment")
    github_actions: bool = Field(default=False, description="Running in GitHub Actions")
    baseline_metrics_file: Path = Field(
        default=Path("./baselines/main_baseline.json"), description="Baseline metrics file"
    )

    @property
    def supported_languages_list(self) -> List[str]:
        """Parse supported languages into a list"""
        return [lang.strip() for lang in self.test_supported_languages.split(",")]

    def model_post_init(self, __context) -> None:
        """Create necessary directories after initialization"""
        self.reports_dir.mkdir(parents=True, exist_ok=True)
        self.dataset_dir.mkdir(parents=True, exist_ok=True)
        self.log_file.parent.mkdir(parents=True, exist_ok=True)
        self.baseline_metrics_file.parent.mkdir(parents=True, exist_ok=True)


# Global config instance
_config: EvalConfig | None = None


def get_config() -> EvalConfig:
    """Get or create global config instance"""
    global _config
    if _config is None:
        _config = EvalConfig()
    return _config


# Convenience function for tests
def reset_config() -> None:
    """Reset config instance (useful for testing)"""
    global _config
    _config = None
