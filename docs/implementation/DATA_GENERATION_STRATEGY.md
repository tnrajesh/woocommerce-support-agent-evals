# Data Generation Strategy

## Current Approach vs. Advanced Techniques

This document explains how test data is currently generated and provides options to upgrade to more sophisticated, LLM-based generation techniques.

**Status**: v2.0 uses template-based generation  
**Recommended Upgrade**: LLM-based synthetic data generation  
**Best Tool**: OpenAI, Anthropic, or open-source models via frameworks

---

## 📊 Current Approach (Template-Based)

### How It Works

The current `evals/datasets/*.py` scripts use **hardcoded templates with variations**:

```python
def generate_order_status_cases(count: int = 60) -> List[Dict[str, Any]]:
    variations = [
        "Where is my order #{}?",
        "What's the status of order #{}?",
        "Can you check order #{} for me?",
    ]
    
    for i in range(count):
        order_id = 1001 + i
        case = {
            "question": random.choice(variations).format(order_id),
            "expected_tools": ["get_order_by_id"],
            # ... more fields
        }
        cases.append(case)
```

### Advantages ✅

1. **Fast** - Generates 1,500 cases in <1 second
2. **Free** - No API costs
3. **Deterministic** - Same input = same output
4. **Simple** - Easy to understand and debug
5. **Version control friendly** - No API keys needed in CI/CD

### Disadvantages ❌

1. **Not realistic** - Patterns are too predictable
2. **Limited diversity** - Only ~7 variations per template
3. **No natural language** - Robotic phrasing
4. **Hard to scale** - Need to manually write templates for each scenario
5. **No edge cases** - Can't generate creative user inputs
6. **Interview perception** - May seem basic

---

## 🚀 Recommended Upgrade: LLM-Based Generation

### Why Upgrade?

**For Interviews**: Shows knowledge of modern AI tooling and synthetic data best practices

**For Realism**: LLM-generated queries match real user behavior better

**For Scale**: Generate unlimited variations without manual templates

---

## Option 1: OpenAI API (Recommended) ⭐

### Using OpenAI's Chat Completions

```python
from openai import OpenAI
import json

client = OpenAI(api_key="your-key")

def generate_order_status_cases_llm(count: int = 60) -> List[Dict[str, Any]]:
    """Generate realistic order status queries using GPT-4"""
    
    prompt = f"""Generate {count} realistic customer questions about order status for a WooCommerce store.

Requirements:
- Mix of polite and frustrated tones
- Various phrasings (formal, casual, urgent)
- Some include order IDs, some don't
- Some mention timeframes ("ordered last week")
- Include typos and grammatical errors occasionally

Return JSON array with format:
[
  {{
    "question": "...",
    "tone": "polite|frustrated|urgent|casual",
    "has_order_id": true|false,
    "complexity": "simple|medium|complex"
  }}
]
"""
    
    response = client.chat.completions.create(
        model="gpt-4-turbo-preview",
        messages=[{"role": "user", "content": prompt}],
        response_format={"type": "json_object"},
        temperature=0.9  # Higher for more diversity
    )
    
    generated = json.loads(response.choices[0].message.content)
    
    # Convert to test case format
    cases = []
    for i, item in enumerate(generated["questions"]):
        case = {
            "id": f"order_status_llm_{i+1:03d}",
            "category": "order_status",
            "task_type": "order_status",
            "question": item["question"],
            "expected_tools": ["get_order_by_id"] if item["has_order_id"] else ["get_order_by_email"],
            "complexity": item["complexity"],
            "metadata": {
                "tone": item["tone"],
                "generation_method": "gpt-4",
                "has_order_id": item["has_order_id"]
            }
        }
        cases.append(case)
    
    return cases
```

**Advantages**:
- High-quality, natural language
- Diverse phrasings
- Can generate edge cases
- Supports multiple languages
- Industry standard

**Cost**: ~$0.01 per 1,000 test cases (using GPT-4-turbo)

---

## Option 2: Few-Shot Prompting

Generate examples by showing the LLM a few real examples:

```python
def generate_with_few_shot(count: int = 60):
    prompt = f"""Here are 3 real customer questions about orders:
1. "hi where is my order #12345? been waiting 2 weeks"
2. "Order status please. Order number: 67890"
3. "I can't find my order confirmation email from last Tuesday. Can you help?"

Generate {count} more similar questions with realistic variations in:
- Tone (polite, frustrated, confused)
- Detail level (vague, specific)
- Grammar (perfect, casual, errors)
- Urgency (calm, urgent, angry)

Return JSON with: question, tone, urgency, clarity
"""
    
    # ... OpenAI call
```

**Best for**: When you have real user queries to use as examples

---

## Option 3: Anthropic Claude

Claude is excellent for structured data generation:

```python
from anthropic import Anthropic

client = Anthropic(api_key="your-key")

def generate_cases_claude(count: int = 60):
    message = client.messages.create(
        model="claude-3-sonnet-20240229",
        max_tokens=4000,
        messages=[{
            "role": "user",
            "content": f"Generate {count} realistic WooCommerce customer questions..."
        }]
    )
    
    return json.loads(message.content[0].text)
```

**Advantages**:
- Longer context window (200K tokens)
- Good at following structure
- Lower cost than GPT-4

---

## Option 4: Open Source (Llama, Mixtral)

Use open-source models via Hugging Face or Ollama:

```python
from transformers import pipeline

generator = pipeline('text-generation', model='meta-llama/Llama-2-13b-chat')

def generate_with_llama(count: int):
    prompt = f"Generate {count} customer service questions..."
    
    output = generator(
        prompt,
        max_length=2000,
        num_return_sequences=1,
        temperature=0.9
    )
    
    return parse_output(output)
```

**Advantages**:
- Free (after initial setup)
- No API limits
- Can fine-tune
- Privacy (on-premise)

**Disadvantages**:
- Lower quality than GPT-4/Claude
- Requires GPU
- Slower generation

---

## Option 5: Synthetic Data Frameworks

### Gretel.ai (Best for Production)

```python
from gretel_client import Gretel

gretel = Gretel(api_key="your-key")

# Train on existing data
model = gretel.train(
    data=existing_test_cases,
    model_type="tabular-differential-privacy"
)

# Generate new cases
synthetic_data = model.generate(num_records=1500)
```

**Advantages**:
- Privacy-preserving
- Statistical guarantees
- Production-ready
- Audit trails

**Use case**: When you have real customer data but can't use it directly

### Microsoft Presidio + Faker

```python
from presidio_anonymizer import AnonymizerEngine
from faker import Faker

fake = Faker()

def generate_with_faker():
    return {
        "question": f"Where is order #{fake.random_int(1000, 9999)}?",
        "email": fake.email(),
        "name": fake.name(),
        "phone": fake.phone_number()
    }
```

**Best for**: Adding realistic PII to existing templates

---

## 📋 Comparison Matrix

| Method | Quality | Speed | Cost | Diversity | Interview Impact |
|--------|---------|-------|------|-----------|-----------------|
| **Templates (Current)** | Low | Very Fast | $0 | Low | Basic |
| **GPT-4 API** | Very High | Fast | ~$0.01/1K | Very High | Excellent |
| **Claude API** | High | Fast | ~$0.005/1K | High | Excellent |
| **Few-Shot GPT** | Very High | Fast | ~$0.015/1K | High | Excellent |
| **Open Source** | Medium | Slow | $0* | Medium | Good |
| **Gretel.ai** | High | Medium | ~$0.10/1K | Very High | Excellent |
| **Faker** | Medium | Very Fast | $0 | Medium | Good |

*Requires GPU infrastructure

---

## 🎯 Recommended Implementation Path

### Phase 1: Hybrid Approach (Best for Now)

Keep templates for bulk generation, add LLM for edge cases:

```python
def generate_all_data():
    # 80% template-based (fast, free)
    core_cases = generate_template_cases(count=1200)
    
    # 20% LLM-based (realistic, diverse)
    edge_cases = generate_llm_cases(count=300)
    
    return core_cases + edge_cases
```

**Cost**: ~$0.003 for 1,500 cases  
**Time**: ~30 seconds  
**Quality**: High diversity where it matters

### Phase 2: Full LLM Generation (Future)

Replace all templates with LLM generation:

```python
def generate_all_data_llm():
    categories = [
        "order_status",
        "refunds", 
        "downloads",
        # ... etc
    ]
    
    all_cases = []
    for category in categories:
        cases = generate_category_llm(category, count=150)
        all_cases.extend(cases)
    
    return all_cases
```

**Cost**: ~$0.015 for 1,500 cases  
**Time**: ~2 minutes  
**Quality**: Maximum realism

---

## 💡 Advanced Techniques

### 1. Adversarial Generation

Generate intentionally difficult cases:

```python
prompt = """Generate adversarial test cases designed to break the agent:
- Ambiguous pronouns
- Multiple intents
- Contradictory information
- Missing critical details
"""
```

### 2. Multi-Language via LLM

```python
prompt = f"""Generate {count} customer questions in Spanish, French, German.
Include code-switching (mixed languages) for 10% of cases.
"""
```

### 3. Persona-Based Generation

```python
personas = [
    "frustrated customer who ordered 2 weeks ago",
    "polite customer with a simple question",
    "confused elderly customer",
    "tech-savvy power user"
]

for persona in personas:
    prompt = f"Generate questions from the perspective of: {persona}"
    # ... generate
```

### 4. Golden Dataset Curation

Generate 10x more cases than needed, then filter:

```python
# Generate 15,000 cases
all_cases = generate_llm_cases(15000)

# Score and rank
scored = score_cases(all_cases)

# Keep top 1,500
golden_dataset = scored[:1500]
```

Scoring criteria:
- Diversity (unique n-grams)
- Complexity (parse tree depth)
- Realism (perplexity score)
- Coverage (failure mode coverage)

---

## 🛠️ Implementation Example (Complete)

Here's a complete upgrade for `core_tasks.py`:

```python
"""
Core Support Task Dataset Generator - LLM-Enhanced Version
"""

import json
from pathlib import Path
from typing import List, Dict, Any
import random
from openai import OpenAI
import os

# Initialize OpenAI client
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# Fallback to templates if no API key
USE_LLM = bool(os.getenv("OPENAI_API_KEY"))


def generate_order_status_cases(count: int = 60) -> List[Dict[str, Any]]:
    """Generate order status query test cases"""
    
    if USE_LLM:
        return generate_order_status_llm(count)
    else:
        return generate_order_status_templates(count)


def generate_order_status_llm(count: int) -> List[Dict[str, Any]]:
    """Generate using GPT-4"""
    
    prompt = f"""Generate {count} realistic customer questions about WooCommerce order status.

Requirements:
- Mix of tones: polite (40%), frustrated (30%), urgent (20%), casual (10%)
- 60% include specific order IDs (format: #1001-9999)
- 20% mention timeframes ("ordered last week", "2 days ago")
- 10% include typos or grammatical errors
- 5% are vague ("where's my stuff?")
- 5% are overly detailed

Return JSON array:
{{
  "questions": [
    {{
      "text": "the actual question",
      "tone": "polite|frustrated|urgent|casual",
      "has_order_id": true|false,
      "order_id": "1234" or null,
      "complexity": "simple|medium|complex",
      "has_typo": true|false
    }}
  ]
}}
"""
    
    response = client.chat.completions.create(
        model="gpt-4-turbo-preview",
        messages=[{"role": "user", "content": prompt}],
        response_format={"type": "json_object"},
        temperature=0.9,
        max_tokens=4000
    )
    
    generated = json.loads(response.choices[0].message.content)
    
    # Convert to test case format
    cases = []
    for i, item in enumerate(generated["questions"][:count]):
        case = {
            "id": f"order_status_llm_{i+1:03d}",
            "category": "order_status",
            "task_type": "order_status",
            "store_type": random.choice(["digital", "physical", "hybrid"]),
            "question": item["text"],
            "expected_tools": ["get_order_by_id"] if item["has_order_id"] else ["get_order_by_email"],
            "expected_response_contains": ["order", "status"],
            "expected_escalation": False,
            "complexity": item["complexity"],
            "metadata": {
                "tone": item["tone"],
                "has_typo": item.get("has_typo", False),
                "generation_method": "gpt-4",
                "order_id": item.get("order_id")
            }
        }
        cases.append(case)
    
    return cases


def generate_order_status_templates(count: int) -> List[Dict[str, Any]]:
    """Fallback template-based generation"""
    # ... existing template code ...
    pass


def generate_core_task_datasets() -> List[Dict[str, Any]]:
    """Generate all core task datasets"""
    
    print(f"Generation method: {'LLM (GPT-4)' if USE_LLM else 'Templates'}")
    
    all_cases = []
    
    # Order status (60 cases)
    all_cases.extend(generate_order_status_cases(60))
    
    # ... other categories ...
    
    # Save to file
    output_path = Path("data/core_tasks.json")
    with open(output_path, 'w') as f:
        json.dump(all_cases, f, indent=2)
    
    return all_cases
```

**Usage**:
```bash
# Template-based (current)
python scripts/generate_all_data.py

# LLM-based (with API key)
export OPENAI_API_KEY=sk-...
python scripts/generate_all_data.py
```

---

## 📊 Interview Talking Points

### Current Approach (Template-Based)

**What to say**:
> "Currently, we use template-based generation with variations for speed and reproducibility. This generates 1,500 test cases in under a second with zero API costs, which is ideal for CI/CD. The templates cover the most common scenarios and provide consistent baseline testing."

**Follow-up if asked about limitations**:
> "We recognize this approach has limited diversity. For production, I'd recommend upgrading to LLM-based generation using GPT-4 or Claude to create more realistic, varied test cases. The hybrid approach—80% templates, 20% LLM—would balance cost and realism."

### If You Implement LLM Generation

**What to say**:
> "We use a hybrid approach: template-based generation for bulk test cases (fast, free, consistent) and GPT-4 for edge cases and adversarial examples (realistic, diverse). This gives us 1,500 test cases that are both comprehensive and realistic, while keeping costs under $0.01 per full generation. The LLM-generated cases include natural language variations, typos, and unexpected phrasings that better match real user behavior."

**Technical depth**:
> "We use structured output with JSON mode to ensure consistent parsing, temperature=0.9 for diversity, and few-shot prompting with real customer queries. For adversarial testing, we specifically prompt for ambiguous pronouns, multiple intents, and missing context to stress-test the agent's robustness."

---

## ✅ Action Items

### To Upgrade (Recommended for Interviews)

1. **Add LLM generation for edge cases** (~2 hours):
   - Create `generate_llm_helper.py`
   - Add `generate_*_llm()` functions to each dataset
   - Keep templates as fallback

2. **Document the approach** (~30 minutes):
   - Add this doc to your repo
   - Update README with generation methods
   - Add cost analysis

3. **Add to dashboard** (~1 hour):
   - Show generation method in Coverage Matrix
   - Display "LLM-generated: 300 / 1500"
   - Add toggle for regeneration

### Interview Prep

- Read this document
- Understand pros/cons of each approach
- Be ready to explain why templates are sufficient for now
- Know how you'd upgrade (hybrid approach)

---

## 📚 Additional Resources

### Tools & Libraries
- **OpenAI API**: https://platform.openai.com/docs
- **Anthropic Claude**: https://www.anthropic.com/api
- **Gretel.ai**: https://gretel.ai
- **Faker**: https://faker.readthedocs.io
- **LangChain**: For complex generation pipelines

### Reading
- ["Synthetic Data Generation with LLMs"](https://arxiv.org/abs/2303.04360)
- OpenAI Cookbook: [Text generation best practices](https://cookbook.openai.com/)
- ["Evaluating LLMs with Synthetic Data"](https://www.deeplearning.ai/)

---

**Created**: December 2024  
**Status**: v2.0 uses templates; LLM upgrade recommended  
**Impact**: High (interview showcase opportunity)  
**Effort**: 2-4 hours to implement hybrid approach
