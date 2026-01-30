#!/usr/bin/env python3
"""
Recipe Reverse Engineer - CLI Tool
Extracts ingredients from best-rated YouTube recipe videos
"""

import sys
import json
import re
import argparse
from typing import List, Dict, Optional
from urllib.parse import quote

try:
    from youtubesearchpython import VideosSearch
    from youtube_transcript_api import YouTubeTranscriptApi
    import requests
    from bs4 import BeautifulSoup
except ImportError:
    print("ERROR: Required packages not installed.")
    print("Please install: pip install youtubesearchpython youtube-transcript-api requests beautifulsoup4")
    sys.exit(1)


class RecipeReverseEngineer:
    def __init__(self):
        self.ingredient_patterns = [
            r'\d+\s*(?:tsp|tbsp|cup|cups|gram|grams|kg|ml|l|piece|pieces|pcs|whole|halves)\s+[\w\s]+',
            r'[\w\s]+(?:\s+\d+\s*(?:tsp|tbsp|cup|cups|gram|grams|kg|ml|l))?',
        ]
        
    def search_youtube(self, dish_name: str, max_results: int = 5) -> List[Dict]:
        """Search YouTube for recipe videos and return top results"""
        print(f"🔍 Searching YouTube for: '{dish_name}'...")
        
        search_query = f"{dish_name} recipe"
        videos_search = VideosSearch(search_query, limit=max_results)
        results = videos_search.result()
        
        videos = []
        for item in results.get('result', []):
            video_id = item.get('id', '')
            title = item.get('title', '')
            views = item.get('viewCount', {}).get('text', '0')
            duration = item.get('duration', '')
            link = item.get('link', '')
            
            # Extract view count as number for sorting
            view_count = self._parse_views(views)
            
            videos.append({
                'id': video_id,
                'title': title,
                'views': views,
                'view_count': view_count,
                'duration': duration,
                'link': link
            })
        
        # Sort by view count (best rated = most views)
        videos.sort(key=lambda x: x['view_count'], reverse=True)
        
        return videos
    
    def _parse_views(self, views_str: str) -> int:
        """Parse view count string to integer"""
        if not views_str:
            return 0
        
        # Remove commas and extract number
        views_str = views_str.replace(',', '').replace(' views', '').replace(' view', '')
        
        # Handle K, M, B suffixes
        multiplier = 1
        if 'K' in views_str.upper():
            multiplier = 1000
            views_str = views_str.upper().replace('K', '')
        elif 'M' in views_str.upper():
            multiplier = 1000000
            views_str = views_str.upper().replace('M', '')
        elif 'B' in views_str.upper():
            multiplier = 1000000000
            views_str = views_str.upper().replace('B', '')
        
        try:
            return int(float(views_str) * multiplier)
        except:
            return 0
    
    def get_video_description(self, video_id: str) -> Optional[str]:
        """Get video description from YouTube"""
        try:
            url = f"https://www.youtube.com/watch?v={video_id}"
            response = requests.get(url, timeout=10)
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # Try to find description in meta tags or script tags
            description_meta = soup.find('meta', {'name': 'description'})
            if description_meta:
                return description_meta.get('content', '')
            
            # Try to extract from JSON-LD
            scripts = soup.find_all('script', type='application/ld+json')
            for script in scripts:
                try:
                    data = json.loads(script.string)
                    if isinstance(data, dict) and 'description' in data:
                        return data['description']
                except:
                    continue
            
            return None
        except Exception as e:
            print(f"⚠️  Warning: Could not fetch description: {e}")
            return None
    
    def get_video_transcript(self, video_id: str) -> Optional[str]:
        """Get video transcript if available"""
        try:
            transcript_list = YouTubeTranscriptApi.list_transcripts(video_id)
            
            # Try to get English transcript first
            try:
                transcript = transcript_list.find_transcript(['en'])
                text = ' '.join([item['text'] for item in transcript.fetch()])
                return text
            except:
                # Try any available transcript
                for transcript in transcript_list:
                    text = ' '.join([item['text'] for item in transcript.fetch()])
                    return text
            
            return None
        except Exception as e:
            return None
    
    def extract_ingredients(self, text: str) -> List[str]:
        """Extract ingredients from text using pattern matching"""
        if not text:
            return []
        
        ingredients = []
        text_lower = text.lower()
        
        # Common ingredient keywords
        ingredient_keywords = [
            'ingredient', 'items needed', 'you will need', 'required',
            'shopping list', 'buy', 'get', 'need', 'use', 'add'
        ]
        
        # Find ingredient section
        ingredient_section = ""
        for keyword in ingredient_keywords:
            pattern = rf'{keyword}[:\s]+(.*?)(?:\n\n|\n[A-Z]|$)'
            match = re.search(pattern, text_lower, re.IGNORECASE | re.DOTALL)
            if match:
                ingredient_section = match.group(1)
                break
        
        if not ingredient_section:
            # If no section found, search entire text
            ingredient_section = text
        
        # Extract lines that look like ingredients
        lines = ingredient_section.split('\n')
        for line in lines:
            line = line.strip()
            if not line or len(line) < 3:
                continue
            
            # Skip lines that are clearly not ingredients
            if any(skip in line.lower() for skip in ['subscribe', 'like', 'share', 'comment', 'video', 'channel', 'recipe', 'method', 'instructions']):
                continue
            
            # Check if line contains ingredient-like patterns
            if any(char.isdigit() for char in line) or any(word in line.lower() for word in ['gram', 'kg', 'cup', 'tsp', 'tbsp', 'ml', 'piece', 'whole', 'chopped', 'sliced', 'diced']):
                # Clean up the ingredient
                ingredient = re.sub(r'^\d+\.\s*', '', line)  # Remove numbering
                ingredient = re.sub(r'^[-•*]\s*', '', ingredient)  # Remove bullets
                ingredient = ingredient.strip()
                
                if ingredient and ingredient not in ingredients:
                    ingredients.append(ingredient)
            elif len(line.split()) <= 5 and len(line) < 50:  # Short lines might be ingredients
                ingredient = re.sub(r'^\d+\.\s*', '', line)
                ingredient = re.sub(r'^[-•*]\s*', '', ingredient)
                ingredient = ingredient.strip()
                
                if ingredient and ingredient not in ingredients:
                    ingredients.append(ingredient)
        
        return ingredients[:30]  # Limit to 30 ingredients
    
    def reverse_engineer_recipe(self, dish_name: str) -> Dict:
        """Main function to reverse engineer recipe from YouTube"""
        print(f"\n{'='*60}")
        print(f"🍳 Recipe Reverse Engineer - {dish_name.title()}")
        print(f"{'='*60}\n")
        
        # Search YouTube
        videos = self.search_youtube(dish_name)
        
        if not videos:
            return {
                'error': 'No videos found',
                'dish': dish_name,
                'ingredients': []
            }
        
        print(f"📹 Found {len(videos)} videos. Analyzing top-rated video...\n")
        
        # Get best video (highest views)
        best_video = videos[0]
        print(f"🎥 Best Video: {best_video['title']}")
        print(f"   Views: {best_video['views']}")
        print(f"   Duration: {best_video['duration']}")
        print(f"   Link: {best_video['link']}\n")
        
        # Try to get ingredients from description
        print("📝 Extracting recipe information...")
        description = self.get_video_description(best_video['id'])
        transcript = self.get_video_transcript(best_video['id'])
        
        # Combine description and transcript
        full_text = ""
        if description:
            full_text += description + "\n\n"
        if transcript:
            full_text += transcript
        
        # Extract ingredients
        ingredients = self.extract_ingredients(full_text)
        
        # If no ingredients found, try a more aggressive approach
        if not ingredients and full_text:
            print("⚠️  Using fallback extraction method...")
            # Look for common ingredient patterns in the text
            lines = full_text.split('\n')
            for line in lines:
                line = line.strip()
                if len(line) > 5 and len(line) < 100:
                    if any(word in line.lower() for word in ['salt', 'sugar', 'oil', 'onion', 'garlic', 'ginger', 'tomato', 'spice', 'powder', 'cumin', 'turmeric', 'chili', 'pepper', 'flour', 'rice', 'dal', 'poha', 'vegetable', 'fruit']):
                        if line not in ingredients:
                            ingredients.append(line)
        
        return {
            'dish': dish_name,
            'video': {
                'title': best_video['title'],
                'views': best_video['views'],
                'link': best_video['link'],
                'duration': best_video['duration']
            },
            'ingredients': ingredients,
            'total_items': len(ingredients)
        }


def main():
    parser = argparse.ArgumentParser(
        description='Reverse engineer recipe ingredients from YouTube videos',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=""
Examples:
  python recipe_reverse_engineer.py "indori poha"
  python recipe_reverse_engineer.py "chicken biryani" --json
  python recipe_reverse_engineer.py "pasta carbonara" --output shopping_list.json
        """
    )
    
    parser.add_argument('dish', help='Name of the dish to reverse engineer')
    parser.add_argument('--json', action='store_true', help='Output in JSON format')
    parser.add_argument('--output', '-o', help='Save output to file')
    
    args = parser.parse_args()
    
    # Create reverse engineer instance
    engineer = RecipeReverseEngineer()
    
    # Reverse engineer the recipe
    result = engineer.reverse_engineer_recipe(args.dish)
    
    # Display results
    print(f"\n{'='*60}")
    print("🛒 SHOPPING LIST")
    print(f"{'='*60}\n")
    
    if result.get('ingredients'):
        for i, ingredient in enumerate(result['ingredients'], 1):
            print(f"{i:2d}. {ingredient}")
        
        print(f"\n✅ Total items: {result['total_items']}")
    else:
        print("❌ Could not extract ingredients automatically.")
        print(f"   Please check the video manually: {result['video']['link']}")
    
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
