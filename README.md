# Image Scraper Suite

A comprehensive Python tool to scrape and organize images across multiple categories with automatic blur effects.

## Features

- **8 Categories**: bicycle, car, ship, cat, dog, chair, cup, apple
- **40-45 images per category** with diverse perspectives (front, back, top, side views)
- **Automatic blur effect** applied to 8-10 random images per category
- **Multiple scraping modes**: Sample images for testing or real web scraping
- **Organized folder structure** with automatic directory creation
- **Error handling** and progress tracking

## Quick Start

### Option 1: Windows Batch Setup

```cmd
setup.bat
```

This will automatically install dependencies and provide run instructions.

### Option 2: Manual Setup

```cmd
pip install -r requirements.txt
python run_scraper.py
```

### Option 3: Direct Run

```cmd
# For sample colored images (demo)
python image_scraper.py

# For real web images
python advanced_image_scraper.py
```

## Output Structure

The scraper creates the following directory structure:

```
scraped_images/
├── bicycle/
│   ├── 1.jpg
│   ├── 2.jpg
│   └── ... (40-45 images total)
├── car/
│   ├── 1.jpg
│   ├── 2.jpg
│   └── ... (40-45 images total)
├── ship/
├── cat/
├── dog/
├── chair/
├── cup/
└── apple/
```

## Scraper Versions

### 1. Basic Scraper (`image_scraper.py`)

- Generates colored sample images for demonstration
- Perfect for testing the blur functionality
- Fast and doesn't require internet connection
- Good for understanding the folder structure

### 2. Advanced Scraper (`advanced_image_scraper.py`)

- Downloads real images from web sources
- Uses multiple search queries for diverse perspectives
- Implements respectful scraping with delays
- Handles various image formats and sizes

## Features in Detail

### Image Perspectives

The scraper searches for images with different perspectives:

- Front view, back view, top view, side view
- Close-up shots and full body/object views
- Various angles and perspectives
- Category-specific variations (e.g., mountain bike, sports car)

### Blur Effect

- Randomly selects 8-10 images per category
- Applies Gaussian blur with random intensity (1.5-4.0 radius)
- Preserves image quality while adding variety

### Category Specifics

Each category includes specialized search terms:

- **Bicycle**: mountain bike, road bike, BMX, vintage
- **Car**: sports car, sedan, vintage, electric
- **Ship**: sailing boat, cruise ship, yacht, cargo
- **Animals**: breed variations and poses
- **Objects**: different styles and materials

## Dependencies

- **Pillow**: Image processing and blur effects
- **requests**: HTTP requests for downloading images
- **beautifulsoup4**: HTML parsing for web scraping
- **lxml**: Fast XML/HTML parser

## Configuration

You can modify the following in the script:

- `categories`: Add or remove image categories
- `perspectives`: Customize search perspectives
- Target image count per category (default: 40-45)
- Blur count per category (default: 8-10)
- Image quality and size settings

## Usage Examples

### Interactive Mode

```python
python run_scraper.py
```

Follow the prompts to choose your preferred scraping method.

### Direct Execution

```python
# Create scraper instance
from advanced_image_scraper import AdvancedImageScraper

scraper = AdvancedImageScraper("my_images")
scraper.run()
```

## Error Handling

The scraper includes robust error handling for:

- Network connection issues
- Invalid image formats
- File system permissions
- Large file size limits
- Rate limiting from websites

## Best Practices

1. **Be Respectful**: The scraper includes delays between requests
2. **Check Image Rights**: Ensure you have rights to use downloaded images
3. **Test First**: Use the basic scraper to test functionality
4. **Monitor Output**: Check the console for any error messages

## Troubleshooting

### Common Issues

**"PIL cannot be imported"**

```cmd
pip install Pillow
```

**"requests module not found"**

```cmd
pip install requests
```

**"No images downloaded"**

- Check internet connection
- Some sources may temporarily block requests
- Try running again after a few minutes

**"Permission denied"**

- Run as administrator (Windows) or use sudo (Linux/Mac)
- Check that the destination folder is writable

## Customization

### Adding New Categories

```python
self.categories = [
    'bicycle', 'car', 'ship', 'cat', 'dog',
    'chair', 'cup', 'apple', 'your_new_category'
]
```

### Changing Image Count

```python
target_count = random.randint(50, 60)  # Instead of 40-45
```

### Adjusting Blur Settings

```python
blur_count = random.randint(12, 15)  # Instead of 8-10
blur_radius = random.uniform(2.0, 6.0)  # Stronger blur
```

## Legal Notes

- This tool is for educational and personal use
- Respect website terms of service
- Be mindful of copyright and image licensing
- Consider using royalty-free image sources
- The tool includes delays to be respectful to servers

## Support

If you encounter issues:

1. Check that all dependencies are installed
2. Verify your internet connection
3. Try the basic scraper first to test functionality
4. Check the console output for specific error messages

## License

This project is provided as-is for educational purposes. Please respect image copyrights and website terms of service when using this tool.
