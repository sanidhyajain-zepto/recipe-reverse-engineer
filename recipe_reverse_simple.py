#!/usr/bin/env python3
"""
Simple Recipe Reverse Engineer - No external dependencies
Uses web scraping without special libraries
"""

import sys
import json
import re
import argparse
import urllib.request
import urllib.parse
from typing import List, Dict, Optional


class SimpleRecipeReverseEngineer:
    def __init__(self):
        self.ingredient_keywords = [
            'ingredient', 'items needed', 'you will need', 'required',
            'shopping list', 'buy', 'get', 'need', 'use', 'add',
            'salt', 'sugar', 'oil', 'onion', 'garlic', 'ginger',
            'tomato', 'spice', 'powder', 'cumin', 'turmeric', 'chili',
            'pepper', 'flour', 'rice', 'dal', 'poha', 'vegetable'
        ]
    
    def search_youtube_simple(self, dish_name: str) -> Optional[str]:
        """Get YouTube search URL (user can open manually)"""
        query = f"{dish_name} recipe"
        encoded_query = urllib.parse.quote(query)
        url = f"https://www.youtube.com/results?search_query={encoded_query}"
        return url
    
    def extract_ingredients_from_text(self, text: str) -> List[str]:
        """Extract ingredients from any text"""
        if not text:
            return []
        
        ingredients = []
        text_lower = text.lower()
        
        # Find ingredient section
        ingredient_section = ""
        for keyword in self.ingredient_keywords[:5]:  # First 5 are section markers
            pattern = rf'{keyword}[:\s]+(.*?)(?:\n\n|\n[A-Z]|$)'
            match = re.search(pattern, text_lower, re.IGNORECASE | re.DOTALL)
            if match:
                ingredient_section = match.group(1)
                break
        
        if not ingredient_section:
            ingredient_section = text
        
        # Extract lines
        lines = ingredient_section.split('\n')
        for line in lines:
            line = line.strip()
            if not line or len(line) < 3:
                continue
            
            # Skip non-ingredient lines
            skip_words = ['subscribe', 'like', 'share', 'comment', 'video', 'channel', 'recipe', 'method', 'instructions', 'watch', 'click']
            if any(skip in line.lower() for skip in skip_words):
                continue
            
            # Check for ingredient patterns
            has_quantity = any(char.isdigit() for char in line)
            has_unit = any(word in line.lower() for word in ['gram', 'kg', 'cup', 'tsp', 'tbsp', 'ml', 'piece', 'whole', 'chopped', 'sliced', 'diced', 'g', 'mg'])
            has_ingredient_word = any(word in line.lower() for word in self.ingredient_keywords[5:])  # Skip section markers
            
            if (has_quantity or has_unit or has_ingredient_word) and len(line) < 100:
                # Clean up
                ingredient = re.sub(r'^\d+\.\s*', '', line)
                ingredient = re.sub(r'^[-•*]\s*', '', ingredient)
                ingredient = ingredient.strip()
                
                if ingredient and ingredient not in ingredients:
                    ingredients.append(ingredient)
        
        return ingredients[:30]
    
    def generate_shopping_list(self, dish_name: str, manual_ingredients: Optional[str] = None) -> Dict:
        """Generate shopping list - can accept manual input"""
        print(f"\n{'='*60}")
        print(f"🍳 Recipe Reverse Engineer - {dish_name.title()}")
        print(f"{'='*60}\n")
        
        if manual_ingredients:
            ingredients = self.extract_ingredients_from_text(manual_ingredients)
        else:
            # Provide instructions for manual entry
            print("📝 Please provide the recipe text (description or ingredients list):")
            print("   (Paste the text and press Enter twice to finish)\n")
            
            lines = []
            empty_count = 0
            while True:
                try:
                    line = input()
                    if not line.strip():
                        empty_count += 1
                        if empty_count >= 2:
                            break
                    else:
                        empty_count = 0
                        lines.append(line)
                except (EOFError, KeyboardInterrupt):
                    break
            
            text = '\n'.join(lines)
            ingredients = self.extract_ingredients_from_text(text)
        
        # Get YouTube search URL
        search_url = self.search_youtube_simple(dish_name)
        
        return {
            'dish': dish_name,
            'youtube_search': search_url,
            'ingredients': ingredients,
            'total_items': len(ingredients)
        }


def main():
    parser = argparse.ArgumentParser(
        description='Simple recipe reverse engineer (no external dependencies)',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=""
Examples:
  python recipe_reverse_simple.py "indori poha"
  python recipe_reverse_simple.py "indori poha" --json
  python recipe_reverse_simple.py "indori poha" --input recipe.txt
        """
    )
    
    parser.add_argument('dish', help='Name of the dish')
    parser.add_argument('--json', action='store_true', help='Output in JSON format')
    parser.add_argument('--input', '-i', help='Read recipe text from file')
    parser.add_argument('--output', '-o', help='Save output to file')
    
    args = parser.parse_args()
    
    engineer = SimpleRecipeReverseEngineer()
    
    # Read from file if provided
    manual_text = None
    if args.input:
        try:
            with open(args.input, 'r', encoding='utf-8') as f:
                manual_text = f.read()
        except Exception as e:
            print(f"Error reading file: {e}", file=sys.stderr)
            sys.exit(1)
    
    result = engineer.generate_shopping_list(args.dish, manual_text)
    
    # Display results
    print(f"\n{'='*60}")
    print("🛒 SHOPPING LIST")
    print(f"{'='*60}\n")
    
    if result.get('ingredients'):
        for i, ingredient in enumerate(result['ingredients'], 1):
            print(f"{i:2d}. {ingredient}")
        
        print(f"\n✅ Total items: {result['total_items']}")
    else:
        print("❌ No ingredients extracted.")
        print("   Try providing recipe text manually or use the full version with YouTube API.")
    
    print(f"\n🔍 YouTube Search: {result['youtube_search']}")
    
    # Output JSON if requested
    if args.json or args.output:
        output_json = json.dumps(result, indent=2, ensure_ascii=False)
        
        if args.output:
            with open(args.output, 'w', encoding='utf-8') as f:
                f.write(output_json)
            print(f"\n💾 Saved to: {args.output}")
        else:
            print(f"\n{output_json}")
    
    print(f"\n{'='*60}\n")


if __name__ == '__main__':
    main()
