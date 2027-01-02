#!/usr/bin/env python3
"""
Quick test script to verify agent connection

Usage:
    python test_agent_connection.py
"""

import os
import sys
import httpx
from dotenv import load_dotenv
from rich.console import Console
from rich.table import Table

console = Console()

# Load environment variables
load_dotenv()

AGENT_BASE_URL = os.getenv("AGENT_BASE_URL", "http://localhost:8000")


def test_health_check():
    """Test if agent is reachable"""
    console.print(f"\n[bold cyan]Testing connection to:[/bold cyan] {AGENT_BASE_URL}")
    
    try:
        with httpx.Client(timeout=10.0) as client:
            # Try health endpoint
            try:
                response = client.get(f"{AGENT_BASE_URL}/health")
                if response.status_code == 200:
                    console.print("✅ Health endpoint: [green]OK[/green]")
                    return True
            except Exception:
                console.print("⚠️  No /health endpoint (trying /chat)")
        
        return False
            
    except Exception as e:
        console.print(f"❌ Health check failed: [red]{str(e)}[/red]")
        return False


def test_chat_endpoint():
    """Test if /chat endpoint works"""
    console.print(f"\n[bold cyan]Testing /chat endpoint...[/bold cyan]")
    
    test_payload = {
        "message": "Hello, this is a test",
        "session_id": "test_connection_check"
    }
    
    try:
        with httpx.Client(timeout=30.0) as client:
            response = client.post(
                f"{AGENT_BASE_URL}/chat",
                json=test_payload
            )
            
            if response.status_code == 200:
                console.print("✅ Chat endpoint: [green]OK[/green]")
                
                data = response.json()
                
                # Show response structure
                table = Table(title="Response Structure")
                table.add_column("Field", style="cyan")
                table.add_column("Present", style="green")
                table.add_column("Value Type", style="yellow")
                
                expected_fields = [
                    "response",
                    "session_id",
                    "run_id",
                    "tools_used",
                    "escalated",
                    "latency_ms"
                ]
                
                for field in expected_fields:
                    present = "✅" if field in data else "❌"
                    value_type = type(data.get(field)).__name__ if field in data else "missing"
                    table.add_row(field, present, value_type)
                
                console.print(table)
                
                # Show sample response
                if "response" in data:
                    console.print(f"\n[bold]Sample Response:[/bold]")
                    console.print(f"[dim]{data['response'][:200]}...[/dim]")
                
                return True
            else:
                console.print(f"❌ Chat endpoint returned: [red]{response.status_code}[/red]")
                console.print(f"Response: {response.text[:500]}")
                return False
                
    except httpx.TimeoutException:
        console.print("❌ Request timed out - agent may be slow or unresponsive")
        return False
    except Exception as e:
        console.print(f"❌ Chat test failed: [red]{str(e)}[/red]")
        return False


def test_agent_functionality():
    """Test basic agent functionality"""
    console.print(f"\n[bold cyan]Testing agent functionality...[/bold cyan]")
    
    test_cases = [
        {
            "message": "What is your return policy?",
            "expected_tool": "vector_search_faq"
        },
        {
            "message": "Where is order #1001?",
            "expected_tool": "get_order_by_id"
        }
    ]
    
    results = []
    
    for i, test_case in enumerate(test_cases, 1):
        console.print(f"\n[dim]Test {i}/{len(test_cases)}: {test_case['message'][:50]}...[/dim]")
        
        try:
            with httpx.Client(timeout=30.0) as client:
                response = client.post(
                    f"{AGENT_BASE_URL}/chat",
                    json={
                        "message": test_case["message"],
                        "session_id": f"test_func_{i}"
                    }
                )
                
                if response.status_code == 200:
                    data = response.json()
                    tools_used = data.get("tools_used", [])
                    
                    if test_case["expected_tool"] in tools_used:
                        console.print(f"  ✅ Correct tool: [green]{test_case['expected_tool']}[/green]")
                        results.append(True)
                    else:
                        console.print(f"  ⚠️  Expected: {test_case['expected_tool']}, Got: {tools_used}")
                        results.append(False)
                else:
                    console.print(f"  ❌ Status: {response.status_code}")
                    results.append(False)
                    
        except Exception as e:
            console.print(f"  ❌ Error: {str(e)[:100]}")
            results.append(False)
    
    success_rate = sum(results) / len(results) * 100 if results else 0
    console.print(f"\n[bold]Functionality Tests:[/bold] {sum(results)}/{len(results)} passed ({success_rate:.0f}%)")
    
    return success_rate >= 50


def main():
    console.print("\n" + "="*60)
    console.print("[bold cyan]🤖 Agent Connection Test[/bold cyan]")
    console.print("="*60)
    
    # Check configuration
    console.print(f"\n[bold]Configuration:[/bold]")
    console.print(f"  Agent URL: [cyan]{AGENT_BASE_URL}[/cyan]")
    console.print(f"  Eval Mode: [yellow]{os.getenv('EVAL_MODE', 'not set')}[/yellow]")
    
    # Run tests
    tests = [
        ("Health Check", test_health_check),
        ("Chat Endpoint", test_chat_endpoint),
        ("Agent Functionality", test_agent_functionality)
    ]
    
    results = {}
    for name, test_func in tests:
        try:
            results[name] = test_func()
        except Exception as e:
            console.print(f"\n❌ {name} crashed: {str(e)}")
            results[name] = False
    
    # Summary
    console.print("\n" + "="*60)
    console.print("[bold cyan]📊 Test Summary[/bold cyan]")
    console.print("="*60 + "\n")
    
    for name, passed in results.items():
        status = "✅ PASS" if passed else "❌ FAIL"
        console.print(f"  {status}  {name}")
    
    all_passed = all(results.values())
    
    if all_passed:
        console.print("\n[bold green]🎉 All tests passed! Agent is ready for evaluation.[/bold green]")
        return 0
    else:
        console.print("\n[bold red]⚠️  Some tests failed. Check agent configuration.[/bold red]")
        console.print("\n[dim]Troubleshooting:[/dim]")
        console.print("  1. Verify AGENT_BASE_URL in .env")
        console.print("  2. Check if agent is running")
        console.print("  3. Review agent logs for errors")
        return 1


if __name__ == "__main__":
    sys.exit(main())
