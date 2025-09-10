"""
Configuration file for Loamaji Converter
"""

from pathlib import Path

# File paths
DATA_DIR = Path("../data")
KAUTIAN_PATH = DATA_DIR / "kautian.ods"
DICTIONARY_PATH = DATA_DIR / "dict_concised_2014_20250626.xlsx"
FREQUENCY_PATH = DATA_DIR / "freq.txt"

# Output settings
OUTPUT_FILE = "loamaji_conversion_results.txt"
OUTPUT_FORMAT = "tsv"  # "tsv" or "detailed"

# Conversion rules
TONE_MAP = {
    "1": "",      # 注音一聲 (no tone mark)
    "2": "ˋ",     # 注音四聲
    "3": "ˇ",     # 注音三聲
    "4": "ˇ",     # 注音輕聲優先 / 注音三聲
    "5": "ˊ",     # 注音二聲
    "6": "",      # don't care
    "7": "",      # 注音一聲 (no tone mark)
    "8": "ˇ",     # 注音三聲
}

TONE_MARKERS = {
    "5": ('âêîôû', '\u0302'),
    "2": ('áéíóúḿń', '\u0301'),
    "3": ('àèìòùǹ', '\u0300'),
    "7": ('āēīōū', '\u0304'),
    "6": ('ǎěǐǒǔň', '\u0306'),
    "9": ('űő', '\u030B')
}

# Fallback alternatives for zhuyin conversion
CONSONANT_ALTERNATIVES = {
    'ㄗ': ['ㄐ', 'ㄓ'],
    'ㄘ': ['ㄑ', 'ㄔ'],
    'ㄙ': ['ㄒ', 'ㄕ'],
    'ㄣ': ['ㄥ'],
    'ㄜ': ['ㄛ'],
    'ㄡ': ['ㄛ'],
    # 'ㄨㄥ': ['ㄥ'],
}

# Final pattern mappings (order matters - more specific first)
FINAL_PATTERNS = [
    ("ang", "ㄤ"),
    ("iong", "ㄩㄥ"),
    ("ong", "ㄨㄥ"),
    ("om", "ㄨㄥ"),
    ("ai", "ㄞ"),
    ("au", "ㄠ"),
    ("am", "ㄢ"),
    ("an", "ㄢ"),
    ("ok", "ㄡ"),
    ("op", "ㄡ"),
    ("ng", "ㄥ"),
    ("n", "ㄣ"),
    ("m", "ㄣ"),
]

# Two-character consonant mappings
TWO_CHAR_CONSONANTS = {
    "ph": "ㄆ", 
    "th": "ㄊ", 
    "kh": "ㄎ",
    "ts": "ㄗ", 
    "ng": "ㄋ", 
    "oo": "ㄡ",
    "si": "ㄒㄧ"
}

# Single character mappings
SINGLE_CHAR_CONSONANTS = {
    "a": "ㄚ", "i": "ㄧ", "u": "ㄨ", "e": "ㄟ", "o": "ㄜ",
    "p": "ㄅ", "m": "ㄇ", "b": "ㄇ", "t": "ㄉ", "n": "ㄋ",
    "l": "ㄌ", "k": "ㄍ", "s": "ㄙ", "j": "ㄖ", "h": "ㄏ"
}

# Processing options
ENABLE_FALLBACK = True
ENABLE_FREQUENCY_RANKING = True
VERBOSE_OUTPUT = True
