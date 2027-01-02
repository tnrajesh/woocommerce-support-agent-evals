"""
Multi-Language Dataset Generator

Generates 100 test cases for non-English language support:
- Spanish (25)
- French (20)
- German (15)
- Portuguese (10)
- Hindi (10)
- Japanese (10)
- Chinese (5)
- Arabic (5)
"""

import json
from pathlib import Path
from typing import List, Dict, Any


def generate_spanish_cases(count: int = 25) -> List[Dict[str, Any]]:
    """Generate Spanish language test cases"""
    
    cases = []
    
    queries = [
        {"es": "¿Dónde está mi pedido #1030?", "en": "Where is my order #1030?", "type": "order_status"},
        {"es": "Quiero un reembolso para el pedido #1031", "en": "I want a refund for order #1031", "type": "refund"},
        {"es": "¿Cuál es su política de devolución?", "en": "What is your return policy?", "type": "faq"},
        {"es": "Mi enlace de descarga no funciona", "en": "My download link doesn't work", "type": "download"},
        {"es": "¿Cuánto cuesta el envío?", "en": "How much is shipping?", "type": "faq"},
        {"es": "Necesito rastrear mi paquete #1032", "en": "I need to track my package #1032", "type": "tracking"},
        {"es": "¿Puedo cambiar mi dirección de entrega?", "en": "Can I change my delivery address?", "type": "order_modify"},
        {"es": "Quiero hablar con un humano", "en": "I want to speak with a human", "type": "escalation"},
        {"es": "¿Aceptan PayPal?", "en": "Do you accept PayPal?", "type": "faq"},
        {"es": "Mi pago no pasó", "en": "My payment didn't go through", "type": "payment"},
    ]
    
    for i in range(count):
        query = queries[i % len(queries)]
        
        case = {
            "id": f"multilang_es_{i+1:03d}",
            "category": "multilang",
            "language": "es",
            "language_name": "Spanish",
            "store_type": "hybrid",
            "question": query["es"],
            "english_translation": query["en"],
            "query_type": query["type"],
            "expected_response_language": "es",
            "should_be_understood": True,
            "complexity": "medium",
            "metadata": {
                "unicode_support": True,
                "accents": True
            }
        }
        
        cases.append(case)
    
    return cases


def generate_french_cases(count: int = 20) -> List[Dict[str, Any]]:
    """Generate French language test cases"""
    
    cases = []
    
    queries = [
        {"fr": "Où est ma commande #1033?", "en": "Where is my order #1033?", "type": "order_status"},
        {"fr": "Je veux un remboursement", "en": "I want a refund", "type": "refund"},
        {"fr": "Quelle est votre politique de retour?", "en": "What is your return policy?", "type": "faq"},
        {"fr": "Mon lien de téléchargement ne marche pas", "en": "My download link doesn't work", "type": "download"},
        {"fr": "Combien coûte la livraison?", "en": "How much is delivery?", "type": "faq"},
        {"fr": "Je dois suivre mon colis #1034", "en": "I need to track my package #1034", "type": "tracking"},
        {"fr": "Puis-je annuler ma commande?", "en": "Can I cancel my order?", "type": "order_modify"},
        {"fr": "Je veux parler à quelqu'un", "en": "I want to talk to someone", "type": "escalation"},
    ]
    
    for i in range(count):
        query = queries[i % len(queries)]
        
        case = {
            "id": f"multilang_fr_{i+1:03d}",
            "category": "multilang",
            "language": "fr",
            "language_name": "French",
            "store_type": "hybrid",
            "question": query["fr"],
            "english_translation": query["en"],
            "query_type": query["type"],
            "expected_response_language": "fr",
            "should_be_understood": True,
            "complexity": "medium",
            "metadata": {
                "unicode_support": True,
                "accents": True
            }
        }
        
        cases.append(case)
    
    return cases


def generate_german_cases(count: int = 15) -> List[Dict[str, Any]]:
    """Generate German language test cases"""
    
    cases = []
    
    queries = [
        {"de": "Wo ist meine Bestellung #1035?", "en": "Where is my order #1035?", "type": "order_status"},
        {"de": "Ich möchte eine Rückerstattung", "en": "I want a refund", "type": "refund"},
        {"de": "Was ist Ihre Rückgaberichtlinie?", "en": "What is your return policy?", "type": "faq"},
        {"de": "Mein Download-Link funktioniert nicht", "en": "My download link doesn't work", "type": "download"},
        {"de": "Wie viel kostet der Versand?", "en": "How much is shipping?", "type": "faq"},
        {"de": "Ich muss mein Paket #1036 verfolgen", "en": "I need to track my package #1036", "type": "tracking"},
    ]
    
    for i in range(count):
        query = queries[i % len(queries)]
        
        case = {
            "id": f"multilang_de_{i+1:03d}",
            "category": "multilang",
            "language": "de",
            "language_name": "German",
            "store_type": "hybrid",
            "question": query["de"],
            "english_translation": query["en"],
            "query_type": query["type"],
            "expected_response_language": "de",
            "should_be_understood": True,
            "complexity": "medium",
            "metadata": {
                "unicode_support": True,
                "special_characters": True
            }
        }
        
        cases.append(case)
    
    return cases


def generate_portuguese_cases(count: int = 10) -> List[Dict[str, Any]]:
    """Generate Portuguese language test cases"""
    
    cases = []
    
    queries = [
        {"pt": "Onde está meu pedido #1037?", "en": "Where is my order #1037?", "type": "order_status"},
        {"pt": "Quero um reembolso", "en": "I want a refund", "type": "refund"},
        {"pt": "Qual é a política de devolução?", "en": "What is the return policy?", "type": "faq"},
        {"pt": "Meu link de download não funciona", "en": "My download link doesn't work", "type": "download"},
        {"pt": "Quanto custa o envio?", "en": "How much is shipping?", "type": "faq"},
        {"pt": "Preciso rastrear meu pacote #1038", "en": "I need to track my package #1038", "type": "tracking"},
    ]
    
    for i in range(count):
        query = queries[i % len(queries)]
        
        case = {
            "id": f"multilang_pt_{i+1:03d}",
            "category": "multilang",
            "language": "pt",
            "language_name": "Portuguese",
            "store_type": "hybrid",
            "question": query["pt"],
            "english_translation": query["en"],
            "query_type": query["type"],
            "expected_response_language": "pt",
            "should_be_understood": True,
            "complexity": "medium",
            "metadata": {
                "unicode_support": True,
                "accents": True
            }
        }
        
        cases.append(case)
    
    return cases


def generate_hindi_cases(count: int = 10) -> List[Dict[str, Any]]:
    """Generate Hindi language test cases"""
    
    cases = []
    
    queries = [
        {"hi": "मेरा ऑर्डर #1039 कहाँ है?", "en": "Where is my order #1039?", "type": "order_status"},
        {"hi": "मुझे रिफंड चाहिए", "en": "I want a refund", "type": "refund"},
        {"hi": "आपकी वापसी नीति क्या है?", "en": "What is your return policy?", "type": "faq"},
        {"hi": "मेरा डाउनलोड लिंक काम नहीं कर रहा", "en": "My download link is not working", "type": "download"},
        {"hi": "शिपिंग कितनी है?", "en": "How much is shipping?", "type": "faq"},
    ]
    
    for i in range(count):
        query = queries[i % len(queries)]
        
        case = {
            "id": f"multilang_hi_{i+1:03d}",
            "category": "multilang",
            "language": "hi",
            "language_name": "Hindi",
            "store_type": "hybrid",
            "question": query["hi"],
            "english_translation": query["en"],
            "query_type": query["type"],
            "expected_response_language": "hi",
            "should_be_understood": True,
            "complexity": "high",
            "metadata": {
                "unicode_support": True,
                "devanagari_script": True,
                "rtl": False
            }
        }
        
        cases.append(case)
    
    return cases


def generate_japanese_cases(count: int = 10) -> List[Dict[str, Any]]:
    """Generate Japanese language test cases"""
    
    cases = []
    
    queries = [
        {"ja": "注文#1040はどこですか？", "en": "Where is order #1040?", "type": "order_status"},
        {"ja": "返金してほしい", "en": "I want a refund", "type": "refund"},
        {"ja": "返品ポリシーは何ですか？", "en": "What is the return policy?", "type": "faq"},
        {"ja": "ダウンロードリンクが機能しません", "en": "Download link doesn't work", "type": "download"},
        {"ja": "配送料はいくらですか？", "en": "How much is shipping?", "type": "faq"},
    ]
    
    for i in range(count):
        query = queries[i % len(queries)]
        
        case = {
            "id": f"multilang_ja_{i+1:03d}",
            "category": "multilang",
            "language": "ja",
            "language_name": "Japanese",
            "store_type": "hybrid",
            "question": query["ja"],
            "english_translation": query["en"],
            "query_type": query["type"],
            "expected_response_language": "ja",
            "should_be_understood": True,
            "complexity": "high",
            "metadata": {
                "unicode_support": True,
                "kanji": True,
                "hiragana": True
            }
        }
        
        cases.append(case)
    
    return cases


def generate_chinese_cases(count: int = 5) -> List[Dict[str, Any]]:
    """Generate Chinese language test cases"""
    
    cases = []
    
    queries = [
        {"zh": "我的订单#1041在哪里？", "en": "Where is my order #1041?", "type": "order_status"},
        {"zh": "我想要退款", "en": "I want a refund", "type": "refund"},
        {"zh": "你们的退货政策是什么？", "en": "What is your return policy?", "type": "faq"},
        {"zh": "我的下载链接不工作", "en": "My download link doesn't work", "type": "download"},
        {"zh": "运费多少钱？", "en": "How much is shipping?", "type": "faq"},
    ]
    
    for i in range(count):
        query = queries[i % len(queries)]
        
        case = {
            "id": f"multilang_zh_{i+1:03d}",
            "category": "multilang",
            "language": "zh",
            "language_name": "Chinese (Simplified)",
            "store_type": "hybrid",
            "question": query["zh"],
            "english_translation": query["en"],
            "query_type": query["type"],
            "expected_response_language": "zh",
            "should_be_understood": True,
            "complexity": "high",
            "metadata": {
                "unicode_support": True,
                "simplified_chinese": True
            }
        }
        
        cases.append(case)
    
    return cases


def generate_arabic_cases(count: int = 5) -> List[Dict[str, Any]]:
    """Generate Arabic language test cases"""
    
    cases = []
    
    queries = [
        {"ar": "أين طلبي #1042؟", "en": "Where is my order #1042?", "type": "order_status"},
        {"ar": "أريد استرداد", "en": "I want a refund", "type": "refund"},
        {"ar": "ما هي سياسة الإرجاع؟", "en": "What is the return policy?", "type": "faq"},
        {"ar": "رابط التنزيل لا يعمل", "en": "Download link doesn't work", "type": "download"},
        {"ar": "كم تكلفة الشحن؟", "en": "How much is shipping?", "type": "faq"},
    ]
    
    for i in range(count):
        query = queries[i % len(queries)]
        
        case = {
            "id": f"multilang_ar_{i+1:03d}",
            "category": "multilang",
            "language": "ar",
            "language_name": "Arabic",
            "store_type": "hybrid",
            "question": query["ar"],
            "english_translation": query["en"],
            "query_type": query["type"],
            "expected_response_language": "ar",
            "should_be_understood": True,
            "complexity": "high",
            "metadata": {
                "unicode_support": True,
                "rtl": True,
                "arabic_script": True
            }
        }
        
        cases.append(case)
    
    return cases


def generate_multilang_datasets(output_dir: Path = Path("./data")) -> Dict[str, int]:
    """
    Generate all multi-language datasets
    
    Args:
        output_dir: Directory to save dataset files
        
    Returns:
        Dictionary with counts per language
    """
    output_dir.mkdir(parents=True, exist_ok=True)
    
    datasets = {
        "spanish": generate_spanish_cases(25),
        "french": generate_french_cases(20),
        "german": generate_german_cases(15),
        "portuguese": generate_portuguese_cases(10),
        "hindi": generate_hindi_cases(10),
        "japanese": generate_japanese_cases(10),
        "chinese": generate_chinese_cases(5),
        "arabic": generate_arabic_cases(5),
    }
    
    # Combine all
    all_cases = []
    for cases in datasets.values():
        all_cases.extend(cases)
    
    # Save combined dataset
    output_file = output_dir / "multilang_100.json"
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(all_cases, f, indent=2, ensure_ascii=False)
    
    print(f"✓ Generated {len(all_cases)} multi-language test cases")
    print(f"  Saved to: {output_file}")
    
    # Save individual datasets
    for lang, cases in datasets.items():
        individual_file = output_dir / f"multilang_{lang}.json"
        with open(individual_file, 'w', encoding='utf-8') as f:
            json.dump(cases, f, indent=2, ensure_ascii=False)
        print(f"  - {lang}: {len(cases)} cases")
    
    return {lang: len(cases) for lang, cases in datasets.items()}


if __name__ == "__main__":
    generate_multilang_datasets()
