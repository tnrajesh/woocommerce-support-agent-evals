"""
Setup Verification Script

Verifies that all components are configured correctly:
1. Environment variables
2. Agent connectivity
3. LangSmith configuration
4. OpenAI API
5. Dependencies
"""

import os
import sys
import requests
from typing import Dict, List, Tuple

# Add parent directory to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))


def check_env_vars() -> Tuple[bool, List[str]]:
    """Check required environment variables"""
    print("\n" + "="*70)
    print("1. Checking Environment Variables")
    print("="*70)
    
    required = [
        "OPENAI_API_KEY",
        "LANGCHAIN_API_KEY",
        "LANGCHAIN_TRACING_V2",
        "LANGCHAIN_PROJECT",
        "AGENT_BASE_URL"
    ]
    
    optional = [
        "PINECONE_API_KEY",
        "PINECONE_INDEX_NAME",
        "EMBEDDING_MODEL"
    ]
    
    issues = []
    
    # Check required
    for var in required:
        value = os.getenv(var)
        if not value:
            print(f"   ❌ {var}: MISSING")
            issues.append(f"Missing required variable: {var}")
        elif var.endswith("_KEY") and (value.startswith("your-") or value.startswith("sk-your")):
            print(f"   ⚠️  {var}: PLACEHOLDER (needs real value)")
            issues.append(f"Placeholder value for: {var}")
        else:
            # Mask API keys
            if "KEY" in var or "SECRET" in var:
                display = value[:8] + "..." + value[-4:] if len(value) > 12 else "***"
            else:
                display = value
            print(f"   ✅ {var}: {display}")
    
    # Check optional
    print("\n   Optional variables:")
    for var in optional:
        value = os.getenv(var)
        if value:
            display = value[:8] + "..." if "KEY" in var else value
            print(f"   ✅ {var}: {display}")
        else:
            print(f"   ⚠️  {var}: Not set (may be needed for RAG tests)")
    
    return len(issues) == 0, issues


def check_agent_connection() -> Tuple[bool, List[str]]:
    """Check agent API connectivity"""
    print("\n" + "="*70)
    print("2. Checking Agent Connection")
    print("="*70)
    
    agent_url = os.getenv("AGENT_BASE_URL")
    if not agent_url:
        print("   ❌ AGENT_BASE_URL not set")
        return False, ["AGENT_BASE_URL not configured"]
    
    print(f"   Target: {agent_url}")
    
    issues = []
    
    # Try health endpoint
    try:
        health_url = f"{agent_url}/health"
        print(f"   Testing: {health_url}")
        
        response = requests.get(health_url, timeout=10)
        
        if response.status_code == 200:
            print(f"   ✅ Health check passed")
        else:
            print(f"   ⚠️  Health check returned {response.status_code}")
            issues.append(f"Health check failed with status {response.status_code}")
    
    except requests.exceptions.ConnectionError:
        print(f"   ❌ Connection failed - agent may be down")
        issues.append("Cannot connect to agent - check URL or agent status")
    except requests.exceptions.Timeout:
        print(f"   ❌ Request timeout - agent not responding")
        issues.append("Agent not responding within timeout")
    except Exception as e:
        print(f"   ❌ Error: {e}")
        issues.append(f"Agent connection error: {e}")
    
    # Try chat endpoint
    try:
        chat_url = f"{agent_url}/chat"
        print(f"   Testing: {chat_url}")
        
        response = requests.post(
            chat_url,
            json={
                "message": "Hello",
                "client_id": "test-verify",
                "store_name": "Test Store",
                "store_url": "https://test.com",
                "language": "English",
                "store_type": "hybrid",
                "currency_symbol": "$"
            },
            timeout=30
        )
        
        if response.status_code == 200:
            data = response.json()
            if "response" in data:
                print(f"   ✅ Chat endpoint working")
                print(f"      Response preview: {data['response'][:50]}...")
                
                # Check for run_id (LangSmith tracing)
                if "run_id" in data:
                    print(f"   ✅ Agent has LangSmith tracing enabled (run_id present)")
                else:
                    print(f"   ⚠️  Agent does not return run_id (LangSmith tracing may be disabled)")
            else:
                print(f"   ⚠️  Unexpected response format")
                issues.append("Chat endpoint returned unexpected format")
        else:
            print(f"   ❌ Chat endpoint returned {response.status_code}")
            issues.append(f"Chat endpoint failed with status {response.status_code}")
    
    except Exception as e:
        print(f"   ❌ Chat test failed: {e}")
        issues.append(f"Chat endpoint error: {e}")
    
    return len(issues) == 0, issues


def check_langsmith() -> Tuple[bool, List[str]]:
    """Check LangSmith configuration"""
    print("\n" + "="*70)
    print("3. Checking LangSmith Configuration")
    print("="*70)
    
    issues = []
    
    api_key = os.getenv("LANGCHAIN_API_KEY")
    tracing = os.getenv("LANGCHAIN_TRACING_V2", "").lower()
    project = os.getenv("LANGCHAIN_PROJECT")
    
    if not api_key:
        print("   ❌ LANGCHAIN_API_KEY not set")
        issues.append("LangSmith API key missing")
    elif api_key.startswith("your-"):
        print("   ⚠️  LANGCHAIN_API_KEY is placeholder")
        issues.append("LangSmith API key is placeholder value")
    else:
        print(f"   ✅ API key set: {api_key[:8]}...")
    
    if tracing != "true":
        print(f"   ⚠️  LANGCHAIN_TRACING_V2={tracing} (should be 'true')")
        issues.append("LangSmith tracing not enabled")
    else:
        print(f"   ✅ Tracing enabled")
    
    if not project:
        print("   ⚠️  LANGCHAIN_PROJECT not set (will use default)")
    else:
        print(f"   ✅ Project: {project}")
    
    # Try to import langchain
    try:
        from langsmith import Client
        client = Client()
        print(f"   ✅ LangSmith client initialized")
        
        # Try to list projects (validates API key)
        try:
            projects = list(client.list_projects(limit=1))
            print(f"   ✅ API key valid - can access LangSmith")
        except Exception as e:
            print(f"   ❌ API key test failed: {e}")
            issues.append("LangSmith API key invalid or no access")
    
    except ImportError:
        print(f"   ❌ langsmith package not installed")
        issues.append("langsmith package missing")
    except Exception as e:
        print(f"   ❌ LangSmith client error: {e}")
        issues.append(f"LangSmith initialization failed: {e}")
    
    return len(issues) == 0, issues


def check_openai() -> Tuple[bool, List[str]]:
    """Check OpenAI API"""
    print("\n" + "="*70)
    print("4. Checking OpenAI API")
    print("="*70)
    
    issues = []
    
    api_key = os.getenv("OPENAI_API_KEY")
    
    if not api_key:
        print("   ❌ OPENAI_API_KEY not set")
        issues.append("OpenAI API key missing")
        return False, issues
    
    if api_key.startswith("sk-your"):
        print("   ⚠️  OPENAI_API_KEY is placeholder")
        issues.append("OpenAI API key is placeholder value")
        return False, issues
    
    print(f"   ✅ API key set: {api_key[:8]}...")
    
    # Try to make a simple API call
    try:
        from openai import OpenAI
        client = OpenAI(api_key=api_key)
        
        print("   Testing API call...")
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[{"role": "user", "content": "Say 'test' only"}],
            max_tokens=5
        )
        
        print(f"   ✅ OpenAI API working")
        print(f"      Model: {response.model}")
    
    except ImportError:
        print(f"   ❌ openai package not installed")
        issues.append("openai package missing")
    except Exception as e:
        print(f"   ❌ API call failed: {e}")
        issues.append(f"OpenAI API error: {e}")
    
    return len(issues) == 0, issues


def check_dependencies() -> Tuple[bool, List[str]]:
    """Check Python dependencies"""
    print("\n" + "="*70)
    print("5. Checking Dependencies")
    print("="*70)
    
    required_packages = [
        ("pytest", "pytest"),
        ("requests", "requests"),
        ("openai", "openai"),
        ("langchain", "langchain"),
        ("langsmith", "langsmith"),
        ("deepeval", "deepeval"),
        ("ragas", "ragas"),
    ]
    
    optional_packages = [
        ("pinecone", "pinecone-client"),
        ("sentence_transformers", "sentence-transformers"),
    ]
    
    issues = []
    
    print("\n   Required packages:")
    for package, pip_name in required_packages:
        try:
            __import__(package)
            print(f"   ✅ {pip_name}")
        except ImportError:
            print(f"   ❌ {pip_name} - not installed")
            issues.append(f"Missing package: {pip_name}")
    
    print("\n   Optional packages:")
    for package, pip_name in optional_packages:
        try:
            __import__(package)
            print(f"   ✅ {pip_name}")
        except ImportError:
            print(f"   ⚠️  {pip_name} - not installed (may be needed for RAG tests)")
    
    return len(issues) == 0, issues


def main():
    """Run all checks"""
    print("\n" + "="*70)
    print("WooCommerce AI Agent - Evaluation Setup Verification")
    print("="*70)
    
    all_issues = []
    results = {}
    
    # Run checks
    checks = [
        ("Environment Variables", check_env_vars),
        ("Agent Connection", check_agent_connection),
        ("LangSmith", check_langsmith),
        ("OpenAI API", check_openai),
        ("Dependencies", check_dependencies),
    ]
    
    for name, check_func in checks:
        passed, issues = check_func()
        results[name] = passed
        all_issues.extend(issues)
    
    # Summary
    print("\n" + "="*70)
    print("Summary")
    print("="*70)
    
    for name, passed in results.items():
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"   {status}  {name}")
    
    if all_issues:
        print("\n" + "="*70)
        print("Issues Found")
        print("="*70)
        for i, issue in enumerate(all_issues, 1):
            print(f"   {i}. {issue}")
        
        print("\n" + "="*70)
        print("Next Steps")
        print("="*70)
        print("   1. Fix the issues above")
        print("   2. Update .env file with correct values")
        print("   3. Run this script again: python scripts/verify_setup.py")
        print("   4. Once passing, run: python scripts/langsmith_setup.py")
        
        sys.exit(1)
    
    else:
        print("\n" + "="*70)
        print("✅ All Checks Passed!")
        print("="*70)
        print("\n   Your setup is ready! Next steps:")
        print("   1. Run: python scripts/langsmith_setup.py")
        print("   2. Run: python examples/langsmith_linked_tracing_example.py")
        print("   3. Run tests: pytest tests/ -v")
        print("   4. View traces: https://smith.langchain.com")
        
        sys.exit(0)


if __name__ == "__main__":
    main()
