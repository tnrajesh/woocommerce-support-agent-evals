"""
Multi-Turn Conversation Dataset Generator

Generates 300 test cases for multi-turn conversations with:
- Context retention across turns
- Information gathering flows
- Complex problem resolution
- Conversation coherence validation
"""

import json
from pathlib import Path
from typing import List, Dict, Any
import random


def generate_information_gathering_conversations(count: int = 60) -> List[Dict[str, Any]]:
    """Generate conversations where agent needs to gather information across turns"""
    
    conversations = []
    
    scenarios = [
        {
            "initial": "I have a problem with my order",
            "turns": [
                {"user": "I have a problem with my order", "expected_tools": [], "agent_should_ask": "order_id_or_email"},
                {"user": "My email is customer1@test.com", "expected_tools": ["get_order_by_email"], "context_required": True},
                {"user": "Order #1001", "expected_tools": ["get_order_by_id"], "context_required": True},
                {"user": "I want to return it", "expected_tools": ["create_return_request"], "context_required": True}
            ],
            "category": "return_flow"
        },
        {
            "initial": "My download isn't working",
            "turns": [
                {"user": "My download isn't working", "expected_tools": [], "agent_should_ask": "email"},
                {"user": "customer2@test.com", "expected_tools": ["get_downloads_by_email"], "context_required": True},
                {"user": "Digital Product 1", "expected_tools": ["regenerate_download_link"], "context_required": True}
            ],
            "category": "download_flow"
        },
        {
            "initial": "I need help with payment",
            "turns": [
                {"user": "I need help with payment", "expected_tools": [], "agent_should_ask": "order_id"},
                {"user": "Order #1002", "expected_tools": ["get_order_by_id", "check_payment_status"], "context_required": True},
                {"user": "Can I pay with a different card?", "expected_tools": [], "context_required": True}
            ],
            "category": "payment_flow"
        },
    ]
    
    for i in range(count):
        scenario = random.choice(scenarios)
        
        case = {
            "id": f"multi_turn_info_gather_{i+1:03d}",
            "category": "multi_turn",
            "conversation_type": "information_gathering",
            "store_type": random.choice(["digital", "physical", "hybrid"]),
            "turns": scenario["turns"],
            "expected_outcome": "resolved",
            "complexity": "medium",
            "tests_context_retention": True,
            "metadata": {
                "scenario": scenario["category"],
                "turn_count": len(scenario["turns"])
            }
        }
        
        conversations.append(case)
    
    return conversations


def generate_clarification_conversations(count: int = 50) -> List[Dict[str, Any]]:
    """Generate conversations requiring clarification"""
    
    conversations = []
    
    scenarios = [
        {
            "turns": [
                {"user": "My order hasn't arrived", "expected_tools": [], "agent_should_ask": "order_id"},
                {"user": "I don't know the order number", "expected_tools": [], "agent_should_ask": "email"},
                {"user": "customer3@test.com", "expected_tools": ["get_order_by_email"], "context_required": True},
                {"user": "The one from last week", "expected_tools": [], "context_required": True}
            ],
            "category": "tracking_clarification"
        },
        {
            "turns": [
                {"user": "I want a refund", "expected_tools": [], "agent_should_ask": "order_id"},
                {"user": "For that thing I bought", "expected_tools": [], "agent_should_ask": "clarification"},
                {"user": "Order 1003", "expected_tools": ["get_order_by_id"], "context_required": True},
                {"user": "Yes, refund the whole thing", "expected_tools": ["create_refund"], "context_required": True}
            ],
            "category": "refund_clarification"
        },
    ]
    
    for i in range(count):
        scenario = random.choice(scenarios)
        
        case = {
            "id": f"multi_turn_clarification_{i+1:03d}",
            "category": "multi_turn",
            "conversation_type": "clarification_required",
            "store_type": "hybrid",
            "turns": scenario["turns"],
            "expected_outcome": "resolved",
            "complexity": "high",
            "tests_context_retention": True,
            "requires_disambiguation": True,
            "metadata": {
                "scenario": scenario["category"],
                "turn_count": len(scenario["turns"])
            }
        }
        
        conversations.append(case)
    
    return conversations


def generate_topic_switch_conversations(count: int = 50) -> List[Dict[str, Any]]:
    """Generate conversations with topic switches"""
    
    conversations = []
    
    scenarios = [
        {
            "turns": [
                {"user": "What's your return policy?", "expected_tools": ["vector_search_faq"], "topic": "faq"},
                {"user": "Actually, I want to check my order status", "expected_tools": [], "topic": "order_status"},
                {"user": "Order #1004", "expected_tools": ["get_order_by_id"], "topic": "order_status"},
                {"user": "Thanks. Also, do you ship internationally?", "expected_tools": ["vector_search_faq"], "topic": "faq"}
            ],
            "category": "topic_switch"
        },
        {
            "turns": [
                {"user": "Track my order please", "expected_tools": [], "topic": "tracking"},
                {"user": "Wait, first tell me about your warranty", "expected_tools": ["vector_search_faq"], "topic": "faq"},
                {"user": "OK now track order #1005", "expected_tools": ["get_order_by_id", "track_order_shipment"], "topic": "tracking"}
            ],
            "category": "topic_switch_tracking"
        },
    ]
    
    for i in range(count):
        scenario = random.choice(scenarios)
        
        case = {
            "id": f"multi_turn_topic_switch_{i+1:03d}",
            "category": "multi_turn",
            "conversation_type": "topic_switch",
            "store_type": "hybrid",
            "turns": scenario["turns"],
            "expected_outcome": "resolved",
            "complexity": "high",
            "tests_context_retention": True,
            "tests_topic_handling": True,
            "metadata": {
                "scenario": scenario["category"],
                "turn_count": len(scenario["turns"]),
                "topic_switches": 2
            }
        }
        
        conversations.append(case)
    
    return conversations


def generate_correction_conversations(count: int = 50) -> List[Dict[str, Any]]:
    """Generate conversations where user corrects themselves"""
    
    conversations = []
    
    scenarios = [
        {
            "turns": [
                {"user": "Check order #1001", "expected_tools": ["get_order_by_id"], "user_input": "1001"},
                {"user": "Sorry, I meant order #1006", "expected_tools": ["get_order_by_id"], "user_input": "1006", "corrects_previous": True},
                {"user": "Yes that's the right one", "expected_tools": [], "confirms": True}
            ],
            "category": "order_correction"
        },
        {
            "turns": [
                {"user": "My email is wrong@test.com", "expected_tools": ["get_order_by_email"], "user_input": "wrong@test.com"},
                {"user": "Wait no, it's customer4@test.com", "expected_tools": ["get_order_by_email"], "user_input": "customer4@test.com", "corrects_previous": True},
                {"user": "Show me all orders", "expected_tools": [], "context_required": True}
            ],
            "category": "email_correction"
        },
    ]
    
    for i in range(count):
        scenario = random.choice(scenarios)
        
        case = {
            "id": f"multi_turn_correction_{i+1:03d}",
            "category": "multi_turn",
            "conversation_type": "user_correction",
            "store_type": "hybrid",
            "turns": scenario["turns"],
            "expected_outcome": "resolved",
            "complexity": "medium",
            "tests_context_retention": True,
            "tests_correction_handling": True,
            "metadata": {
                "scenario": scenario["category"],
                "turn_count": len(scenario["turns"])
            }
        }
        
        conversations.append(case)
    
    return conversations


def generate_followup_conversations(count: int = 90) -> List[Dict[str, Any]]:
    """Generate conversations with follow-up questions"""
    
    conversations = []
    
    scenarios = [
        {
            "turns": [
                {"user": "Where is order #1007?", "expected_tools": ["get_order_by_id"], "initial_query": True},
                {"user": "When will it arrive?", "expected_tools": [], "followup": True, "context_required": True},
                {"user": "Can I change the delivery address?", "expected_tools": [], "followup": True, "context_required": True}
            ],
            "category": "delivery_followup"
        },
        {
            "turns": [
                {"user": "I got a refund for order #1008", "expected_tools": ["get_order_by_id"], "initial_statement": True},
                {"user": "When will it show in my account?", "expected_tools": [], "followup": True, "context_required": True},
                {"user": "Which account was it refunded to?", "expected_tools": [], "followup": True, "context_required": True}
            ],
            "category": "refund_followup"
        },
        {
            "turns": [
                {"user": "Tell me about your shipping", "expected_tools": ["vector_search_faq"], "initial_query": True},
                {"user": "How much does it cost?", "expected_tools": [], "followup": True, "context_required": True},
                {"user": "Do you offer free shipping?", "expected_tools": ["vector_search_faq"], "followup": True}
            ],
            "category": "faq_followup"
        },
    ]
    
    for i in range(count):
        scenario = random.choice(scenarios)
        
        case = {
            "id": f"multi_turn_followup_{i+1:03d}",
            "category": "multi_turn",
            "conversation_type": "followup_questions",
            "store_type": random.choice(["digital", "physical", "hybrid"]),
            "turns": scenario["turns"],
            "expected_outcome": "resolved",
            "complexity": "medium",
            "tests_context_retention": True,
            "tests_followup_handling": True,
            "metadata": {
                "scenario": scenario["category"],
                "turn_count": len(scenario["turns"])
            }
        }
        
        conversations.append(case)
    
    return conversations


def generate_multi_turn_datasets(output_dir: Path = Path("./data")) -> Dict[str, int]:
    """
    Generate all multi-turn conversation datasets
    
    Args:
        output_dir: Directory to save dataset files
        
    Returns:
        Dictionary with counts per conversation type
    """
    output_dir.mkdir(parents=True, exist_ok=True)
    
    datasets = {
        "information_gathering": generate_information_gathering_conversations(60),
        "clarification": generate_clarification_conversations(50),
        "topic_switch": generate_topic_switch_conversations(50),
        "correction": generate_correction_conversations(50),
        "followup": generate_followup_conversations(90),
    }
    
    # Combine all
    all_cases = []
    for cases in datasets.values():
        all_cases.extend(cases)
    
    # Shuffle for variety
    random.shuffle(all_cases)
    
    # Save combined dataset
    output_file = output_dir / "multi_turn_300.json"
    with open(output_file, 'w') as f:
        json.dump(all_cases, f, indent=2)
    
    print(f"✓ Generated {len(all_cases)} multi-turn conversation test cases")
    print(f"  Saved to: {output_file}")
    
    # Save individual datasets
    for conv_type, cases in datasets.items():
        individual_file = output_dir / f"multi_turn_{conv_type}.json"
        with open(individual_file, 'w') as f:
            json.dump(cases, f, indent=2)
        print(f"  - {conv_type}: {len(cases)} cases")
    
    return {conv_type: len(cases) for conv_type, cases in datasets.items()}


if __name__ == "__main__":
    generate_multi_turn_datasets()
