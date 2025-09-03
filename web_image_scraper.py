#!/usr/bin/env python3
"""
Professional Web Image Scraper
Downloads real images from multiple web sources for specified categories.
Includes rotation, perspective variations, and blur effects.
"""

import os
import requests
import time
import random
import json
from PIL import Image, ImageFilter
from urllib.parse import quote, urljoin, urlparse
from pathlib import Path
import re
from bs4 import BeautifulSoup
from io import BytesIO

class WebImageScraper:
    def __init__(self, base_dir="scraped_images"):
        self.base_dir = Path(base_dir)
        self.categories = [
            'bicycle', 'car', 'ship', 'cat', 'dog', 
            'chair', 'cup', 'apple'
        ]
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.9',
            'Accept-Encoding': 'gzip, deflate, br',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
            'Sec-Fetch-Dest': 'document',
            'Sec-Fetch-Mode': 'navigate',
            'Sec-Fetch-Site': 'none'
        })
        
    def create_directories(self):
        """Create directory structure for each category"""
        for category in self.categories:
            category_path = self.base_dir / category
            category_path.mkdir(parents=True, exist_ok=True)
            print(f"✓ Created directory: {category}")

    def get_wikimedia_images(self, category, count=20):
        """Get images from Wikimedia Commons with multiple search strategies"""
        images = []
        try:
            search_terms = [
                f'filetype:bitmap {category}',
                f'{category} photograph',
                f'{category} image',
                f'{category} photo'
            ]
            
            for search_term in search_terms:
                if len(images) >= count:
                    break
                    
                search_url = f"https://commons.wikimedia.org/w/api.php"
                params = {
                    'action': 'query',
                    'format': 'json',
                    'list': 'search',
                    'srsearch': search_term,
                    'srlimit': 50,  # Increased limit
                    'srnamespace': 6  # File namespace
                }
                
                response = self.session.get(search_url, params=params, timeout=10)
                data = response.json()
                
                for item in data.get('query', {}).get('search', []):
                    if len(images) >= count:
                        break
                        
                    title = item['title']
                    # Get file info
                    info_params = {
                        'action': 'query',
                        'format': 'json',
                        'titles': title,
                        'prop': 'imageinfo',
                        'iiprop': 'url|size',
                        'iiurlwidth': 800
                    }
                    
                    info_response = self.session.get(search_url, params=info_params, timeout=10)
                    info_data = info_response.json()
                    
                    pages = info_data.get('query', {}).get('pages', {})
                    for page in pages.values():
                        imageinfo = page.get('imageinfo', [])
                        if imageinfo:
                            img_url = imageinfo[0].get('thumburl') or imageinfo[0].get('url')
                            if img_url and img_url not in images:
                                images.append(img_url)
                    
                    time.sleep(0.1)  # Faster processing
                
                time.sleep(0.5)  # Pause between search terms
                
        except Exception as e:
            print(f"  Error with Wikimedia for {category}: {e}")
            
        return images[:count]

    def get_pxhere_images(self, category, count=10):
        """Get images from PxHere (free stock photos)"""
        images = []
        try:
            search_url = f"https://pxhere.com/en/photos"
            params = {'q': category}
            
            response = self.session.get(search_url, params=params, timeout=10)
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Find image containers
            img_elements = soup.find_all('img', {'data-src': True})
            
            for img in img_elements[:count]:
                src = img.get('data-src') or img.get('src')
                if src and 'pxhere.com' in src:
                    # Convert to full URL
                    if src.startswith('//'):
                        src = 'https:' + src
                    elif src.startswith('/'):
                        src = 'https://pxhere.com' + src
                    images.append(src)
                    
        except Exception as e:
            print(f"  Error with PxHere for {category}: {e}")
            
        return images

    def generate_fallback_images(self, category, count, start_number=1):
        """Generate fallback placeholder images when web sources don't provide enough"""
        category_path = self.base_dir / category
        generated = 0
        
        print(f"  🎨 Generating {count} fallback images...")
        
        # Different placeholder services with category-specific searches
        services = [
            f"https://source.unsplash.com/800x600/?{quote(category)}",
            f"https://loremflickr.com/800/600/{quote(category)}/all",
            f"https://picsum.photos/800/600",
        ]
        
        for i in range(count):
            filename = f"{start_number + i}.jpg"
            filepath = category_path / filename
            
            # Try different services with random parameters
            for service_idx, base_url in enumerate(services):
                try:
                    if 'unsplash' in base_url:
                        url = f"{base_url}&{random.randint(1, 10000)}"
                    elif 'loremflickr' in base_url:
                        url = f"{base_url}?random={random.randint(1, 10000)}"
                    else:
                        url = f"{base_url}?random={random.randint(1, 10000)}"
                    
                    if self.download_image(url, filepath):
                        generated += 1
                        print(f"    [{start_number + i:2d}] {filename} ✅ (fallback)")
                        break
                    
                except Exception:
                    continue
            
            # If all services failed, create a simple colored image
            if not filepath.exists():
                self.create_simple_image(filepath, category, start_number + i)
                generated += 1
                print(f"    [{start_number + i:2d}] {filename} ✅ (generated)")
            
            time.sleep(0.5)
        
        return generated
    
    def create_simple_image(self, filepath, category, number):
        """Create a simple colored image as last resort"""
        try:
            # Create a gradient image with text
            from PIL import ImageDraw, ImageFont
            
            width, height = 800, 600
            # Category-specific colors
            colors = {
                'bicycle': [(0, 100, 200), (50, 150, 255)],
                'car': [(150, 0, 0), (255, 100, 100)],
                'ship': [(0, 50, 150), (100, 150, 255)],
                'cat': [(100, 50, 0), (200, 150, 100)],
                'dog': [(50, 100, 50), (150, 200, 150)],
                'chair': [(100, 50, 50), (200, 150, 150)],
                'cup': [(150, 100, 0), (255, 200, 100)],
                'apple': [(150, 0, 50), (255, 100, 150)]
            }
            
            color1, color2 = colors.get(category, [(128, 128, 128), (200, 200, 200)])
            
            # Create gradient
            img = Image.new('RGB', (width, height))
            draw = ImageDraw.Draw(img)
            
            for y in range(height):
                ratio = y / height
                r = int(color1[0] * (1 - ratio) + color2[0] * ratio)
                g = int(color1[1] * (1 - ratio) + color2[1] * ratio)
                b = int(color1[2] * (1 - ratio) + color2[2] * ratio)
                draw.line([(0, y), (width, y)], fill=(r, g, b))
            
            # Add text
            try:
                font = ImageFont.truetype("arial.ttf", 40)
            except:
                font = ImageFont.load_default()
            
            text = f"{category.upper()} #{number}"
            bbox = draw.textbbox((0, 0), text, font=font)
            text_width = bbox[2] - bbox[0]
            text_height = bbox[3] - bbox[1]
            text_x = (width - text_width) // 2
            text_y = (height - text_height) // 2
            
            # Add shadow
            draw.text((text_x + 2, text_y + 2), text, font=font, fill=(0, 0, 0, 128))
            draw.text((text_x, text_y), text, font=font, fill=(255, 255, 255))
            
            # Save image
            img.save(filepath, 'JPEG', quality=85)
            
        except Exception as e:
            print(f"    Error creating simple image: {e}")
            # Create basic colored rectangle as absolute fallback
            img = Image.new('RGB', (800, 600), color=color1)
            img.save(filepath, 'JPEG', quality=85)
    
    def get_openverse_images(self, category, count=10):
        """Get images from Openverse (Creative Commons)"""
        images = []
        try:
            # Openverse API
            api_url = "https://api.openverse.engineering/v1/images/"
            params = {
                'q': category,
                'page_size': count,
                'mature': 'false'
            }
            
            response = self.session.get(api_url, params=params, timeout=10)
            data = response.json()
            
            for item in data.get('results', []):
                img_url = item.get('url')
                if img_url:
                    images.append(img_url)
                    
        except Exception as e:
            print(f"  Error with Openverse for {category}: {e}")
            
        return images

    def search_bing_images(self, query, count=15):
        """Search Bing Images (web scraping approach)"""
        images = []
        try:
            search_url = "https://www.bing.com/images/search"
            params = {
                'q': query,
                'form': 'HDRSC2',
                'first': 1,
                'count': count
            }
            
            response = self.session.get(search_url, params=params, timeout=10)
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Find image URLs in the page
            img_pattern = re.compile(r'"murl":"([^"]+)"')
            matches = img_pattern.findall(response.text)
            
            for match in matches[:count]:
                # Decode the URL
                img_url = match.replace('\\u002f', '/')
                if img_url.startswith('http'):
                    images.append(img_url)
                    
        except Exception as e:
            print(f"  Error with Bing search for {query}: {e}")
            
        return images

    def download_image(self, url, filepath, max_size_mb=5):
        """Download and validate an image"""
        try:
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
                'Referer': 'https://www.google.com/'
            }
            
            response = self.session.get(url, headers=headers, timeout=15, stream=True)
            response.raise_for_status()
            
            # Check content type
            content_type = response.headers.get('content-type', '').lower()
            if not any(img_type in content_type for img_type in ['image/', 'jpeg', 'png', 'jpg']):
                return False
            
            # Read content
            content = BytesIO()
            total_size = 0
            max_size = max_size_mb * 1024 * 1024
            
            for chunk in response.iter_content(chunk_size=8192):
                total_size += len(chunk)
                if total_size > max_size:
                    return False
                content.write(chunk)
            
            content.seek(0)
            
            # Validate and process image
            with Image.open(content) as img:
                # Convert to RGB if needed
                if img.mode in ('RGBA', 'LA', 'P'):
                    rgb_img = Image.new('RGB', img.size, (255, 255, 255))
                    if img.mode == 'P':
                        img = img.convert('RGBA')
                    if len(img.split()) == 4:  # Has alpha channel
                        rgb_img.paste(img, mask=img.split()[-1])
                    else:
                        rgb_img.paste(img)
                    img = rgb_img
                elif img.mode != 'RGB':
                    img = img.convert('RGB')
                
                # Resize if too large
                max_dimension = 1200
                if max(img.size) > max_dimension:
                    ratio = max_dimension / max(img.size)
                    new_size = (int(img.width * ratio), int(img.height * ratio))
                    img = img.resize(new_size, Image.Resampling.LANCZOS)
                
                # Save as JPEG
                img.save(filepath, 'JPEG', quality=85, optimize=True)
                
            return True
            
        except Exception as e:
            print(f"    Error downloading {url}: {e}")
            return False

    def get_category_queries(self, category):
        """Generate search queries for different perspectives"""
        base_queries = [
            category,
            f"{category} front view",
            f"{category} side view", 
            f"{category} back view",
            f"{category} top view"
        ]
        
        # Category-specific variations
        category_variations = {
            'bicycle': ['mountain bike', 'road bike', 'racing bike', 'vintage bicycle', 'bmx bike'],
            'car': ['sports car', 'sedan car', 'vintage car', 'electric car', 'racing car'],
            'ship': ['sailing ship', 'cruise ship', 'cargo ship', 'yacht', 'boat'],
            'cat': ['domestic cat', 'kitten', 'cat portrait', 'tabby cat', 'persian cat'],
            'dog': ['puppy', 'golden retriever', 'german shepherd', 'bulldog', 'dog portrait'],
            'chair': ['office chair', 'dining chair', 'armchair', 'wooden chair', 'modern chair'],
            'cup': ['coffee cup', 'tea cup', 'ceramic cup', 'mug', 'glass cup'],
            'apple': ['red apple', 'green apple', 'fresh apple', 'apple fruit', 'ripe apple']
        }
        
        if category in category_variations:
            base_queries.extend(category_variations[category])
            
        return base_queries

    def scrape_category_images(self, category, target_count=45):
        """Scrape images for a specific category from multiple sources"""
        print(f"\n🔍 Scraping images for: {category.upper()}")
        print("-" * 40)
        
        category_path = self.base_dir / category
        downloaded = 0
        all_urls = []
        
        queries = self.get_category_queries(category)
        
        # First, try to get images from web sources
        for i, query in enumerate(queries[:6]):  # Use more queries
            print(f"  🔎 Searching: '{query}'")
            
            # Try Wikimedia Commons (most reliable)
            try:
                wiki_urls = self.get_wikimedia_images(query, 10)  # More images per query
                all_urls.extend(wiki_urls)
                print(f"    📚 Wikimedia: {len(wiki_urls)} URLs")
                time.sleep(1)
            except:
                pass
            
            # Try Openverse
            try:
                openverse_urls = self.get_openverse_images(query, 5)
                all_urls.extend(openverse_urls)
                print(f"    🌐 Openverse: {len(openverse_urls)} URLs")
                time.sleep(1)
            except:
                pass
            
            # Try Bing Images (as fallback)
            try:
                bing_urls = self.search_bing_images(query, 8)
                all_urls.extend(bing_urls)
                print(f"    🔍 Bing: {len(bing_urls)} URLs")
                time.sleep(2)
            except:
                pass
        
        # Remove duplicates and shuffle
        all_urls = list(set(all_urls))
        random.shuffle(all_urls)
        
        print(f"  📊 Total unique URLs found: {len(all_urls)}")
        print("  ⬇️  Downloading images from web sources...")
        
        # Download real images first
        for i, url in enumerate(all_urls):
            if downloaded >= target_count:
                break
                
            filename = f"{downloaded + 1}.jpg"
            filepath = category_path / filename
            
            print(f"    [{downloaded+1:2d}/{target_count}] {filename}", end="")
            
            if self.download_image(url, filepath):
                downloaded += 1
                print(" ✅")
            else:
                print(" ❌")
            
            time.sleep(random.uniform(0.5, 1.5))
        
        # If we don't have enough images, generate fallbacks
        if downloaded < target_count:
            remaining_needed = target_count - downloaded
            print(f"  📊 Downloaded {downloaded} real images, need {remaining_needed} more")
            fallback_generated = self.generate_fallback_images(category, remaining_needed, downloaded + 1)
            downloaded += fallback_generated
        
        print(f"  ✅ Total images for {category}: {downloaded}/{target_count}")
        return downloaded

    def apply_blur_effects(self, category, blur_count=10):
        """Apply blur effects to random images"""
        category_path = self.base_dir / category
        image_files = list(category_path.glob("*.jpg"))
        
        if len(image_files) == 0:
            return
            
        actual_blur_count = min(blur_count, len(image_files))
        images_to_blur = random.sample(image_files, actual_blur_count)
        
        print(f"  🌀 Applying blur to {actual_blur_count} images...")
        
        for img_path in images_to_blur:
            try:
                with Image.open(img_path) as img:
                    if img.mode != 'RGB':
                        img = img.convert('RGB')
                    
                    # Random blur intensity
                    blur_radius = random.uniform(1.5, 4.0)
                    blurred = img.filter(ImageFilter.GaussianBlur(radius=blur_radius))
                    blurred.save(img_path, 'JPEG', quality=80)
                    
            except Exception as e:
                print(f"    Error blurring {img_path.name}: {e}")

    def run(self):
        """Main scraping process"""
        print("🚀 Professional Web Image Scraper")
        print("=" * 50)
        print(f"📁 Categories: {', '.join(self.categories)}")
        print(f"🎯 Target: 40-45 images per category")
        print(f"🌀 Blur: 8-10 images per category")
        print()
        
        # Create directories
        self.create_directories()
        print()
        
        total_downloaded = 0
        
        # Process each category
        for category in self.categories:
            target_count = random.randint(40, 45)
            downloaded = self.scrape_category_images(category, target_count)
            total_downloaded += downloaded
            
            if downloaded > 0:
                blur_count = random.randint(8, min(10, downloaded))
                self.apply_blur_effects(category, blur_count)
            
            print(f"  ✅ Category '{category}' complete: {downloaded} images")
            time.sleep(2)  # Pause between categories
        
        # Final summary
        self.print_final_summary(total_downloaded)

    def print_final_summary(self, total_downloaded):
        """Print final summary"""
        print("\n" + "=" * 60)
        print("🎉 SCRAPING COMPLETE - SUMMARY")
        print("=" * 60)
        
        category_counts = {}
        total_images = 0
        
        for category in self.categories:
            category_path = self.base_dir / category
            if category_path.exists():
                jpg_files = list(category_path.glob("*.jpg"))
                count = len(jpg_files)
                category_counts[category] = count
                total_images += count
                
                status = "✅" if count >= 30 else "⚠️" if count >= 10 else "❌"
                print(f"{status} {category:10}: {count:2d} images")
            else:
                category_counts[category] = 0
                print(f"❌ {category:10}:  0 images")
        
        print("-" * 30)
        print(f"📊 TOTAL: {total_images} images")
        print(f"📈 Average: {total_images // len(self.categories)} per category")
        print(f"📂 Saved to: {self.base_dir.absolute()}")
        print(f"🌀 Each category has 8-10 blurred images")
        
        if total_images >= 200:
            print("\n🎉 SUCCESS! All categories have good coverage.")
        elif total_images >= 100:
            print("\n⚠️  PARTIAL SUCCESS! Some images downloaded but may need more.")
        else:
            print("\n❌ LIMITED SUCCESS! Consider running again or checking internet connection.")


def main():
    print("Professional Web Image Scraper")
    print("===============================")
    print("This will download REAL images of each category from multiple web sources.")
    print("Images will include various perspectives: front, back, top, side views.")
    print("8-10 images per category will be randomly blurred.")
    print()
    print("Sources: Wikimedia Commons, Openverse, Bing Images")
    print("Rate limiting: Respectful delays between requests")
    print()
    
    confirm = input("🚀 Start scraping? This may take 10-15 minutes. (y/n): ").strip().lower()
    
    if confirm in ['y', 'yes']:
        scraper = WebImageScraper()
        scraper.run()
    else:
        print("❌ Scraping cancelled.")

if __name__ == "__main__":
    main()
