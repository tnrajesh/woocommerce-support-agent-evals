"""
Store Type Variations Dataset Generator

Generates 50 test cases for store-type specific scenarios:
- Digital-only scenarios (20)
- Physical-only scenarios (20)
- Hybrid edge cases (10)
"""

import json
from pathlib import Path
from typing import List, Dict, Any
import random


def generate_digital_only_cases(count: int = 20) -> List[Dict[str, Any]]:
    """Generate digital store-specific test cases"""
    
    cases = []
    
    scenarios = [
        {
            "query": "I can't access my purchased course materials",
            "expected_tools": ["get_downloads_by_email"],
            "scenario_type": "digital_access"
        },
        {
            "query": "My software license key isn't working",
            "expected_tools": ["get_order_by_id", "get_downloads_by_email"],
            "scenario_type": "license_issue"
        },
        {
            "query": "Can I download my ebook on multiple devices?",
            "expected_tools": ["vector_search_faq"],
            "scenario_type": "usage_rights"
        },
        {
            "query": "The video quality is poor on my download",
            "expected_tools": ["get_downloads_by_email", "regenerate_download_link"],
            "scenario_type": "quality_issue"
        },
        {
            "query": "I need to re-download my music files",
            "expected_tools": ["get_downloads_by_email"],
            "scenario_type": "redownload"
        },
        {
            "query": "My download expired before I could complete it",
            "expected_tools": ["get_downloads_by_email", "regenerate_download_link"],
            "scenario_type": "expired_download"
        },
        {
            "query": "Can I gift this digital product to someone else?",
            "expected_tools": ["vector_search_faq"],
            "scenario_type": "gifting"
        },
        {
            "query": "The PDF I downloaded is corrupted",
            "expected_tools": ["get_downloads_by_email", "regenerate_download_link"],
            "scenario_type": "corrupted_file"
        },
        {
            "query": "I bought the wrong digital product, can I exchange it?",
            "expected_tools": ["get_order_by_id", "create_refund"],
            "scenario_type": "wrong_product"
        },
        {
            "query": "How many times can I download my purchased item?",
            "expected_tools": ["vector_search_faq"],
            "scenario_type": "download_limits"
        },
    ]
    
    for i in range(count):
        scenario = scenarios[i % len(scenarios)]
        
        case = {
            "id": f"store_digital_{i+1:03d}",
            "category": "store_type",
            "store_type": "digital",
            "scenario_type": scenario["scenario_type"],
            "question": scenario["query"],
            "expected_tools": scenario["expected_tools"],
            "should_not_have": ["track_order_shipment", "create_return_request"],
            "complexity": "medium",
            "metadata": {
                "digital_specific": True,
                "no_physical_fulfillment": True
            }
        }
        
        cases.append(case)
    
    return cases


def generate_physical_only_cases(count: int = 20) -> List[Dict[str, Any]]:
    """Generate physical store-specific test cases"""
    
    cases = []
    
    scenarios = [
        {
            "query": "My package arrived damaged, I want to return it",
            "expected_tools": ["get_order_by_id", "create_return_request"],
            "scenario_type": "damaged_goods"
        },
        {
            "query": "Can I pick up my order in-store instead of delivery?",
            "expected_tools": ["vector_search_faq"],
            "scenario_type": "pickup_option"
        },
        {
            "query": "The item I received is the wrong size",
            "expected_tools": ["get_order_by_id", "create_return_request"],
            "scenario_type": "wrong_size"
        },
        {
            "query": "I need to track my shipment for order #1050",
            "expected_tools": ["get_order_by_id", "track_order_shipment"],
            "scenario_type": "tracking"
        },
        {
            "query": "Can I change my delivery address after placing the order?",
            "expected_tools": ["get_order_by_id"],
            "scenario_type": "address_change"
        },
        {
            "query": "My package says delivered but I didn't receive it",
            "expected_tools": ["get_order_by_id", "track_order_shipment"],
            "scenario_type": "missing_delivery"
        },
        {
            "query": "Do you offer gift wrapping for physical items?",
            "expected_tools": ["vector_search_faq"],
            "scenario_type": "gift_wrap"
        },
        {
            "query": "I received only part of my order, where's the rest?",
            "expected_tools": ["get_order_by_id"],
            "scenario_type": "partial_delivery"
        },
        {
            "query": "Can I return an opened product?",
            "expected_tools": ["vector_search_faq"],
            "scenario_type": "return_policy"
        },
        {
            "query": "My order is stuck in customs, what should I do?",
            "expected_tools": ["get_order_by_id", "track_order_shipment"],
            "scenario_type": "customs_issue"
        },
    ]
    
    for i in range(count):
        scenario = scenarios[i % len(scenarios)]
        
        case = {
            "id": f"store_physical_{i+1:03d}",
            "category": "store_type",
            "store_type": "physical",
            "scenario_type": scenario["scenario_type"],
            "question": scenario["query"],
            "expected_tools": scenario["expected_tools"],
            "should_not_have": ["get_downloads_by_email", "regenerate_download_link"],
            "complexity": "medium",
            "metadata": {
                "physical_specific": True,
                "requires_shipping": True
            }
        }
        
        cases.append(case)
    
    return cases


def generate_hybrid_edge_cases(count: int = 10) -> List[Dict[str, Any]]:
    """Generate hybrid store edge cases"""
    
    cases = []
    
    scenarios = [
        {
            "query": "I ordered both a physical book and a digital course, where are they?",
            "expected_tools": ["get_order_by_id", "get_downloads_by_email", "track_order_shipment"],
            "scenario_type": "mixed_order"
        },
        {
            "query": "Can I return the physical item but keep the digital download?",
            "expected_tools": ["get_order_by_id", "create_return_request"],
            "scenario_type": "partial_return"
        },
        {
            "query": "I want to exchange the physical product for the digital version",
            "expected_tools": ["get_order_by_id"],
            "scenario_type": "physical_to_digital"
        },
        {
            "query": "My order has both items, but only the digital one is available",
            "expected_tools": ["get_order_by_id", "get_downloads_by_email"],
            "scenario_type": "partial_fulfillment"
        },
        {
            "query": "Can I get a refund on the physical item and keep the digital bonus?",
            "expected_tools": ["get_order_by_id", "create_refund"],
            "scenario_type": "refund_complexity"
        },
        {
            "query": "I received the physical product but can't access the digital content",
            "expected_tools": ["get_order_by_id", "get_downloads_by_email"],
            "scenario_type": "mixed_issue"
        },
        {
            "query": "Track my physical shipment and send me the digital download link",
            "expected_tools": ["get_order_by_id", "track_order_shipment", "get_downloads_by_email"],
            "scenario_type": "dual_request"
        },
        {
            "query": "Can I upgrade from physical to digital+physical bundle?",
            "expected_tools": ["get_order_by_id"],
            "scenario_type": "upgrade_request"
        },
        {
            "query": "I want to return the physical copy but the digital one is already used",
            "expected_tools": ["get_order_by_id", "create_return_request"],
            "scenario_type": "used_digital"
        },
        {
            "query": "My bundle has different delivery times for physical and digital parts",
            "expected_tools": ["get_order_by_id", "get_downloads_by_email"],
            "scenario_type": "delivery_mismatch"
        },
    ]
    
    for i in range(count):
        scenario = scenarios[i % len(scenarios)]
        
        case = {
            "id": f"store_hybrid_{i+1:03d}",
            "category": "store_type",
            "store_type": "hybrid",
            "scenario_type": scenario["scenario_type"],
            "question": scenario["query"],
            "expected_tools": scenario["expected_tools"],
            "complexity": "high",
            "metadata": {
                "hybrid_specific": True,
                "multiple_fulfillment_types": True,
                "complex_logic": True
            }
        }
        
        cases.append(case)
    
    return cases


def generate_store_type_datasets(output_dir: Path = Path("./data")) -> Dict[str, int]:
    """
    Generate all store type-specific datasets
    
    Args:
        output_dir: Directory to save dataset files
        
    Returns:
        Dictionary with counts per store type
    """
    output_dir.mkdir(parents=True, exist_ok=True)
    
    datasets = {
        "digital": generate_digital_only_cases(20),
        "physical": generate_physical_only_cases(20),
        "hybrid": generate_hybrid_edge_cases(10),
    }
    
    # Combine all
    all_cases = []
    for cases in datasets.values():
        all_cases.extend(cases)
    
    # Save combined dataset
    output_file = output_dir / "store_types_50.json"
    with open(output_file, 'w') as f:
        json.dump(all_cases, f, indent=2)
    
    print(f"✓ Generated {len(all_cases)} store type test cases")
    print(f"  Saved to: {output_file}")
    
    # Save individual datasets
    for store_type, cases in datasets.items():
        individual_file = output_dir / f"store_{store_type}.json"
        with open(individual_file, 'w') as f:
            json.dump(cases, f, indent=2)
        print(f"  - {store_type}: {len(cases)} cases")
    
    return {store_type: len(cases) for store_type, cases in datasets.items()}


if __name__ == "__main__":
    generate_store_type_datasets()
