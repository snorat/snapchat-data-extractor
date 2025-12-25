#!/usr/bin/env python3
"""
Common utilities for file type detection
"""

def detect_file_type(data):
    """
    Detects the real file type by analyzing magic bytes.
    
    Args:
        data: Binary data of the file
        
    Returns:
        str: File extension (jpg, png, gif, webp, mp4, mov, zip, unknown)
    """
    if len(data) < 4:
        return 'unknown'
    
    # ZIP: PK (50 4B 03 04)
    if data[:2] == b'PK':
        return 'zip'
    
    # JPEG: FF D8 FF
    if len(data) >= 3 and data[:3] == b'\xff\xd8\xff':
        return 'jpg'
    
    # PNG: 89 50 4E 47
    if data[:4] == b'\x89PNG':
        return 'png'
    
    # GIF: 47 49 46 38
    if data[:4] == b'GIF8':
        return 'gif'
    
    # WebP: RIFF...WEBP
    if len(data) >= 12 and data[:4] == b'RIFF' and data[8:12] == b'WEBP':
        return 'webp'
    
    # MP4: ftyp...mp4 ou isom
    if len(data) >= 12:
        if data[4:8] in [b'ftyp', b'isom'] or b'mp4' in data[4:12].lower():
            return 'mp4'
        
        # MOV/QuickTime
        if data[4:8] == b'ftyp' and (b'qt' in data[8:16].lower() or b'mov' in data[8:16].lower()):
            return 'mov'
    
    return 'unknown'

