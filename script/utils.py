"""
Utility functions for the Loamaji Converter
"""

import unicodedata
from typing import Dict, List


def normalize_syllable(syllable: str) -> str:
    """Remove tone markers from syllable to get base form."""
    # Normalize to NFD (decomposed form) to separate diacritical marks
    normalized = unicodedata.normalize('NFD', syllable)
    # Remove combining diacritical marks
    base = ''.join(c for c in normalized if not unicodedata.combining(c))
    return base


def detect_tone(syllable: str, tone_markers: Dict) -> str:
    """Detect tone number from syllable with diacritical marks."""
    syllable_lower = syllable.lower()
    tone = "1"
    
    # Check stop consonants first
    if syllable_lower.endswith(('p', 't', 'k', 'h')):
        tone = "8" if '\u030D' in syllable_lower else "4"
    
    # Check tone markers
    for t, (chars, combining) in tone_markers.items():
        if any(c in syllable_lower for c in chars) or combining in syllable_lower:
            tone = t
            break
    
    return tone


def preprocess_syllable(syllable: str) -> tuple[str, bool]:
    """Apply preprocessing rules to remove suffixes beforehand."""
    had_nn = False
    
    # Remove all -nn(h) suffixes first and track if we had them
    while syllable.endswith('nnh') or syllable.endswith('nn'):
        if syllable.endswith('nnh'):
            syllable = syllable[:-3]
            had_nn = True
        elif syllable.endswith('nn'):
            syllable = syllable[:-2]
            had_nn = True
    
    # Remove all -h suffixes
    while syllable.endswith('h') and len(syllable) > 1:
        syllable = syllable[:-1]
    
    return syllable, had_nn


def load_frequency_ranking(freq_path: str) -> Dict[str, int]:
    """Load character frequency ranking from freq.txt."""
    freq_ranking = {}
    try:
        with open(freq_path, 'r', encoding='utf-8') as f:
            for rank, line in enumerate(f, 1):
                char = line.strip()
                if char and len(char) == 1:  # Only single characters
                    freq_ranking[char] = rank
    except FileNotFoundError:
        print(f"Warning: {freq_path} not found, frequency ranking disabled")
    return freq_ranking


def generate_zhuyin_alternatives(zhuyin: str, consonant_alternatives: Dict) -> List[str]:
    """Generate alternative zhuyin pronunciations for fallback matching."""
    if not zhuyin:
        return []
    
    alternatives = []
    
    # Try each consonant alternative
    for original, alts in consonant_alternatives.items():
        if zhuyin.startswith(original):
            for alt in alts:
                alternative = alt + zhuyin[1:]  # Replace first character
                alternatives.append(alternative)
    
    return alternatives


def format_statistics(results: List[Dict]) -> str:
    """Format conversion statistics as a string."""
    total = len(results)
    hanji_found = sum(1 for r in results if r['hanji'] is not None)
    zhuyin_fallback = total - hanji_found
    fallback_used = sum(1 for r in results if r['used_fallback'])
    
    stats = []
    stats.append(f"Total processed: {total} entries")
    stats.append(f"Hanji found: {hanji_found} ({hanji_found/total*100:.1f}%)")
    stats.append(f"Zhuyin fallback: {zhuyin_fallback} ({zhuyin_fallback/total*100:.1f}%)")
    stats.append(f"Alternative zhuyin used: {fallback_used} ({fallback_used/total*100:.1f}%)")
    
    return "\n".join(stats)
