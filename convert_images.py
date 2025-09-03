#!/usr/bin/env python3
"""
JPEG to JPG Converter
Converts all .jpeg files to .jpg format recursively in directories
"""

import os
from PIL import Image
from pathlib import Path

class ImageConverter:
    def __init__(self, base_dir="."):
        self.base_dir = Path(base_dir)
        
    def find_jpeg_files(self):
        """Find all .jpeg files recursively"""
        jpeg_files = []
        
        # Search patterns for JPEG files
        patterns = ['**/*.jpeg', '**/*.JPEG']
        
        for pattern in patterns:
            jpeg_files.extend(list(self.base_dir.glob(pattern)))
        
        # Remove duplicates
        return list(set(jpeg_files))
    
    def convert_jpeg_to_jpg(self, jpeg_file):
        """Convert a single JPEG file to JPG"""
        try:
            # Create new filename with .jpg extension
            jpg_file = jpeg_file.with_suffix('.jpg')
            
            # Open and convert the image
            with Image.open(jpeg_file) as img:
                # Ensure RGB mode for JPG
                if img.mode in ('RGBA', 'LA', 'P'):
                    # Create white background for transparency
                    background = Image.new('RGB', img.size, (255, 255, 255))
                    if img.mode == 'P':
                        img = img.convert('RGBA')
                    if img.mode in ('RGBA', 'LA') and len(img.split()) > 3:
                        background.paste(img, mask=img.split()[-1])
                    else:
                        background.paste(img)
                    img = background
                elif img.mode != 'RGB':
                    img = img.convert('RGB')
                
                # Save as JPG with high quality
                img.save(jpg_file, 'JPEG', quality=95, optimize=True)
            
            # Remove original JPEG file after successful conversion
            jpeg_file.unlink()
            
            return True, jpg_file.name
            
        except Exception as e:
            return False, str(e)
    
    def convert_all(self):
        """Convert all JPEG files to JPG"""
        print("🔍 JPEG to JPG Converter")
        print("=" * 50)
        
        # Find all JPEG files
        jpeg_files = self.find_jpeg_files()
        
        if not jpeg_files:
            print("✅ No .jpeg files found to convert.")
            return
        
        print(f"📁 Found {len(jpeg_files)} .jpeg files to convert")
        print("🔄 Converting files...")
        print("-" * 30)
        
        converted = 0
        failed = 0
        
        for i, jpeg_file in enumerate(jpeg_files, 1):
            print(f"[{i:2d}/{len(jpeg_files)}] {jpeg_file.name}", end=" ")
            
            success, result = self.convert_jpeg_to_jpg(jpeg_file)
            
            if success:
                print(f"✅ -> {result}")
                converted += 1
            else:
                print(f"❌ Error: {result}")
                failed += 1
        
        print("\n" + "=" * 50)
        print("📊 CONVERSION SUMMARY")
        print("=" * 50)
        print(f"✅ Successfully converted: {converted} files")
        print(f"❌ Failed conversions: {failed} files")
        print(f"📁 Total processed: {len(jpeg_files)} files")
        
        if converted > 0:
            print(f"\n🎉 Conversion complete! All .jpeg files converted to .jpg")
        
    def convert_all_formats_to_jpg(self):
        """Convert all image formats to JPG"""
        print("🔍 All Image Formats to JPG Converter")
        print("=" * 50)
        
        # Supported image formats
        formats = ['*.png', '*.PNG', '*.jpeg', '*.JPEG', '*.webp', '*.WEBP', 
                  '*.bmp', '*.BMP', '*.tiff', '*.TIFF', '*.tif', '*.TIF']
        
        all_images = []
        for fmt in formats:
            all_images.extend(list(self.base_dir.glob(f"**/{fmt}")))
        
        # Remove duplicates and filter out existing .jpg files
        image_files = []
        for img in set(all_images):
            if not img.name.lower().endswith('.jpg'):
                image_files.append(img)
        
        if not image_files:
            print("✅ No image files found to convert.")
            return
        
        print(f"📁 Found {len(image_files)} image files to convert to .jpg")
        print("🔄 Converting files...")
        print("-" * 30)
        
        converted = 0
        failed = 0
        
        for i, image_file in enumerate(image_files, 1):
            print(f"[{i:2d}/{len(image_files)}] {image_file.name}", end=" ")
            
            try:
                # Create new filename with .jpg extension
                jpg_file = image_file.with_suffix('.jpg')
                
                # Open and convert the image
                with Image.open(image_file) as img:
                    # Ensure RGB mode for JPG
                    if img.mode in ('RGBA', 'LA', 'P'):
                        # Create white background for transparency
                        background = Image.new('RGB', img.size, (255, 255, 255))
                        if img.mode == 'P':
                            img = img.convert('RGBA')
                        if img.mode in ('RGBA', 'LA') and len(img.split()) > 3:
                            background.paste(img, mask=img.split()[-1])
                        else:
                            background.paste(img)
                        img = background
                    elif img.mode != 'RGB':
                        img = img.convert('RGB')
                    
                    # Save as JPG with high quality
                    img.save(jpg_file, 'JPEG', quality=95, optimize=True)
                
                # Remove original file after successful conversion
                image_file.unlink()
                
                print(f"✅ -> {jpg_file.name}")
                converted += 1
                
            except Exception as e:
                print(f"❌ Error: {e}")
                failed += 1
        
        print("\n" + "=" * 50)
        print("📊 CONVERSION SUMMARY")
        print("=" * 50)
        print(f"✅ Successfully converted: {converted} files")
        print(f"❌ Failed conversions: {failed} files")
        print(f"📁 Total processed: {len(image_files)} files")
        
        if converted > 0:
            print(f"\n🎉 Conversion complete! All image files converted to .jpg")

def main():
    converter = ImageConverter()
    
    print("Image Format Converter")
    print("=" * 40)
    print("Choose conversion type:")
    print("1. Convert only .jpeg files to .jpg")
    print("2. Convert ALL image formats to .jpg (PNG, WEBP, BMP, TIFF, etc.)")
    print("3. Exit")
    
    while True:
        choice = input("\nEnter your choice (1-3): ").strip()
        
        if choice == "1":
            converter.convert_all()
            break
        elif choice == "2":
            converter.convert_all_formats_to_jpg()
            break
        elif choice == "3":
            print("👋 Goodbye!")
            break
        else:
            print("❌ Invalid choice. Please enter 1, 2, or 3.")

if __name__ == "__main__":
    main()
