#!/usr/bin/env python3
"""
Loamaji to Hanji/Zhuyin Converter

This script converts Taiwanese Loamaji (romanization) to Traditional Chinese characters
or Zhuyin phonetic symbols, with fallback mechanisms and frequency-based character selection.
"""

import pandas as pd
import re
from typing import Dict, List, Tuple, Optional
from pathlib import Path
import config
import utils
import sys


class LoamajiConverter:
    """Main converter class for Loamaji to Hanji/Zhuyin conversion."""
    
    def __init__(self, 
                 kautian_path: Optional[str] = None,
                 dict_path: Optional[str] = None, 
                 freq_path: Optional[str] = None):
        """Initialize the converter with data file paths."""
        self.kautian_path = Path(kautian_path) if kautian_path else config.KAUTIAN_PATH
        self.dict_path = Path(dict_path) if dict_path else config.DICTIONARY_PATH
        self.freq_path = Path(freq_path) if freq_path else config.FREQUENCY_PATH
        
        # Data containers
        self.dictionary_df = None
        self.frequency_ranking = {}
        
        # Load conversion rules from config
        self.tone_map = config.TONE_MAP
        self.tone_markers = config.TONE_MARKERS
        self.consonant_alternatives = config.CONSONANT_ALTERNATIVES
    
    def load_data(self) -> None:
        """Load all required data files."""
        print("Loading data files...", file=sys.stderr)
        self.dictionary_df = self._load_dictionary()
        self.frequency_ranking = self._load_frequency_ranking()
        print(f"✓ Dictionary loaded: {len(self.dictionary_df)} entries", file=sys.stderr)
        print(f"✓ Frequency ranking loaded: {len(self.frequency_ranking)} characters", file=sys.stderr)
    
    def _load_dictionary(self) -> pd.DataFrame:
        """Load the mandarin dictionary."""
        return pd.read_excel(self.dict_path, sheet_name='辭典匯出 (5)')
    
    def _load_frequency_ranking(self) -> Dict[str, int]:
        """Load character frequency ranking from freq.txt."""
        return utils.load_frequency_ranking(str(self.freq_path))
    
    def detect_tone(self, syllable: str) -> str:
        """Detect tone number from syllable with diacritical marks."""
        return utils.detect_tone(syllable, self.tone_markers)
    
    def normalize_syllable(self, syllable: str) -> str:
        """Remove tone markers from syllable to get base form."""
        return utils.normalize_syllable(syllable)
    
    def preprocess_syllable(self, syllable: str) -> Tuple[str, bool]:
        """Apply preprocessing rules to remove suffixes beforehand."""
        return utils.preprocess_syllable(syllable)
    
    def handle_final_patterns(self, base: str) -> Tuple[str, str]:
        """Handle final patterns and return (remaining_base, final_sound)."""
        # First remove ignored final consonants: -p, -t, -k
        if base.endswith(('p', 't', 'k')) and len(base) > 1:
            base = base[:-1]
        
        # Handle specific final patterns in order of specificity
        for pattern, sound in config.FINAL_PATTERNS:
            if base.endswith(pattern):
                return base[:-len(pattern)], sound
        
        return base, ""
    
    def convert_initial_consonants(self, initial_part: str) -> str:
        """Convert initial consonants and clusters to zhuyin."""
        result = ""
        i = 0
        
        while i < len(initial_part):
            # Check for four-character combinations first
            if i < len(initial_part) - 3 and initial_part[i:i+4] == "tshi":
                result += "ㄑ"
                i += 3
                continue
            
            # Check for three-character combinations
            if i < len(initial_part) - 2:
                three_char = initial_part[i:i+3]
                if three_char == "tsi":
                    result += "ㄐㄧ"
                    i += 3
                    continue
                elif three_char == "tsh":
                    result += "ㄘ"
                    i += 3
                    continue
            
            # Check for two-character combinations
            if i < len(initial_part) - 1:
                two_char = initial_part[i:i+2]
                
                if two_char in config.TWO_CHAR_CONSONANTS:
                    result += config.TWO_CHAR_CONSONANTS[two_char]
                    i += 2
                    continue
            
            # Single character conversions
            char = initial_part[i]
            
            if char in config.SINGLE_CHAR_CONSONANTS:
                result += config.SINGLE_CHAR_CONSONANTS[char]
            # Skip 'g' as it's 不見
            
            i += 1
        
        return result
    
    def loamaji_to_zhuyin(self, syllable: str) -> str:
        """Convert loamaji syllable to zhuyin according to conversion rules."""
        if not syllable or syllable.isdigit():
            return ""
        
        # Detect tone first
        tone = self.detect_tone(syllable.lower())
        
        # Get base syllable without tone markers and apply preprocessing
        base = self.normalize_syllable(syllable.lower())
        base, had_nn = self.preprocess_syllable(base)
        
        # Handle final patterns first
        initial_part, final_sound = self.handle_final_patterns(base)
        
        # If we had -nn and no final sound was detected, add default ㄣ
        # (commented out based on user's modifications)
        # if had_nn and not final_sound:
        #     final_sound = "ㄣ"
        
        # Convert initial consonants
        result = self.convert_initial_consonants(initial_part)
        
        # Add final sound
        result += final_sound
        
        # Add tone mark
        if result and tone in self.tone_map:
            result += self.tone_map[tone]
        
        return result
    
    def generate_zhuyin_alternatives(self, zhuyin: str) -> List[str]:
        """Generate alternative zhuyin pronunciations for fallback matching."""
        return utils.generate_zhuyin_alternatives(zhuyin, self.consonant_alternatives)
    
    def find_character_by_zhuyin(self, zhuyin: str, use_fallback: bool = True) -> Optional[str]:
        """Find single hanji character that matches zhuyin, prioritizing by frequency."""
        if not zhuyin:
            return None
        
        def search_for_match(search_zhuyin: str) -> Optional[str]:
            """Helper function to search for a match with given zhuyin."""
            # Filter for single characters only
            single_chars = self.dictionary_df[self.dictionary_df['字詞名'].str.len() == 1].copy()
            
            # Match zhuyin
            matches = single_chars[single_chars['注音一式'] == search_zhuyin]
            
            if matches.empty:
                return None
            
            # FIRST PRIORITY: Try to find characters with single pronunciation only
            single_pronunciation_chars = []
            multiple_pronunciation_chars = []
            
            for char in matches['字詞名'].unique():
                # Get all pronunciations for this character from the entire dictionary
                char_pronunciations = single_chars[single_chars['字詞名'] == char]['注音一式'].unique()
                
                if len(char_pronunciations) == 1:
                    single_pronunciation_chars.append(char)
                else:
                    multiple_pronunciation_chars.append(char)
            
            # Choose from single pronunciation characters first
            candidates = single_pronunciation_chars if single_pronunciation_chars else multiple_pronunciation_chars
            
            if not candidates:
                return None
            
            # Choose most frequent character if frequency ranking available
            if self.frequency_ranking:
                ranked_chars = []
                for char in candidates:
                    rank = self.frequency_ranking.get(char, float('inf'))
                    ranked_chars.append((rank, char))
                
                ranked_chars.sort(key=lambda x: x[0])  # Sort by frequency
                return ranked_chars[0][1]  # Return most frequent character
            
            return candidates[0]
        
        # Try the original zhuyin first
        result = search_for_match(zhuyin)
        if result or not use_fallback:
            return result
        
        # Try alternatives if fallback enabled
        alternatives = self.generate_zhuyin_alternatives(zhuyin)
        for alt_zhuyin in alternatives:
            result = search_for_match(alt_zhuyin)
            if result:
                return result
        
        return None
    
    def find_best_match(self, zhuyin: str) -> Tuple[Optional[str], str]:
        """Find the best hanji match, trying alternatives if needed."""
        if not zhuyin:
            return None, zhuyin
        
        # Try original zhuyin first
        hanji = self.find_character_by_zhuyin(zhuyin, use_fallback=False)
        if hanji:
            return hanji, zhuyin
        
        # Try alternatives
        alternatives = self.generate_zhuyin_alternatives(zhuyin)
        for alt_zhuyin in alternatives:
            hanji = self.find_character_by_zhuyin(alt_zhuyin, use_fallback=False)
            if hanji:
                return hanji, alt_zhuyin
        
        return None, zhuyin
    
    def process_loamaji_list(self) -> List[Dict]:
        """Process the complete loamaji list and return results."""
        # Load loamaji data
        print("Loading loamaji data...", file=sys.stderr)
        loamaji_df = pd.read_excel(self.kautian_path, sheet_name='羅馬字清單', engine='odf')
        loamaji_list = loamaji_df['羅馬字'].tolist()
        print(f"✓ Loaded {len(loamaji_list)} loamaji entries", file=sys.stderr)
        
        results = []
        fallback_count = 0
        
        print("\nProcessing entries...", file=sys.stderr)
        for loamaji in loamaji_list:
            if pd.isna(loamaji) or str(loamaji).strip() == "":
                continue
                
            loamaji_str = str(loamaji).strip()
            
            # Convert to zhuyin
            original_zhuyin = self.loamaji_to_zhuyin(loamaji_str)
            
            # Find best hanji match
            hanji, matched_zhuyin = self.find_best_match(original_zhuyin)
            
            # Track fallback usage
            used_fallback = matched_zhuyin != original_zhuyin
            if used_fallback:
                fallback_count += 1
            
            # Determine output
            output = hanji if hanji else original_zhuyin
            if output == "": continue
            
            # Store result
            results.append({
                'loamaji': loamaji_str,
                'original_zhuyin': original_zhuyin,
                'matched_zhuyin': matched_zhuyin,
                'hanji': hanji,
                'output': output,
                'used_fallback': used_fallback
            })
            
            # Generate output in specified format
            tone = self.detect_tone(loamaji_str)
            normalized_loamaji = self.normalize_syllable(loamaji_str)
            formatted_loamaji = normalized_loamaji + tone
            print(f"{output}\t{formatted_loamaji}\t1", file=sys.stdout)
        
        print(f"\n✓ Processed {len(results)} entries", file=sys.stderr)
        print(f"✓ Fallback mechanism used {fallback_count} times", file=sys.stderr)
        
        return results
    
    # def save_results(self, results: List[Dict], filename: Optional[str] = None) -> None:
    #     """Save results to a text file with statistics."""
    #     if filename is None:
    #         filename = config.OUTPUT_FILE
            
    #     with open(filename, 'w', encoding='utf-8') as f:
    #         f.write("Loamaji -> Original Zhuyin -> Output (Hanji or Zhuyin fallback)\n")
    #         f.write("=" * 70 + "\n\n")
            
    #         for result in results:
    #             original_zhuyin = result['original_zhuyin']
    #             matched_zhuyin = result['matched_zhuyin']
    #             output = result['output']
    #             used_fallback = result['used_fallback']
                
    #             if used_fallback:
    #                 f.write(f"{result['loamaji']} -> {original_zhuyin} -> {output} "
    #                        f"(fallback: {original_zhuyin} -> {matched_zhuyin})\n")
    #             else:
    #                 f.write(f"{result['loamaji']} -> {original_zhuyin} -> {output}\n")
            
    #         # Statistics
    #         f.write(f"\n\nStatistics:\n")
    #         f.write(utils.format_statistics(results))
        
    #     print(f"✓ Results saved to {filename}", file=sys.stderr)


YAML_HEADER = """
# Rime dictionary
# encoding: utf-8

---
name: huakana
version: "1.0.0"
sort: by_weight
use_preset_vocabulary: false
...
"""

def main():
    """Main function to run the converter."""
    print(YAML_HEADER.strip())
    
    # Initialize converter
    converter = LoamajiConverter()
    
    # Load data
    converter.load_data()
    
    # Process loamaji list
    results = converter.process_loamaji_list()
    
    # Save results
    # converter.save_results(results)
    
    print("\n=== Conversion Complete ===", file=sys.stderr)


if __name__ == "__main__":
    main()
