"""
LangSmith Dataset Management

Upload, manage, and version control evaluation datasets in LangSmith.
"""

import os
import json
from typing import Dict, Any, List, Optional
from pathlib import Path


class DatasetManager:
    """
    Manage datasets in LangSmith
    
    Example:
        manager = DatasetManager()
        
        # Upload local dataset to LangSmith
        manager.upload_dataset(
            name="woo-core-tasks-v1",
            description="600 core support task test cases",
            local_file="data/core_tasks.json"
        )
        
        # List datasets
        datasets = manager.list_datasets()
        
        # Download dataset
        cases = manager.download_dataset("woo-core-tasks-v1")
    """
    
    def __init__(self):
        self.enabled = os.getenv("LANGCHAIN_TRACING_V2", "false").lower() == "true"
        
        if self.enabled:
            try:
                from langsmith import Client
                self.client = Client(api_key=os.getenv("LANGCHAIN_API_KEY"))
            except ImportError:
                print("Warning: langsmith not installed")
                self.enabled = False
    
    def upload_dataset(
        self,
        name: str,
        local_file: str,
        description: Optional[str] = None,
        tags: Optional[List[str]] = None
    ) -> Optional[str]:
        """
        Upload a local dataset to LangSmith
        
        Args:
            name: Dataset name in LangSmith
            local_file: Path to local JSON file
            description: Dataset description
            tags: Tags for filtering
            
        Returns:
            Dataset ID if successful
        """
        if not self.enabled:
            print(f"LangSmith not enabled. Dataset '{name}' not uploaded.")
            return None
        
        if not os.path.exists(local_file):
            print(f"File not found: {local_file}")
            return None
        
        try:
            # Load local data
            with open(local_file, 'r') as f:
                test_cases = json.load(f)
            
            # Create dataset in LangSmith
            dataset = self.client.create_dataset(
                dataset_name=name,
                description=description or f"Uploaded from {local_file}",
                data_type="kv"  # key-value pairs
            )
            
            # Upload examples
            for case in test_cases:
                self.client.create_example(
                    dataset_id=dataset.id,
                    inputs={"question": case.get("question", "")},
                    outputs={
                        "expected_tools": case.get("expected_tools", []),
                        "expected_response": case.get("expected_response", ""),
                        "category": case.get("category", "")
                    },
                    metadata=case.get("metadata", {})
                )
            
            print(f"✅ Uploaded {len(test_cases)} examples to dataset '{name}'")
            return str(dataset.id)
            
        except Exception as e:
            print(f"Failed to upload dataset: {e}")
            return None
    
    def list_datasets(self, limit: int = 20) -> List[Dict[str, Any]]:
        """
        List datasets in LangSmith
        
        Args:
            limit: Maximum number to return
            
        Returns:
            List of dataset metadata
        """
        if not self.enabled:
            return []
        
        try:
            datasets = self.client.list_datasets(limit=limit)
            
            return [
                {
                    "id": str(ds.id),
                    "name": ds.name,
                    "description": ds.description,
                    "example_count": ds.example_count,
                    "created_at": ds.created_at.isoformat() if ds.created_at else None
                }
                for ds in datasets
            ]
        except Exception as e:
            print(f"Failed to list datasets: {e}")
            return []
    
    def download_dataset(self, name: str, output_file: Optional[str] = None) -> List[Dict[str, Any]]:
        """
        Download a dataset from LangSmith
        
        Args:
            name: Dataset name
            output_file: Optional file to save to
            
        Returns:
            List of test cases
        """
        if not self.enabled:
            return []
        
        try:
            # Get dataset
            datasets = list(self.client.list_datasets(dataset_name=name, limit=1))
            if not datasets:
                print(f"Dataset '{name}' not found")
                return []
            
            dataset = datasets[0]
            
            # Get examples
            examples = list(self.client.list_examples(dataset_id=dataset.id))
            
            test_cases = [
                {
                    "id": str(ex.id),
                    "question": ex.inputs.get("question"),
                    "expected_tools": ex.outputs.get("expected_tools"),
                    "expected_response": ex.outputs.get("expected_response"),
                    "category": ex.outputs.get("category")
                }
                for ex in examples
            ]
            
            # Save to file if requested
            if output_file:
                with open(output_file, 'w') as f:
                    json.dump(test_cases, f, indent=2)
                print(f"✅ Downloaded {len(test_cases)} examples to {output_file}")
            
            return test_cases
            
        except Exception as e:
            print(f"Failed to download dataset: {e}")
            return []
    
    def upload_all_datasets(self, data_dir: str = "data") -> Dict[str, str]:
        """
        Upload all local datasets to LangSmith
        
        Args:
            data_dir: Directory containing dataset JSON files
            
        Returns:
            Mapping of dataset name to dataset ID
        """
        if not os.path.exists(data_dir):
            print(f"Data directory not found: {data_dir}")
            return {}
        
        results = {}
        
        # Find all .json files in data directory
        data_path = Path(data_dir)
        for json_file in data_path.glob("*.json"):
            dataset_name = f"woo-{json_file.stem}-v1"
            
            print(f"Uploading {json_file.name} as '{dataset_name}'...")
            
            dataset_id = self.upload_dataset(
                name=dataset_name,
                local_file=str(json_file),
                description=f"WooCommerce evaluation dataset: {json_file.stem}"
            )
            
            if dataset_id:
                results[dataset_name] = dataset_id
        
        return results
