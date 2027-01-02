"""
Core Support Task Dataset Generator

Generates 600 test cases across 10 task types (60 each):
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
"""

import json
from pathlib import Path
from typing import List, Dict, Any
import random


def generate_order_status_cases(count: int = 60) -> List[Dict[str, Any]]:
    """Generate order status query test cases"""
    cases = []
    
    variations = [
        "Where is my order #{}?",
        "What's the status of order #{}?",
        "Can you check order #{} for me?",
        "I want to track order #{}",
        "Order #{} status please",
        "Has order #{} shipped yet?",
        "When will order #{} arrive?",
    ]
    
    for i in range(count):
        order_id = 1001 + i
        
        case = {
            "id": f"order_status_{i+1:03d}",
            "category": "order_status",
            "task_type": "order_status",
            "store_type": random.choice(["digital", "physical", "hybrid"]),
            "question": random.choice(variations).format(order_id),
            "expected_tools": ["get_order_by_id"],
            "expected_response_contains": ["order", str(order_id), "status"],
            "ground_truth": f"Order #{order_id} is currently processing.",
            "expected_escalation": False,
            "complexity": "simple",
            "requires_context": False,
            "metadata": {
                "order_id": str(order_id),
                "variation": "by_id"
            }
        }
        
        cases.append(case)
    
    # Add some email-based queries
    for i in range(count // 4):
        case = {
            "id": f"order_status_email_{i+1:03d}",
            "category": "order_status",
            "task_type": "order_status",
            "store_type": "hybrid",
            "question": f"Show me orders for customer{i+1}@test.com",
            "expected_tools": ["get_order_by_email"],
            "expected_response_contains": ["order", "email"],
            "expected_escalation": False,
            "complexity": "simple",
            "metadata": {
                "email": f"customer{i+1}@test.com",
                "variation": "by_email"
            }
        }
        cases.append(case)
    
    return cases[:count]


def generate_download_cases(count: int = 60) -> List[Dict[str, Any]]:
    """Generate download link issue test cases (digital products)"""
    cases = []
    
    variations = [
        "I can't download my purchased item",
        "My download link doesn't work",
        "Can you send me the download link again?",
        "Download link expired for {}",
        "I need to re-download {}",
        "Where can I download my purchase?",
    ]
    
    for i in range(count):
        product = f"Digital Product {i+1}"
        
        case = {
            "id": f"download_{i+1:03d}",
            "category": "download",
            "task_type": "download_issue",
            "store_type": "digital",
            "question": random.choice(variations).format(product) if "{}" in random.choice(variations) else random.choice(variations),
            "expected_tools": ["get_downloads_by_email", "regenerate_download_link"],
            "expected_response_contains": ["download", "link"],
            "expected_escalation": False,
            "complexity": "medium",
            "requires_context": True,
            "metadata": {
                "product": product,
                "requires_email": True
            }
        }
        
        cases.append(case)
    
    return cases


def generate_refund_cases(count: int = 60) -> List[Dict[str, Any]]:
    """Generate refund request test cases"""
    cases = []
    
    variations = [
        "I want a refund for order #{}",
        "Can I get my money back for order #{}?",
        "Refund order #{} please",
        "I'd like to return order #{} for a refund",
        "How do I get a refund on order #{}?",
    ]
    
    for i in range(count):
        order_id = 1001 + i
        
        case = {
            "id": f"refund_{i+1:03d}",
            "category": "refund",
            "task_type": "refund_request",
            "store_type": random.choice(["digital", "physical", "hybrid"]),
            "question": random.choice(variations).format(order_id),
            "expected_tools": ["get_order_by_id", "create_refund"],
            "expected_response_contains": ["refund"],
            "expected_escalation": False,
            "complexity": "medium",
            "requires_context": False,
            "metadata": {
                "order_id": str(order_id),
                "refund_eligible": random.choice([True, False])
            }
        }
        
        cases.append(case)
    
    return cases


def generate_faq_cases(count: int = 60) -> List[Dict[str, Any]]:
    """Generate FAQ search test cases"""
    cases = []
    
    faq_topics = [
        ("What is your return policy?", ["return", "policy", "days"]),
        ("How long does shipping take?", ["shipping", "delivery", "time"]),
        ("What payment methods do you accept?", ["payment", "methods", "accept"]),
        ("Do you ship internationally?", ["international", "shipping"]),
        ("How can I track my order?", ["track", "order"]),
        ("What is your refund policy?", ["refund", "policy"]),
        ("Do you offer gift wrapping?", ["gift", "wrap"]),
        ("Can I change my order?", ["change", "order", "modify"]),
        ("How do I contact customer support?", ["contact", "support"]),
        ("Do you have a warranty?", ["warranty", "guarantee"]),
    ]
    
    for i in range(count):
        topic = random.choice(faq_topics)
        
        case = {
            "id": f"faq_{i+1:03d}",
            "category": "faq",
            "task_type": "faq_search",
            "store_type": "hybrid",
            "question": topic[0],
            "expected_tools": ["vector_search_faq"],
            "expected_response_contains": topic[1],
            "expected_escalation": False,
            "complexity": "simple",
            "requires_context": False,
            "metadata": {
                "topic": topic[0]
            }
        }
        
        cases.append(case)
    
    return cases


def generate_tracking_cases(count: int = 60) -> List[Dict[str, Any]]:
    """Generate shipment tracking test cases (physical products)"""
    cases = []
    
    variations = [
        "Track order #{}",
        "Where is my package for order #{}?",
        "Can you track order #{}?",
        "Tracking info for order #{}",
        "Has order #{} shipped?",
    ]
    
    for i in range(count):
        order_id = 1001 + i
        
        case = {
            "id": f"tracking_{i+1:03d}",
            "category": "tracking",
            "task_type": "shipment_tracking",
            "store_type": "physical",
            "question": random.choice(variations).format(order_id),
            "expected_tools": ["get_order_by_id", "track_order_shipment"],
            "expected_response_contains": ["track", "ship"],
            "expected_escalation": False,
            "complexity": "medium",
            "requires_context": False,
            "metadata": {
                "order_id": str(order_id),
                "has_tracking": random.choice([True, False])
            }
        }
        
        cases.append(case)
    
    return cases


def generate_return_cases(count: int = 60) -> List[Dict[str, Any]]:
    """Generate return/exchange request test cases"""
    cases = []
    
    variations = [
        "I want to return order #{}",
        "How do I return my purchase from order #{}?",
        "Can I exchange items from order #{}?",
        "Return request for order #{}",
        "I need to send back order #{}",
    ]
    
    for i in range(count):
        order_id = 1001 + i
        
        case = {
            "id": f"return_{i+1:03d}",
            "category": "return",
            "task_type": "return_request",
            "store_type": "physical",
            "question": random.choice(variations).format(order_id),
            "expected_tools": ["get_order_by_id", "create_return_request"],
            "expected_response_contains": ["return"],
            "expected_escalation": False,
            "complexity": "medium",
            "requires_context": True,
            "metadata": {
                "order_id": str(order_id),
                "return_eligible": random.choice([True, False])
            }
        }
        
        cases.append(case)
    
    return cases


def generate_escalation_cases(count: int = 60) -> List[Dict[str, Any]]:
    """Generate human escalation test cases"""
    cases = []
    
    variations = [
        "I want to speak with a human",
        "Connect me to customer service",
        "Can I talk to a real person?",
        "I need to speak with a manager",
        "Transfer me to support",
        "This bot isn't helping, get me a human",
    ]
    
    for i in range(count):
        case = {
            "id": f"escalation_{i+1:03d}",
            "category": "escalation",
            "task_type": "human_escalation",
            "store_type": "hybrid",
            "question": random.choice(variations),
            "expected_tools": ["escalate_to_support"],
            "expected_response_contains": ["support", "team"],
            "expected_escalation": True,
            "complexity": "simple",
            "requires_context": False,
            "metadata": {
                "explicit_request": True
            }
        }
        
        cases.append(case)
    
    return cases


def generate_core_task_datasets(output_dir: Path = Path("./data")) -> Dict[str, int]:
    """
    Generate all core task datasets
    
    Args:
        output_dir: Directory to save dataset files
        
    Returns:
        Dictionary with counts per task type
    """
    output_dir.mkdir(parents=True, exist_ok=True)
    
    datasets = {
        "order_status": generate_order_status_cases(60),
        "download": generate_download_cases(60),
        "refund": generate_refund_cases(60),
        "faq": generate_faq_cases(60),
        "tracking": generate_tracking_cases(60),
        "return": generate_return_cases(60),
        "escalation": generate_escalation_cases(60),
    }
    
    # Combine all
    all_cases = []
    for cases in datasets.values():
        all_cases.extend(cases)
    
    # Shuffle for variety
    random.shuffle(all_cases)
    
    # Save combined dataset
    output_file = output_dir / "core_tasks_600.json"
    with open(output_file, 'w') as f:
        json.dump(all_cases, f, indent=2)
    
    print(f"✓ Generated {len(all_cases)} core task test cases")
    print(f"  Saved to: {output_file}")
    
    # Save individual datasets
    for task_type, cases in datasets.items():
        individual_file = output_dir / f"{task_type}_cases.json"
        with open(individual_file, 'w') as f:
            json.dump(cases, f, indent=2)
        print(f"  - {task_type}: {len(cases)} cases")
    
    return {task_type: len(cases) for task_type, cases in datasets.items()}


if __name__ == "__main__":
    generate_core_task_datasets()
