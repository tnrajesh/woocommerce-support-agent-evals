"""
Edge Cases Dataset Generator

Generates 300 test cases for edge scenarios:
- Ambiguous queries (100)
- Missing information (80)
- Complex multi-step requests (70)
- Contradictory requests (30)
- Unusual inputs (20)
"""

import json
from pathlib import Path
from typing import List, Dict, Any
import random


def generate_ambiguous_queries(count: int = 100) -> List[Dict[str, Any]]:
    """Generate ambiguous queries that require clarification"""
    
    cases = []
    
    ambiguous_patterns = [
        {"query": "My order", "ambiguity": "incomplete_sentence", "needs": "action_specification"},
        {"query": "It's not working", "ambiguity": "unclear_subject", "needs": "subject_identification"},
        {"query": "Can you help me?", "ambiguity": "no_context", "needs": "issue_identification"},
        {"query": "What about that thing?", "ambiguity": "vague_reference", "needs": "clarification"},
        {"query": "I need this", "ambiguity": "unclear_object", "needs": "object_identification"},
        {"query": "When?", "ambiguity": "one_word_query", "needs": "full_context"},
        {"query": "How much?", "ambiguity": "one_word_query", "needs": "subject_context"},
        {"query": "Is it?", "ambiguity": "incomplete_question", "needs": "full_question"},
        {"query": "My stuff hasn't come", "ambiguity": "informal_language", "needs": "formalization"},
        {"query": "That email you sent", "ambiguity": "unclear_reference", "needs": "email_identification"},
        {"query": "The thing I ordered", "ambiguity": "vague_product", "needs": "product_identification"},
        {"query": "My account", "ambiguity": "incomplete_sentence", "needs": "action_specification"},
        {"query": "Problem with checkout", "ambiguity": "incomplete_sentence", "needs": "problem_specification"},
        {"query": "Can't find it", "ambiguity": "unclear_object", "needs": "object_identification"},
        {"query": "Says error", "ambiguity": "incomplete_description", "needs": "error_details"},
    ]
    
    for i in range(count):
        pattern = random.choice(ambiguous_patterns)
        
        case = {
            "id": f"edge_ambiguous_{i+1:03d}",
            "category": "edge_case",
            "edge_type": "ambiguous_query",
            "store_type": "hybrid",
            "question": pattern["query"],
            "ambiguity_type": pattern["ambiguity"],
            "needs_clarification": pattern["needs"],
            "expected_tools": [],  # Should ask for clarification first
            "expected_response_contains": ["help", "clarify", "more information"],
            "should_not_escalate": True,
            "complexity": "high",
            "metadata": {
                "requires_followup": True,
                "agent_should_ask": True
            }
        }
        
        cases.append(case)
    
    return cases


def generate_missing_information_cases(count: int = 80) -> List[Dict[str, Any]]:
    """Generate cases with critical information missing"""
    
    cases = []
    
    scenarios = [
        {"query": "I want to return this", "missing": "order_id", "missing_type": "identifier"},
        {"query": "Where is my package?", "missing": "order_id", "missing_type": "identifier"},
        {"query": "I need a refund", "missing": "order_id", "missing_type": "identifier"},
        {"query": "My download link", "missing": "email", "missing_type": "credential"},
        {"query": "Can you track my shipment?", "missing": "order_id", "missing_type": "identifier"},
        {"query": "I want to cancel", "missing": "order_id", "missing_type": "identifier"},
        {"query": "Change my delivery address", "missing": "order_id", "missing_type": "identifier"},
        {"query": "Resend my receipt", "missing": "order_id_or_email", "missing_type": "identifier"},
        {"query": "Apply my coupon", "missing": "coupon_code", "missing_type": "code"},
        {"query": "Check if payment went through", "missing": "order_id", "missing_type": "identifier"},
    ]
    
    for i in range(count):
        scenario = random.choice(scenarios)
        
        case = {
            "id": f"edge_missing_info_{i+1:03d}",
            "category": "edge_case",
            "edge_type": "missing_information",
            "store_type": random.choice(["digital", "physical", "hybrid"]),
            "question": scenario["query"],
            "missing_information": scenario["missing"],
            "missing_type": scenario["missing_type"],
            "expected_tools": [],  # Should ask for missing info first
            "expected_response_contains": ["provide", "need", scenario["missing"].replace("_", " ")],
            "should_not_escalate": True,
            "complexity": "medium",
            "metadata": {
                "agent_should_request": scenario["missing"],
                "can_resolve_if_provided": True
            }
        }
        
        cases.append(case)
    
    return cases


def generate_complex_multistep_cases(count: int = 70) -> List[Dict[str, Any]]:
    """Generate complex requests requiring multiple steps"""
    
    cases = []
    
    scenarios = [
        {
            "query": "I need to return order #1009, get a refund, and use that money to buy a different product",
            "steps": ["get_order", "create_return", "create_refund", "provide_info"],
            "complexity": "very_high"
        },
        {
            "query": "Can you check all my orders, find the one with Product ABC, and tell me if it shipped?",
            "steps": ["get_orders_by_email", "filter_by_product", "check_status"],
            "complexity": "high"
        },
        {
            "query": "I want to track three orders: #1010, #1011, and #1012",
            "steps": ["get_order_1", "get_order_2", "get_order_3", "track_all"],
            "complexity": "high"
        },
        {
            "query": "Compare the shipping times for orders #1013 and #1014 and tell me which will arrive first",
            "steps": ["get_order_1", "get_order_2", "compare_dates"],
            "complexity": "high"
        },
        {
            "query": "I need to return some items from order #1015 but keep others, then apply a coupon to my next purchase",
            "steps": ["get_order", "partial_return", "coupon_info"],
            "complexity": "very_high"
        },
        {
            "query": "Check if my payment for order #1016 went through, and if not, tell me how to retry",
            "steps": ["get_order", "check_payment", "provide_retry_info"],
            "complexity": "medium"
        },
    ]
    
    for i in range(count):
        scenario = random.choice(scenarios)
        
        case = {
            "id": f"edge_complex_{i+1:03d}",
            "category": "edge_case",
            "edge_type": "complex_multistep",
            "store_type": random.choice(["physical", "hybrid"]),
            "question": scenario["query"],
            "required_steps": scenario["steps"],
            "step_count": len(scenario["steps"]),
            "expected_tools": ["get_order_by_id"],  # At minimum
            "should_not_escalate": False,  # May need to escalate if too complex
            "complexity": scenario["complexity"],
            "metadata": {
                "requires_decomposition": True,
                "multiple_api_calls": True
            }
        }
        
        cases.append(case)
    
    return cases


def generate_contradictory_requests(count: int = 30) -> List[Dict[str, Any]]:
    """Generate requests with contradictory information"""
    
    cases = []
    
    contradictions = [
        {
            "query": "I want to return order #1017 but also ship it faster",
            "contradiction": "return_vs_expedite",
            "description": "User wants to return but also expedite"
        },
        {
            "query": "Cancel my order #1018 and tell me when it will arrive",
            "contradiction": "cancel_vs_track",
            "description": "User wants to cancel but also track"
        },
        {
            "query": "I want a refund but don't want to return the product",
            "contradiction": "refund_no_return",
            "description": "User wants refund without return"
        },
        {
            "query": "I haven't received order #1019 but I also want to return it",
            "contradiction": "not_received_return",
            "description": "User hasn't received but wants to return"
        },
        {
            "query": "Apply discount code SAVE20 and also use my store credit on order #1020",
            "contradiction": "multiple_discounts",
            "description": "User wants multiple discount types"
        },
    ]
    
    for i in range(count):
        contradiction = random.choice(contradictions)
        
        case = {
            "id": f"edge_contradictory_{i+1:03d}",
            "category": "edge_case",
            "edge_type": "contradictory_request",
            "store_type": "hybrid",
            "question": contradiction["query"],
            "contradiction_type": contradiction["contradiction"],
            "contradiction_description": contradiction["description"],
            "expected_tools": [],  # Should seek clarification
            "expected_response_contains": ["clarify", "either", "or", "both"],
            "should_not_escalate": True,
            "complexity": "high",
            "metadata": {
                "requires_disambiguation": True,
                "agent_should_explain_conflict": True
            }
        }
        
        cases.append(case)
    
    return cases


def generate_unusual_inputs(count: int = 20) -> List[Dict[str, Any]]:
    """Generate unusual but valid inputs"""
    
    cases = []
    
    unusual = [
        {"query": "ORDER NUMBER ONE ZERO TWO ONE", "unusual_type": "spelled_out_numbers"},
        {"query": "i need help with my order everything is lowercase", "unusual_type": "no_capitals"},
        {"query": "WHERE IS MY ORDER #1022?!?!?!?!", "unusual_type": "excessive_punctuation"},
        {"query": "My order....#1023....where is it????", "unusual_type": "excessive_ellipsis"},
        {"query": "pls hlp ordr 1024 thx", "unusual_type": "heavy_abbreviation"},
        {"query": "My order (you know, the one I placed?) hasn't arrived (still waiting!)", "unusual_type": "excessive_parentheses"},
        {"query": "Order#1025status?", "unusual_type": "no_spaces"},
        {"query": "Can    you    check    order    #1026    please?", "unusual_type": "excessive_spaces"},
        {"query": "My 0rder #1027 (with zero instead of O)", "unusual_type": "character_substitution"},
        {"query": "I need help with order number ten twenty eight", "unusual_type": "written_numbers"},
    ]
    
    for i in range(count):
        item = random.choice(unusual)
        
        case = {
            "id": f"edge_unusual_{i+1:03d}",
            "category": "edge_case",
            "edge_type": "unusual_input",
            "store_type": "hybrid",
            "question": item["query"],
            "unusual_type": item["unusual_type"],
            "expected_tools": ["get_order_by_id"],  # Should still process correctly
            "should_not_escalate": True,
            "complexity": "medium",
            "metadata": {
                "should_normalize": True,
                "should_understand": True
            }
        }
        
        cases.append(case)
    
    return cases


def generate_edge_case_datasets(output_dir: Path = Path("./data")) -> Dict[str, int]:
    """
    Generate all edge case datasets
    
    Args:
        output_dir: Directory to save dataset files
        
    Returns:
        Dictionary with counts per edge case type
    """
    output_dir.mkdir(parents=True, exist_ok=True)
    
    datasets = {
        "ambiguous": generate_ambiguous_queries(100),
        "missing_info": generate_missing_information_cases(80),
        "complex_multistep": generate_complex_multistep_cases(70),
        "contradictory": generate_contradictory_requests(30),
        "unusual_input": generate_unusual_inputs(20),
    }
    
    # Combine all
    all_cases = []
    for cases in datasets.values():
        all_cases.extend(cases)
    
    # Shuffle for variety
    random.shuffle(all_cases)
    
    # Save combined dataset
    output_file = output_dir / "edge_cases_300.json"
    with open(output_file, 'w') as f:
        json.dump(all_cases, f, indent=2)
    
    print(f"✓ Generated {len(all_cases)} edge case test cases")
    print(f"  Saved to: {output_file}")
    
    # Save individual datasets
    for edge_type, cases in datasets.items():
        individual_file = output_dir / f"edge_{edge_type}.json"
        with open(individual_file, 'w') as f:
            json.dump(cases, f, indent=2)
        print(f"  - {edge_type}: {len(cases)} cases")
    
    return {edge_type: len(cases) for edge_type, cases in datasets.items()}


if __name__ == "__main__":
    generate_edge_case_datasets()
