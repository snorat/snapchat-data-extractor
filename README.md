# Snapchat Data Extractor

Python script to extract and download images and videos from your exported Snapchat data.

## Description

This script allows you to:
- Extract base64-encoded images from HTML files
- Extract image URLs from Snapchat JSON files
- Automatically download all images/videos
- Organize media by year in separate ZIP files
- Automatically detect the real file type (images/videos)
- Fix incorrect file extensions

## Installation

No external dependencies required! The script uses only Python 3 standard libraries.

```bash
# Clone the repository
git clone https://github.com/your-username/snapchat-data-extractor.git
cd snapchat-data-extractor
```

## Usage

### 1. Preparation

1. Download your Snapchat data from [Snapchat My Data](https://accounts.snapchat.com/accounts/downloadmydata)
2. Extract the downloaded ZIP file
3. Navigate to the folder containing `index.html` and the `json/` directory

### 2. Extract base64 images

```bash
python3 extract_images.py
```

This command will:
- Extract SVG images encoded in base64 from HTML files
- Extract all image URLs from `json/memories_history.json`
- Save URLs in `extracted_images/image_urls.txt`

### 3. Download and compress

```bash
python3 extract_images.py --download-zip
```

This command will:
- Download all images and videos from URLs
- Create one ZIP file per year (e.g., `snapchat_images_2024_YYYYMMDD_HHMMSS.zip`)
- Automatically detect the real file type (JPEG, PNG, MP4, etc.)
- Organize files with correct extensions

**Note**: Downloading may take several hours depending on the number of media files.

### 4. Fix existing files

If you have already downloaded files and they have issues:

```bash
# Fix extensions and extract embedded ZIPs
python3 extract_images.py --fix
```

This command will:
- Detect and fix videos incorrectly named as `.jpg`
- Extract embedded ZIP files
- Fix all incorrect extensions

## File Structure

```
.
├── extract_images.py          # Main script (all-in-one)
├── file_utils.py              # Common utilities
├── README.md                  # This file
├── .gitignore                 # Files to ignore
└── SETUP_GITHUB.md            # GitHub setup guide (optional)
```

## Features

### Automatic file type detection

The script automatically detects the real file type by analyzing "magic bytes":
- **Images**: JPEG, PNG, GIF, WebP
- **Videos**: MP4, MOV
- **Archives**: ZIP (for embedded files)

### Organization by year

Media is automatically organized by year in separate ZIP files:
- `snapchat_images_2016_YYYYMMDD_HHMMSS.zip`
- `snapchat_images_2017_YYYYMMDD_HHMMSS.zip`
- etc.

### Error handling

- Corrupted files are automatically identified and fixed
- Download errors are recorded in text files
- ZIP files are created per year to avoid corruption if interrupted

## Options

### Download mode without ZIP

```bash
python3 extract_images.py --download
```

Downloads images individually to the `extracted_images/` folder.

### Fix mode

```bash
python3 extract_images.py --fix
```

Fixes existing ZIP files by correcting extensions and extracting embedded ZIPs.

## Troubleshooting

### ZIP files are corrupted

If a download is interrupted, ZIP files may be corrupted. Use the fix command:

```bash
python3 extract_images.py --fix
```

### Some images won't open

Some files may be incorrectly named videos or embedded ZIPs. The fix script detects and corrects them automatically.

### URLs expired

Snapchat URLs may expire after some time. In this case, you will need to download your data again from Snapchat.

## Notes

- Snapchat URLs may require authentication
- Some URLs may expire after some time
- Downloading may take a long time (several hours for thousands of files)
- Files are organized by year for easier navigation

## Contributing

Contributions are welcome! Feel free to open an issue or a pull request.

## License

This project is licensed under the MIT License.

## Disclaimer

This script is provided "as is" without warranty. Use it at your own risk. Make sure to respect Snapchat's terms of service when using this script.

## Acknowledgments

Thank you for using this script! If you find it useful, feel free to star it on GitHub.
