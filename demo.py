"""
Create the PERFECT demo file that triggers ALL detection features:
- Multi-layer ZIP embedding
- LSB Steganography
- Appended data
- Anti-forensic tampering (metadata, double compression)
"""

import cv2
import numpy as np
import zipfile
import os
from io import BytesIO
from PIL import Image
from PIL.PngImagePlugin import PngInfo
import datetime

def create_lsb_stego_image(image_path, output_path, message="SECRET DATA HIDDEN IN LSB"):
    """Embed message in LSB of image"""
    print(f"[1/5] Creating LSB steganography...")
    
    # Read image
    img = cv2.imread(image_path)
    if img is None:
        print(f"Error: Cannot read {image_path}")
        return None
    
    # Convert message to binary
    message_bin = ''.join(format(ord(char), '08b') for char in message)
    message_bin += '1111111111111110'  # Delimiter
    
    # Embed in LSB
    data_index = 0
    for i in range(img.shape[0]):
        for j in range(img.shape[1]):
            for k in range(3):  # RGB channels
                if data_index < len(message_bin):
                    # Modify LSB
                    img[i, j, k] = (img[i, j, k] & 0xFE) | int(message_bin[data_index])
                    data_index += 1
                else:
                    break
            if data_index >= len(message_bin):
                break
        if data_index >= len(message_bin):
            break
    
    # Save
    cv2.imwrite(output_path, img)
    print(f"   ✓ LSB image saved: {output_path}")
    return output_path

def add_metadata_tampering(image_path, output_path):
    """Add suspicious metadata to trigger anti-forensic detection"""
    print(f"[2/5] Adding suspicious metadata...")
    
    img = Image.open(image_path)
    
    # Add suspicious metadata
    metadata = PngInfo()
    metadata.add_text("Software", "Adobe Photoshop CC 2021")  # Editing software
    metadata.add_text("Author", "Modified")
    metadata.add_text("Comment", "This image has been edited")
    
    img.save(output_path, pnginfo=metadata)
    print(f"   ✓ Metadata added: {output_path}")
    return output_path

def create_double_compressed_image(image_path, output_path):
    """Create double compression artifacts"""
    print(f"[3/5] Creating double compression artifacts...")
    
    img = cv2.imread(image_path)
    
    # First compression
    encode_param = [int(cv2.IMWRITE_JPEG_QUALITY), 85]
    _, compressed1 = cv2.imencode('.jpg', img, encode_param)
    
    # Decode
    temp = cv2.imdecode(compressed1, cv2.IMREAD_COLOR)
    
    # Second compression with different quality
    encode_param = [int(cv2.IMWRITE_JPEG_QUALITY), 75]
    _, compressed2 = cv2.imencode('.jpg', temp, encode_param)
    
    # Save
    with open(output_path, 'wb') as f:
        f.write(compressed2)
    
    print(f"   ✓ Double-compressed image: {output_path}")
    return output_path

def create_zip_with_hidden_file(output_zip):
    """Create a ZIP with hidden files"""
    print(f"[4/5] Creating hidden ZIP archive...")
    
    # Create some files
    file1_content = b"LAYER 2 SECRET: This is hidden in a ZIP archive!"
    file2_content = b"CONFIDENTIAL: Multi-layer data hiding demonstration"
    
    with zipfile.ZipFile(output_zip, 'w') as zf:
        zf.writestr('secret_document.txt', file1_content)
        zf.writestr('confidential.txt', file2_content)
    
    print(f"   ✓ ZIP created: {output_zip}")
    return output_zip

def embed_zip_in_image(image_path, zip_path, output_path):
    """Embed ZIP file at the end of image (ZIP-in-image technique)"""
    print(f"[5/5] Embedding ZIP in image...")
    
    # Read image
    with open(image_path, 'rb') as f:
        image_data = f.read()
    
    # Read ZIP
    with open(zip_path, 'rb') as f:
        zip_data = f.read()
    
    # Combine
    with open(output_path, 'wb') as f:
        f.write(image_data)
        f.write(zip_data)
    
    print(f"   ✓ ZIP embedded in image: {output_path}")
    return output_path

def create_perfect_demo_file(input_image, output_file="perfect_demo.jpg"):
    """Create the perfect demo file with ALL features"""
    
    print("="*60)
    print("Creating PERFECT DEMO FILE for DeepSeek")
    print("="*60)
    print(f"Input image: {input_image}")
    print(f"Output file: {output_file}\n")
    
    if not os.path.exists(input_image):
        print(f"❌ Error: Input image '{input_image}' not found!")
        print("Please provide a valid image path.")
        return None
    
    # Step 1: Create LSB steganography
    lsb_output = "temp_lsb.png"
    create_lsb_stego_image(input_image, lsb_output)
    
    # Step 2: Add metadata tampering
    meta_output = "temp_meta.png"
    add_metadata_tampering(lsb_output, meta_output)
    
    # Step 3: Create double compression
    compressed_output = "temp_compressed.jpg"
    create_double_compressed_image(meta_output, compressed_output)
    
    # Step 4: Create hidden ZIP
    zip_output = "hidden_archive.zip"
    create_zip_with_hidden_file(zip_output)
    
    # Step 5: Embed ZIP in image
    final_output = embed_zip_in_image(compressed_output, zip_output, output_file)
    
    # Cleanup temp files
    print("\nCleaning up temporary files...")
    for temp_file in [lsb_output, meta_output, compressed_output, zip_output]:
        if os.path.exists(temp_file):
            os.remove(temp_file)
    
    print("\n" + "="*60)
    print("✅ PERFECT DEMO FILE CREATED!")
    print("="*60)
    print(f"File: {output_file}")
    print(f"Size: {os.path.getsize(output_file):,} bytes")
    print("\nThis file contains:")
    print("  ✓ LSB Steganography (hidden message)")
    print("  ✓ Anti-forensic: Metadata tampering")
    print("  ✓ Anti-forensic: Double compression")
    print("  ✓ ZIP archive embedded (2 hidden files)")
    print("  ✓ Multi-layer structure")
    print("\nPerfect for demonstrating ALL detection features!")
    print("="*60)
    
    return final_output

def create_comparison_pair(input_image, output_original="original.jpg", output_tampered="tampered.jpg"):
    """Create a pair for comparison mode"""
    print("\n" + "="*60)
    print("Creating COMPARISON PAIR")
    print("="*60)
    
    # Original
    img = cv2.imread(input_image)
    cv2.imwrite(output_original, img)
    
    # Tampered version (add noise to random regions)
    tampered = img.copy()
    
    # Add random modifications
    h, w = img.shape[:2]
    
    # Modify random 10x10 blocks
    for _ in range(50):
        x = np.random.randint(0, w - 10)
        y = np.random.randint(0, h - 10)
        noise = np.random.randint(-30, 30, (10, 10, 3))
        tampered[y:y+10, x:x+10] = np.clip(tampered[y:y+10, x:x+10] + noise, 0, 255)
    
    cv2.imwrite(output_tampered, tampered)
    
    print(f"✓ Original saved: {output_original}")
    print(f"✓ Tampered saved: {output_tampered}")
    print("Use these for Image Comparison mode!")
    print("="*60)

if __name__ == "__main__":
    print("\n🔬 DeepSeek Perfect Demo File Creator\n")
    
    # Get input image
    input_img = input("Enter path to input image (or press Enter for sample): ").strip().strip('"')
    
    if not input_img or not os.path.exists(input_img):
        print("\n⚠️  No valid image provided.")
        print("Please provide an image file path to continue.")
        print("\nExample:")
        print('  python perfect_demo.py')
        print('  Enter: C:\\Users\\Inno\\Desktop\\photo.jpg')
        exit()
    
    # Create perfect demo file
    demo_file = create_perfect_demo_file(input_img, "perfect_demo_file.jpg")
    
    # Ask if user wants comparison pair
    create_comp = input("\nCreate comparison pair for Image Comparison mode? (y/n): ").strip().lower()
    if create_comp == 'y':
        create_comparison_pair(input_img)
    
    print("\n✅ ALL DONE!")
    print("\nFiles created:")
    print("  1. perfect_demo_file.jpg  ← Use this for main detection")
    if create_comp == 'y':
        print("  2. original.jpg           ← For comparison")
        print("  3. tampered.jpg           ← For comparison")
    
    print("\n📋 DEMO CHECKLIST:")
    print("  □ Load perfect_demo_file.jpg in DeepSeek")
    print("  □ Set Detection Depth = 3")
    print("  □ Enable Advanced Statistical Analysis")
    if create_comp == 'y':
        print("  □ Select comparison image (tampered.jpg)")
    print("  □ Run detection")
    print("  □ Show all tabs: Results, Statistical Analysis, Visualizations,")
    print("    Anti-Forensic, Comparison, Extracted Files")
    print("\n🎯 This will demonstrate ALL features!")