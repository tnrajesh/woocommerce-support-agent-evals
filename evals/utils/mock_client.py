"""
Mock WooCommerce client for isolated testing

Provides synthetic order, product, and download data without
requiring a real WooCommerce instance.
"""

from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta
import random


class MockWCClient:
    """
    Mock WooCommerce API client for evaluation
    
    Generates consistent synthetic data for testing without
    hitting real WooCommerce APIs.
    """
    
    def __init__(self, seed: int = 42):
        """
        Initialize mock client
        
        Args:
            seed: Random seed for reproducible data
        """
        random.seed(seed)
        self._orders: Dict[str, Dict] = {}
        self._products: Dict[str, Dict] = {}
        self._downloads: Dict[str, List[Dict]] = {}
        
        # Generate initial test data
        self._generate_test_data()
    
    def _generate_test_data(self):
        """Generate synthetic test data"""
        # Create test orders
        order_statuses = ["pending", "processing", "completed", "on-hold", "cancelled", "refunded"]
        payment_methods = ["card", "paypal", "cod", "bank_transfer"]
        
        for i in range(1, 51):  # 50 test orders
            order_id = f"{1000 + i}"
            email = f"customer{i}@test.com"
            
            status = random.choice(order_statuses)
            payment_method = random.choice(payment_methods)
            
            self._orders[order_id] = {
                "id": order_id,
                "status": status,
                "customer_email": email,
                "total": f"{random.randint(10, 500)}.00",
                "currency": "USD",
                "payment_method": payment_method,
                "date_created": (datetime.now() - timedelta(days=random.randint(1, 30))).isoformat(),
                "line_items": [
                    {
                        "id": i,
                        "name": f"Test Product {i}",
                        "quantity": random.randint(1, 3),
                        "total": f"{random.randint(10, 100)}.00",
                        "product_id": f"{2000 + i}"
                    }
                ],
                "shipping": {
                    "tracking_number": f"TRACK{1000 + i}" if status in ["processing", "completed"] else None,
                    "carrier": random.choice(["fedex", "ups", "usps", "dhl"]) if status in ["processing", "completed"] else None
                },
                "meta_data": []
            }
            
            # Add refund metadata for some orders
            if status == "refunded":
                self._orders[order_id]["meta_data"].append({
                    "key": "_refund_status",
                    "value": "completed"
                })
        
        # Create test products
        product_types = ["simple", "downloadable", "variable"]
        
        for i in range(1, 31):  # 30 test products
            product_id = f"{2000 + i}"
            
            self._products[product_id] = {
                "id": product_id,
                "name": f"Test Product {i}",
                "type": random.choice(product_types),
                "price": f"{random.randint(10, 200)}.00",
                "description": f"Description for test product {i}",
                "stock_status": "instock",
                "downloadable": product_types[i % 3] == "downloadable"
            }
        
        # Create test downloads
        for i in range(1, 21):  # 20 customers with downloads
            email = f"customer{i}@test.com"
            
            self._downloads[email] = [
                {
                    "download_id": f"dl_{email}_{j}",
                    "download_url": f"https://teststore.com/download/{email}/{j}",
                    "product_name": f"Digital Product {j}",
                    "downloads_remaining": "5",
                    "access_expires": (datetime.now() + timedelta(days=30)).isoformat(),
                    "file": {
                        "name": f"product_{j}.zip",
                        "file": f"https://teststore.com/files/product_{j}.zip"
                    }
                }
                for j in range(1, random.randint(2, 4))
            ]
    
    def get_order(self, order_id: str) -> Optional[Dict[str, Any]]:
        """
        Get order by ID
        
        Args:
            order_id: Order ID
            
        Returns:
            Order dict or None
        """
        return self._orders.get(order_id)
    
    def get_orders_by_email(self, email: str) -> List[Dict[str, Any]]:
        """
        Get orders by customer email
        
        Args:
            email: Customer email
            
        Returns:
            List of orders
        """
        return [
            order for order in self._orders.values()
            if order["customer_email"] == email
        ]
    
    def get_product(self, product_id: str) -> Optional[Dict[str, Any]]:
        """
        Get product by ID
        
        Args:
            product_id: Product ID
            
        Returns:
            Product dict or None
        """
        return self._products.get(product_id)
    
    def get_downloads(self, email: str) -> List[Dict[str, Any]]:
        """
        Get downloads by customer email
        
        Args:
            email: Customer email
            
        Returns:
            List of downloads
        """
        return self._downloads.get(email, [])
    
    def create_refund(
        self,
        order_id: str,
        amount: float,
        reason: str = ""
    ) -> Dict[str, Any]:
        """
        Create refund for order
        
        Args:
            order_id: Order ID
            amount: Refund amount
            reason: Refund reason
            
        Returns:
            Refund result
        """
        order = self.get_order(order_id)
        
        if not order:
            return {"success": False, "error": "Order not found"}
        
        if order["payment_method"] == "cod":
            return {"success": False, "error": "COD refunds must be processed manually"}
        
        if order["status"] == "refunded":
            return {"success": False, "error": "Order already refunded"}
        
        # Simulate refund
        order["status"] = "refunded"
        order["meta_data"].append({
            "key": "_refund_amount",
            "value": str(amount)
        })
        order["meta_data"].append({
            "key": "_refund_reason",
            "value": reason
        })
        
        return {
            "success": True,
            "refund_id": f"rf_{order_id}",
            "amount": amount,
            "order_id": order_id
        }
    
    def create_return(
        self,
        order_id: str,
        email: str,
        items: List[str],
        reason: str
    ) -> Dict[str, Any]:
        """
        Create return request
        
        Args:
            order_id: Order ID
            email: Customer email
            items: Items to return
            reason: Return reason
            
        Returns:
            Return result
        """
        order = self.get_order(order_id)
        
        if not order:
            return {"success": False, "error": "Order not found"}
        
        if order["customer_email"] != email:
            return {"success": False, "error": "Email does not match order"}
        
        if order["status"] == "cancelled":
            return {"success": False, "error": "Cannot return cancelled order"}
        
        # Check for existing return
        for meta in order["meta_data"]:
            if meta["key"] == "_return_request":
                return {"success": False, "error": "Return already requested"}
        
        # Create return
        order["meta_data"].append({
            "key": "_return_request",
            "value": {
                "items": items,
                "reason": reason,
                "status": "pending",
                "created_at": datetime.now().isoformat()
            }
        })
        
        return {
            "success": True,
            "return_id": f"rtn_{order_id}",
            "order_id": order_id,
            "status": "pending"
        }
    
    def regenerate_download_link(
        self,
        email: str,
        product_name: str
    ) -> Dict[str, Any]:
        """
        Regenerate download link
        
        Args:
            email: Customer email
            product_name: Product name
            
        Returns:
            New download link
        """
        downloads = self.get_downloads(email)
        
        matching_download = None
        for dl in downloads:
            if dl["product_name"].lower() == product_name.lower():
                matching_download = dl
                break
        
        if not matching_download:
            return {"success": False, "error": "Download not found"}
        
        # Generate new link
        new_url = f"{matching_download['download_url']}?refresh={int(datetime.now().timestamp())}"
        
        return {
            "success": True,
            "download_url": new_url,
            "product_name": product_name,
            "expires": (datetime.now() + timedelta(days=30)).isoformat()
        }
    
    def check_payment_status(self, order_id: str) -> Dict[str, Any]:
        """
        Check payment status for order
        
        Args:
            order_id: Order ID
            
        Returns:
            Payment status
        """
        order = self.get_order(order_id)
        
        if not order:
            return {"success": False, "error": "Order not found"}
        
        payment_complete = order["status"] in ["processing", "completed"]
        
        return {
            "success": True,
            "order_id": order_id,
            "payment_status": "paid" if payment_complete else "pending",
            "payment_method": order["payment_method"],
            "amount": order["total"]
        }
