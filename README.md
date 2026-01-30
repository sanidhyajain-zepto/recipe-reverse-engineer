# Recipe Reverse Engineer 🍳

A powerful CLI tool that extracts ingredients from the best-rated YouTube recipe videos. Perfect for reverse engineering recipes and generating shopping lists!

## 🎯 Features

- 🔍 **Smart YouTube Search** - Finds recipe videos automatically
- 📊 **Best Video Selection** - Picks the highest-rated video (by view count)
- 📝 **Intelligent Extraction** - Extracts ingredients from video descriptions and transcripts
- 🛒 **Shopping List Generation** - Creates clean, organized shopping lists
- 📄 **JSON Output** - Export results in structured JSON format
- 🚀 **Two Versions** - Full-featured and simple (no dependencies)

## 🚀 Quick Start

### Installation

```bash
# Clone the repository
git clone https://github.com/sanidhyajain-zepto/recipe-reverse-engineer.git
cd recipe-reverse-engineer

# Install dependencies (for full version)
pip install -r requirements.txt
```

### Basic Usage

```bash
# Full version (with YouTube API)
python recipe_reverse_engineer.py "indori poha"

# Simple version (no dependencies)
python recipe_reverse_simple.py "indori poha"
```

## 📖 Usage Examples

### Command Line

```bash
# Basic usage
python recipe_reverse_engineer.py "indori poha"

# JSON output
python recipe_reverse_engineer.py "chicken biryani" --json

# Save to file
python recipe_reverse_engineer.py "pasta carbonara" --output shopping_list.json

# Simple version with file input
python recipe_reverse_simple.py "indori poha" --input recipe.txt
```

### Example Output

```
============================================================
🍳 Recipe Reverse Engineer - Indori Poha
============================================================

🔍 Searching YouTube for: 'indori poha'...
📹 Found 5 videos. Analyzing top-rated video...

🎥 Best Video: Indori Poha Recipe | Perfect Breakfast Recipe
   Views: 2.5M views
   Duration: 8:30
   Link: https://www.youtube.com/watch?v=...

📝 Extracting recipe information...

============================================================
🛒 SHOPPING LIST
============================================================

 1. 2 cups poha (flattened rice)
 2. 1 large onion, chopped
 3. 2 green chilies, chopped
 4. 1/2 tsp turmeric powder
 5. 1 tsp mustard seeds
 6. 1 tsp cumin seeds
 7. 2 tbsp oil
 8. Salt to taste
 9. Fresh coriander leaves
10. Lemon juice

✅ Total items: 10
```

## 🛠️ How It Works

1. **Search** - Searches YouTube for recipe videos matching your dish name
2. **Rank** - Sorts videos by view count (best-rated = most views)
3. **Extract** - Fetches video description and transcript
4. **Parse** - Uses intelligent pattern matching to identify ingredients
5. **Output** - Generates a clean, organized shopping list

## 📁 Project Structure

```
recipe-reverse-engineer/
├── recipe_reverse_engineer.py  # Full-featured version
├── recipe_reverse_simple.py    # Simple version (no deps)
├── requirements.txt            # Python dependencies
├── README.md                   # This file
├── .gitignore                  # Git ignore rules
└── test_recipe_tool.sh         # Test script
```

## 🔧 Two Versions

### Full Version (`recipe_reverse_engineer.py`)
- ✅ Automatic YouTube search
- ✅ Video transcript extraction
- ✅ Description parsing
- ⚠️ Requires external dependencies

### Simple Version (`recipe_reverse_simple.py`)
- ✅ No external dependencies
- ✅ Manual text input support
- ✅ File input support
- ⚠️ Requires manual recipe text

## 📦 Dependencies

### Full Version
- `youtubesearchpython` - YouTube search
- `youtube-transcript-api` - Video transcripts
- `requests` - HTTP requests
- `beautifulsoup4` - HTML parsing
- `lxml` - XML/HTML parser

### Simple Version
- No external dependencies (uses only Python standard library)

## 🎨 Integration with Zepto Moments

This tool is perfect for the **Zepto Moments Hackathon**:

### Use Case
1. User enters dish name: "indori poha"
2. Tool extracts ingredients from best YouTube video
3. Map ingredients to Zepto SKU catalog
4. Generate cart with 10-25 items
5. User can edit and add to cart

### API Integration Example

```python
from recipe_reverse_engineer import RecipeReverseEngineer

engineer = RecipeReverseEngineer()
result = engineer.reverse_engineer_recipe("indori poha")

# Map to SKU catalog
ingredients = result['ingredients']
# ... map to your SKU catalog ...
# ... generate cart ...
```

## 🐛 Troubleshooting

### No ingredients extracted?
1. Check the video link provided in output
2. Manually review the video description
3. Try a different dish name or add "recipe" keyword
4. Use the simple version with manual input

### Dependencies not installing?
```bash
pip install --upgrade pip
pip install -r requirements.txt
```

### Video transcript not available?
- Some videos don't have transcripts
- The tool will fall back to description only
- Try a different video or use manual input

## 📝 License

MIT License - Feel free to use for your hackathon project!

## 🤝 Contributing

This is a hackathon project. Feel free to fork and improve!

## 🎯 Roadmap

- [ ] Support for multiple video sources
- [ ] Better ingredient parsing with ML
- [ ] Direct SKU mapping integration
- [ ] Web UI version
- [ ] Recipe step extraction

---

**Made with ❤️ for Zepto Moments Hackathon**