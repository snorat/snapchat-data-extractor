#!/usr/bin/env python3
"""
Script to extract images from HTML and JSON files
"""

import os
import json
import re
import base64
import urllib.request
import urllib.parse
import zipfile
from datetime import datetime
from file_utils import detect_file_type

def extract_base64_images_from_html(html_file_path, output_dir):
    """Extracts base64-encoded images from HTML files"""
    print(f"\n[INFO] Analyzing {html_file_path}...")
    
    with open(html_file_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Search for base64 images (data:image/...)
    pattern = r'data:image/([^;]+);base64,([^"\'>\s]+)'
    matches = re.findall(pattern, content)
    
    if not matches:
        print(f"   No base64 images found in {html_file_path}")
        return 0
    
    count = 0
    for i, (img_type, base64_data) in enumerate(matches):
        try:
            # Decode the base64 image
            img_data = base64.b64decode(base64_data)
            
            # Determine the extension
            ext = img_type.split('+')[0]  # Remove +xml for SVG
            if ext == 'svg':
                ext = 'svg'
            elif ext not in ['png', 'jpg', 'jpeg', 'gif', 'webp']:
                ext = 'png'  # Default
            
            # Filename
            filename = f"image_{os.path.basename(html_file_path).replace('.html', '')}_{i+1}.{ext}"
            filepath = os.path.join(output_dir, filename)
            
            # Save the image
            with open(filepath, 'wb') as img_file:
                img_file.write(img_data)
            
            print(f"   [OK] Image saved: {filename} ({len(img_data)} bytes)")
            count += 1
        except Exception as e:
            print(f"   [ERROR] Error extracting image {i+1}: {e}")
    
    return count

def extract_image_urls_from_json(json_file_path, output_dir):
    """Extracts image URLs from JSON file"""
    print(f"\n[INFO] Analyzing {json_file_path}...")
    
    with open(json_file_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    urls = []
    
    def find_urls(obj, path=""):
        """Recursive function to find all image URLs"""
        if isinstance(obj, dict):
            for key, value in obj.items():
                if isinstance(key, str) and ('url' in key.lower() or 'link' in key.lower() or 'media' in key.lower()):
                    if isinstance(value, str) and value.startswith('http'):
                        urls.append({
                            'url': value,
                            'key': key,
                            'path': path
                        })
                find_urls(value, f"{path}.{key}" if path else key)
        elif isinstance(obj, list):
            for i, item in enumerate(obj):
                find_urls(item, f"{path}[{i}]")
    
    find_urls(data)
    
    if not urls:
        print(f"   No image URLs found in {json_file_path}")
        return [], 0
    
    print(f"   [OK] {len(urls)} image URL(s) found")
    
    # Save URLs to a text file
    urls_file = os.path.join(output_dir, 'image_urls.txt')
    with open(urls_file, 'w', encoding='utf-8') as f:
        f.write("Image URLs found:\n")
        f.write("=" * 80 + "\n\n")
        for i, url_info in enumerate(urls, 1):
            f.write(f"{i}. {url_info['key']} ({url_info['path']})\n")
            f.write(f"   {url_info['url']}\n\n")
    
    print(f"   [OK] URLs saved to: image_urls.txt")
    
    return urls, len(urls)

def download_image(url, output_path=None, timeout=30):
    """Downloads an image from a URL and returns the data"""
    try:
        req = urllib.request.Request(url)
        req.add_header('User-Agent', 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36')
        
        with urllib.request.urlopen(req, timeout=timeout) as response:
            img_data = response.read()
            
            if output_path:
                with open(output_path, 'wb') as f:
                    f.write(img_data)
            
            return True, img_data
    except Exception as e:
        return False, str(e)

def main():
    # Determine working directory
    script_dir = os.path.dirname(os.path.abspath(__file__))
    output_dir = os.path.join(script_dir, 'extracted_images')
    
    # Create output directory
    os.makedirs(output_dir, exist_ok=True)
    print(f"[INFO] Output directory: {output_dir}\n")
    
    total_base64 = 0
    total_urls = 0
    
    # Process HTML files
    html_files = [
        os.path.join(script_dir, 'index.html'),
        os.path.join(script_dir, 'html', 'faq.html'),
        os.path.join(script_dir, 'html', 'memories_history.html')
    ]
    
    for html_file in html_files:
        if os.path.exists(html_file):
            count = extract_base64_images_from_html(html_file, output_dir)
            total_base64 += count
    
    # Process JSON file
    json_file = os.path.join(script_dir, 'json', 'memories_history.json')
    if os.path.exists(json_file):
        urls, count = extract_image_urls_from_json(json_file, output_dir)
        total_urls = count
        
        # Ask if user wants to download images
        if urls:
            print(f"\n[INFO] Do you want to download images from URLs? (this may take a while)")
            print(f"   URLs are already saved in: {output_dir}/image_urls.txt")
            print(f"\n   To download and compress into ZIP files, use:")
            print(f"   python3 {__file__} --download-zip")
            print(f"\n   To download without ZIP, use:")
            print(f"   python3 {__file__} --download")
    
    # Summary
    print(f"\n{'='*80}")
    print(f"[SUCCESS] Summary:")
    print(f"   - Base64 images extracted: {total_base64}")
    print(f"   - Image URLs found: {total_urls}")
    print(f"   - Files saved in: {output_dir}")
    print(f"{'='*80}\n")

if __name__ == '__main__':
    import sys
    
    if '--download-zip' in sys.argv:
        # Download mode with ZIP compression
        script_dir = os.path.dirname(os.path.abspath(__file__))
        json_file = os.path.join(script_dir, 'json', 'memories_history.json')
        
        if not os.path.exists(json_file):
            print("[ERROR] File memories_history.json not found.")
            sys.exit(1)
        
        # Read directly from JSON to access dates
        print("[INFO] Reading JSON file...")
        with open(json_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        # Extract media with their dates
        media_by_year = {}
        
        def extract_media_with_dates(obj, path=""):
            """Recursive function to extract media with their dates"""
            if isinstance(obj, dict):
                date = None
                media_url = None
                
                # Search for date
                if 'Date' in obj:
                    date_str = obj['Date']
                    # Extract year from "2025-12-18 15:45:33 UTC"
                    try:
                        year = date_str.split('-')[0]
                        date = year
                    except:
                        pass
                
                # Search for media URL
                if 'Media Download Url' in obj:
                    media_url = obj['Media Download Url']
                
                # If we have both, add it
                if date and media_url and media_url.startswith('http'):
                    if date not in media_by_year:
                        media_by_year[date] = []
                    # Also get media type from JSON
                    media_type = obj.get('Media Type', 'Image')
                    media_by_year[date].append({
                        'url': media_url,
                        'date': date_str,
                        'year': date,
                        'media_type': media_type
                    })
                
                # Continue recursion
                for key, value in obj.items():
                    extract_media_with_dates(value, f"{path}.{key}" if path else key)
            elif isinstance(obj, list):
                for i, item in enumerate(obj):
                    extract_media_with_dates(item, f"{path}[{i}]")
        
        extract_media_with_dates(data)
        
        # Organize by year
        if not media_by_year:
            print("[ERROR] No media URLs with dates found.")
            sys.exit(1)
        
        # Display summary by year
        total_media = sum(len(medias) for medias in media_by_year.values())
        print(f"[OK] {total_media} image(s) found across {len(media_by_year)} year(s):\n")
        for year in sorted(media_by_year.keys()):
            print(f"   - {year}: {len(media_by_year[year])} image(s)")
        
        print(f"\n[INFO] Downloading and creating ZIP file per year...\n")
        print(f"[WARNING] Note: This may take a long time ({total_media} images total)")
        print(f"   URLs may require Snapchat authentication.\n")
        
        # Create a ZIP per year
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        zip_files = []
        total_downloaded = 0
        total_failed = 0
        total_size_all = 0
        
        # Process each year
        for year in sorted(media_by_year.keys()):
            media_urls = media_by_year[year]
            print(f"\n[INFO] Year {year} ({len(media_urls)} image(s))")
            print(f"{'='*60}")
            
            # Create ZIP for this year
            zip_filename = os.path.join(script_dir, f'snapchat_images_{year}_{timestamp}.zip')
            zip_files.append(zip_filename)
            
            downloaded = 0
            failed = 0
            total_size = 0
            
            try:
                with zipfile.ZipFile(zip_filename, 'w', zipfile.ZIP_DEFLATED) as zipf:
                    for i, url_info in enumerate(media_urls, 1):
                        url = url_info['url']
                        date_str = url_info['date']
                        
                        # Display progress
                        if i % 50 == 0 or i == 1 or i == len(media_urls):
                            print(f"   [{i}/{len(media_urls)}] Downloading...")
                        
                        # Download the media
                        success, result = download_image(url, timeout=30)
                        
                        if success and isinstance(result, bytes):
                            # Check if it's an embedded ZIP (some Snapchat media are in ZIPs)
                            file_type_detected = detect_file_type(result)
                            
                            # If it's a ZIP, extract the content
                            if file_type_detected == 'zip':
                                extracted_data, extracted_type = extract_from_zip(result)
                                if extracted_data:
                                    result = extracted_data
                                    file_type_detected = extracted_type
                            
                            # Detect the real file type
                            detected_ext = file_type_detected
                            
                            # Use type from JSON if available, otherwise use detected type
                            media_type = url_info.get('media_type', 'Image')
                            if media_type == 'Video' or detected_ext in ['mp4', 'mov']:
                                # For videos, use detected extension (mp4, mov, etc.)
                                ext = detected_ext if detected_ext in ['mp4', 'mov'] else 'mp4'
                                file_type = 'video'
                            else:
                                # For images, use detected extension
                                ext = detected_ext if detected_ext in ['jpg', 'png', 'gif', 'webp'] else 'jpg'
                                file_type = 'image'
                            
                            # Filename in ZIP with date
                            # Format: YYYY-MM-DD_HH-MM-SS_[image|video]_XXXXXX.ext
                            try:
                                date_part = date_str.replace(':', '-').replace(' ', '_').split(' UTC')[0]
                                filename = f"{date_part}_{file_type}_{i:06d}.{ext}"
                            except:
                                filename = f"{file_type}_{i:06d}.{ext}"
                            
                            # Add file to ZIP
                            zipf.writestr(filename, result)
                            downloaded += 1
                            total_size += len(result)
                        else:
                            failed += 1
                            # Add a text file with the error
                            error_msg = f"Error: {result}\nURL: {url}\nDate: {date_str}"
                            zipf.writestr(f"error_{i:06d}.txt", error_msg)
                
                # Display summary for this year
                zip_size = os.path.getsize(zip_filename) / (1024 * 1024)
                print(f"   [OK] ZIP {year} completed: {os.path.basename(zip_filename)}")
                print(f"      - Images: {downloaded}, Failed: {failed}, Size: {zip_size:.2f} MB")
                
                total_downloaded += downloaded
                total_failed += failed
                total_size_all += total_size
                
            except KeyboardInterrupt:
                print(f"\n[WARNING] Interruption detected...")
                if os.path.exists(zip_filename):
                    zip_size = os.path.getsize(zip_filename) / (1024 * 1024)
                    print(f"   [OK] Partial ZIP saved: {os.path.basename(zip_filename)} ({zip_size:.2f} MB)")
                raise
        
        # Display global summary
        print(f"\n{'='*80}")
        print(f"[SUCCESS] Download completed!")
        print(f"   - Images downloaded: {total_downloaded}")
        print(f"   - Failed: {total_failed}")
        print(f"   - ZIP files created: {len(zip_files)}")
        total_zip_size = sum(os.path.getsize(f) for f in zip_files if os.path.exists(f)) / (1024 * 1024)
        print(f"   - Total size: {total_zip_size:.2f} MB")
        print(f"\n   ZIP files by year:")
        for zip_file in zip_files:
            if os.path.exists(zip_file):
                size = os.path.getsize(zip_file) / (1024 * 1024)
                print(f"      - {os.path.basename(zip_file)} ({size:.2f} MB)")
        print(f"{'='*80}\n")
        
    elif '--download' in sys.argv:
        # Download mode
        script_dir = os.path.dirname(os.path.abspath(__file__))
        output_dir = os.path.join(script_dir, 'extracted_images')
        urls_file = os.path.join(output_dir, 'image_urls.txt')
        
        if not os.path.exists(urls_file):
            print("[ERROR] File image_urls.txt not found. Run the script first without --download")
            sys.exit(1)
        
        # Read URLs from file
        urls = []
        with open(urls_file, 'r', encoding='utf-8') as f:
            content = f.read()
            url_pattern = r'https?://[^\s]+'
            urls = re.findall(url_pattern, content)
        
        print(f"[INFO] Downloading {len(urls)} image(s)...\n")
        
        downloaded = 0
        failed = 0
        
        for i, url in enumerate(urls, 1):
            # Determine extension from URL or use .jpg as default
            parsed = urllib.parse.urlparse(url)
            ext = 'jpg'  # Default
            if 'image' in parsed.path or any(x in parsed.path for x in ['.jpg', '.jpeg', '.png', '.gif', '.webp']):
                for e in ['.jpg', '.jpeg', '.png', '.gif', '.webp']:
                    if e in parsed.path:
                        ext = e[1:]  # Remove the dot
                        break
            
            filename = f"downloaded_image_{i}.{ext}"
            filepath = os.path.join(output_dir, filename)
            
            print(f"   [{i}/{len(urls)}] Downloading: {url[:60]}...")
            success, result = download_image(url, filepath)
            
            if success and isinstance(result, bytes):
                print(f"      [OK] Saved: {filename} ({len(result)} bytes)")
                downloaded += 1
            else:
                print(f"      [ERROR] Error: {result}")
                failed += 1
        
        print(f"\n[SUCCESS] Download completed: {downloaded} successful, {failed} failed")
    
    elif '--fix' in sys.argv:
        # Fix mode for existing ZIP files
        script_dir = os.path.dirname(os.path.abspath(__file__))
        
        # Find all ZIP files
        zip_files = [f for f in os.listdir(script_dir) 
                     if f.startswith('snapchat_images_20') and f.endswith('.zip')]
        
        if not zip_files:
            print("[ERROR] No ZIP files found")
            sys.exit(1)
        
        print(f"[INFO] Fixing {len(zip_files)} ZIP file(s)...")
        print("=" * 80)
        
        total_fixed = 0
        total_files = 0
        
        for zip_file in sorted(zip_files):
            zip_path = os.path.join(script_dir, zip_file)
            print(f"\n[INFO] Processing: {os.path.basename(zip_path)}")
            
            temp_zip = zip_path + '.tmp'
            fixed_count = 0
            total_count = 0
            
            try:
                with zipfile.ZipFile(zip_path, 'r') as old_zip:
                    with zipfile.ZipFile(temp_zip, 'w', zipfile.ZIP_DEFLATED) as new_zip:
                        for item in old_zip.infolist():
                            old_name = item.filename
                            
                            # Ignore error files
                            if old_name.startswith('error_'):
                                new_zip.writestr(item, old_zip.read(old_name))
                                continue
                            
                            file_data = old_zip.read(old_name)
                            file_type = detect_file_type(file_data)
                            
                            # If it's an embedded ZIP, extract it
                            if file_type == 'zip':
                                extracted_data, extracted_type = extract_from_zip(file_data)
                                if extracted_data:
                                    file_data = extracted_data
                                    file_type = extracted_type
                            
                            # Fix extension if necessary
                            if old_name.endswith('.jpg') or old_name.endswith('.jpeg'):
                                total_count += 1
                                base_name = old_name.rsplit('.', 1)[0]
                                
                                if file_type in ['mp4', 'mov']:
                                    new_name = base_name.replace('_image_', '_video_') + f'.{file_type}'
                                    fixed_count += 1
                                elif file_type in ['png', 'gif', 'webp']:
                                    new_name = f"{base_name}.{file_type}"
                                    if new_name != old_name:
                                        fixed_count += 1
                                else:
                                    new_name = old_name
                                
                                item.filename = new_name
                                if fixed_count <= 5 and new_name != old_name:
                                    print(f"   [OK] {os.path.basename(old_name)} -> {os.path.basename(new_name)}")
                            else:
                                new_name = old_name
                            
                            new_zip.writestr(item, file_data)
                
                shutil.move(temp_zip, zip_path)
                print(f"   [OK] {fixed_count}/{total_count} file(s) fixed")
                total_fixed += fixed_count
                total_files += total_count
                
            except Exception as e:
                if os.path.exists(temp_zip):
                    os.remove(temp_zip)
                print(f"   [ERROR] Error: {e}")
        
        print(f"\n{'='*80}")
        print(f"[SUCCESS] Fix completed!")
        print(f"   - ZIP files processed: {len(zip_files)}")
        print(f"   - Files fixed: {total_fixed}/{total_files}")
        print(f"{'='*80}\n")
    
    else:
        # Mode normal
        main()

