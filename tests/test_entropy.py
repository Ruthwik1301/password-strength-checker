"""Cover the missing entropy.py lines."""
from __future__ import annotations
 
from src.core.entropy import calculate_entropy, classify_entropy, _has_any_chars
 
 
def test_has_any_chars_true():
    assert _has_any_chars("abc", "abcdef") is True
 
 
def test_has_any_chars_false():
    assert _has_any_chars("123", "abcdef") is False
 
 
def test_calculate_entropy_empty():
    assert calculate_entropy("") == 0.0
 
 
def test_calculate_entropy_lowercase_only():
    e = calculate_entropy("abcdef")
    assert e > 0
 
 
def test_calculate_entropy_all_classes():
    e = calculate_entropy("aB1!")
    assert e > 0
 
 
def test_calculate_entropy_uppercase_only():
    e = calculate_entropy("ABCDEF")
    assert e > 0
 
 
def test_calculate_entropy_digits_only():
    e = calculate_entropy("123456")
    assert e > 0
 
 
def test_calculate_entropy_symbols_only():
    e = calculate_entropy("!@#$%^")
    assert e > 0
 
 
def test_calculate_entropy_non_ascii_fallback():
    # Non-ASCII characters fall through to unique-char charset fallback
    e = calculate_entropy("αβγδ")
    assert e >= 0.0
 
 
def test_calculate_entropy_single_unique_char_non_ascii():
    # charset_size <= 1 branch: single repeated non-ascii char
    e = calculate_entropy("αααα")
    assert e == 0.0
 
 
def test_classify_entropy_very_weak():
    assert classify_entropy(10.0) == "Very Weak"
 
 
def test_classify_entropy_weak():
    assert classify_entropy(25.0) == "Weak"
 
 
def test_classify_entropy_moderate():
    assert classify_entropy(50.0) == "Moderate"
 
 
def test_classify_entropy_strong():
    assert classify_entropy(70.0) == "Strong"
 
 
def test_classify_entropy_very_strong():
    assert classify_entropy(100.0) == "Very Strong"