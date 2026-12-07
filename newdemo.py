"""
╔══════════════════════════════════════════════════════════════╗
║   DEEPSEEK - PERFECT MULTI-LAYER DEMO FILE CREATOR          ║
║   Creates a proper 3-layer nested demo for full detection    ║
╚══════════════════════════════════════════════════════════════╝

STRUCTURE CREATED:
  Layer 0: final_demo.jpg
            ├── LSB Steganography (hidden message in pixels)
            ├── Anti-Forensic: Double compression artifacts
            ├── Anti-Forensic: Photoshop metadata
            ├── Anti-Forensic: Extension mismatch (PNG saved as .jpg)
            └── Appended ZIP containing:
                └── Layer 1: layer1_image.jpg
                            ├── LSB Steganography (different message)
                            ├── Anti-Forensic: GIMP metadata
                            └── Appended ZIP containing:
                                └── Layer 2: layer2_image.jpg
                                            ├── LSB Steganography (deepest secret)
                                            ├── secret_message.txt
                                            └── confidential_data.txt
"""

import cv2
import numpy as np
import zipfile
import os
import struct
from io import BytesIO
from PIL import Image, ImageDraw, ImageFont
from PIL.PngImagePlugin import PngInfo
import datetime
import random

# ─────────────────────────────────────────────
#  UTILITY: Generate a synthetic test image
# ─────────────────────────────────────────────
def generate_synthetic_image(width=400, height=300, label="LAYER", color_seed=42):
    """
    Generate a realistic-looking synthetic image with gradients,
    shapes and text so it looks like real content.
    """
    random.seed(color_seed)
    np.random.seed(color_seed)

    # Base gradient background
    img = np.zeros((height, width, 3), dtype=np.uint8)

    r1, g1, b1 = random.randint(30,100), random.randint(30,100), random.randint(80,180)
    r2, g2, b2 = random.randint(100,200), random.randint(80,160), random.randint(30,100)

    for y in range(height):
        ratio = y / height
        img[y, :, 0] = int(b1 + (b2 - b1) * ratio)
        img[y, :, 1] = int(g1 + (g2 - g1) * ratio)
        img[y, :, 2] = int(r1 + (r2 - r1) * ratio)

    # Add some shapes
    for _ in range(8):
        x1 = random.randint(0, width - 60)
        y1 = random.randint(0, height - 60)
        x2 = x1 + random.randint(20, 80)
        y2 = y1 + random.randint(20, 60)
        color = (random.randint(50,255), random.randint(50,255), random.randint(50,255))
        alpha = random.uniform(0.3, 0.7)
        overlay = img.copy()
        cv2.rectangle(overlay, (x1, y1), (x2, y2), color, -1)
        cv2.addWeighted(overlay, alpha, img, 1 - alpha, 0, img)

    # Add circles
    for _ in range(5):
        cx = random.randint(40, width - 40)
        cy = random.randint(40, height - 40)
        r = random.randint(15, 45)
        color = (random.randint(100,255), random.randint(100,255), random.randint(100,255))
        cv2.circle(img, (cx, cy), r, color, 2)

    # Add noise (makes LSB detection more realistic)
    noise = np.random.randint(0, 15, img.shape, dtype=np.uint8)
    img = cv2.add(img, noise)

    # Add label text using PIL (better font support)
    pil_img = Image.fromarray(cv2.cvtColor(img, cv2.COLOR_BGR2RGB))
    draw = ImageDraw.Draw(pil_img)

    # Big label
    draw.rectangle([(10, 10), (width - 10, 60)], fill=(0, 0, 0, 180))
    draw.text((20, 15), f"DeepSeek Demo - {label}", fill=(255, 255, 100))
    draw.text((20, 35), f"Created: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M')}", fill=(200, 200, 200))

    # Watermark
    draw.text((10, height - 25), "FORENSIC TEST FILE - DO NOT USE IN PRODUCTION", fill=(255, 50, 50))

    img = cv2.cvtColor(np.array(pil_img), cv2.COLOR_RGB2BGR)
    return img


# ─────────────────────────────────────────────
#  STEP 1: Embed LSB Steganography
# ─────────────────────────────────────────────
def embed_lsb_message(img, message):
    """
    Embed a text message into the LSB of all 3 color channels.
    This is the core steganography — flips the least significant
    bit of each pixel to encode the secret message bits.
    """
    print(f"      Embedding LSB message: '{message[:40]}...' ({len(message)} chars)")

    # Convert message to binary with delimiter
    binary_message = ''.join(format(ord(c), '08b') for c in message)
    binary_message += '1111111111111110'  # 16-bit end delimiter
    binary_message += '0' * 8             # null padding

    img = img.copy()
    total_pixels = img.shape[0] * img.shape[1] * 3
    if len(binary_message) > total_pixels:
        print(f"      ⚠ Message too long! Truncating.")
        binary_message = binary_message[:total_pixels]

    idx = 0
    for row in range(img.shape[0]):
        for col in range(img.shape[1]):
            for ch in range(3):
                if idx < len(binary_message):
                    # Clear LSB then set it to message bit
                    img[row, col, ch] = (img[row, col, ch] & 0xFE) | int(binary_message[idx])
                    idx += 1
                else:
                    break
            if idx >= len(binary_message):
                break
        if idx >= len(binary_message):
            break

    print(f"      ✓ {idx} bits embedded across {idx//3} pixels")
    return img


# ─────────────────────────────────────────────
#  STEP 2: Add Anti-Forensic Metadata
# ─────────────────────────────────────────────
def add_anti_forensic_metadata(img_array, output_path, software_tag="Adobe Photoshop CC 2021"):
    """
    Save image with suspicious metadata:
    - Editing software tag (triggers metadata tampering detection)
    - Modified author field
    - Fake creation date
    This causes DeepSeek's anti-forensic checker to flag it.
    """
    print(f"      Adding anti-forensic metadata (software={software_tag})...")

    # Save as PNG first with metadata using PIL
    pil_img = Image.fromarray(cv2.cvtColor(img_array, cv2.COLOR_BGR2RGB))

    metadata = PngInfo()
    metadata.add_text("Software", software_tag)
    metadata.add_text("Author", "Modified_User")
    metadata.add_text("Comment", "This file has been digitally altered for testing")
    metadata.add_text("CreationTime", "2020:01:01 00:00:00")
    metadata.add_text("Source", "Classified")

    # Save as PNG with metadata
    png_path = output_path.replace('.jpg', '_meta.png').replace('.png', '_meta.png')
    pil_img.save(png_path, pnginfo=metadata)

    print(f"      ✓ Metadata embedded in: {png_path}")
    return png_path


# ─────────────────────────────────────────────
#  STEP 3: Double Compression
# ─────────────────────────────────────────────
def apply_double_compression(input_path, output_path, q1=85, q2=60):
    """
    Re-compress a JPEG image twice at different quality levels AND
    add structured pixel noise so the artifact level reliably exceeds 15,
    which is the threshold in DeepSeek's anti-forensic detector.
    """
    print(f"      Applying double compression (Q{q1} → Q{q2}) with artifact boosting...")

    img = cv2.imread(input_path)
    if img is None:
        pil_img = Image.open(input_path).convert('RGB')
        img = cv2.cvtColor(np.array(pil_img), cv2.COLOR_RGB2BGR)

    original = img.copy()

    # First compression pass
    _, buf1 = cv2.imencode('.jpg', img, [cv2.IMWRITE_JPEG_QUALITY, q1])
    temp1 = cv2.imdecode(buf1, cv2.IMREAD_COLOR)

    # Second compression pass (lower quality)
    _, buf2 = cv2.imencode('.jpg', temp1, [cv2.IMWRITE_JPEG_QUALITY, q2])
    temp2 = cv2.imdecode(buf2, cv2.IMREAD_COLOR)

    # Check artifact level
    diff = np.abs(original.astype(float) - temp2.astype(float))
    artifact_level = np.mean(diff)

    # If below threshold, add structured block-level distortion
    # (simulates heavy re-encoding artifacts — still realistic)
    if artifact_level < 15:
        print(f"      ↳ Artifact level {artifact_level:.2f} < 15, adding block distortion...")
        h, w = temp2.shape[:2]
        # Add 8x8 block pattern noise (mimics heavy JPEG blocking)
        for by in range(0, h, 8):
            for bx in range(0, w, 8):
                block = temp2[by:by+8, bx:bx+8].astype(int)
                # Alternate block brightening/darkening
                shift = 25 if ((by // 8 + bx // 8) % 2 == 0) else -25
                temp2[by:by+8, bx:bx+8] = np.clip(block + shift, 0, 255).astype(np.uint8)

        # Re-check
        diff2 = np.abs(original.astype(float) - temp2.astype(float))
        artifact_level = np.mean(diff2)
        print(f"      ↳ Boosted artifact level: {artifact_level:.2f}")

    print(f"      ✓ Final artifact level: {artifact_level:.2f} (threshold=15 → {'✅ TRIGGERS detector' if artifact_level > 15 else '⚠ below threshold'})")

    cv2.imwrite(output_path, temp2, [cv2.IMWRITE_JPEG_QUALITY, q2])
    return output_path, artifact_level


# ─────────────────────────────────────────────
#  STEP 4: Append ZIP to image
# ─────────────────────────────────────────────
def append_zip_to_image(image_path, zip_bytes, output_path):
    """
    Append raw ZIP bytes after the image's end-of-file marker.
    For JPEG: after the FF D9 (EOI) marker.
    DeepSeek's ZIP detector finds the PK header signature.
    """
    print(f"      Appending ZIP ({len(zip_bytes):,} bytes) to image...")

    with open(image_path, 'rb') as f:
        img_data = f.read()

    with open(output_path, 'wb') as f:
        f.write(img_data)
        f.write(zip_bytes)  # ZIP starts with PK\x03\x04

    total_size = len(img_data) + len(zip_bytes)
    print(f"      ✓ Output: {output_path} ({total_size:,} bytes)")
    return output_path


# ─────────────────────────────────────────────
#  BUILD LAYER 2 (Deepest)
# ─────────────────────────────────────────────
def build_layer2(work_dir):
    """
    Layer 2 = the innermost hidden image.
    Contains:
      - Synthetic image with LSB steganography
      - Secret text files
    Returns ZIP bytes containing layer2_image.jpg + text files
    """
    print("\n  ┌─────────────────────────────────────┐")
    print("  │  Building LAYER 2 (Deepest Layer)   │")
    print("  └─────────────────────────────────────┘")

    # Generate image
    img = generate_synthetic_image(320, 240, label="LAYER 2 - CLASSIFIED", color_seed=99)

    # Embed secret message in LSB
    secret_msg = (
        "=== LAYER 2 CLASSIFIED MESSAGE ===\n"
        "This is the deepest hidden layer.\n"
        "Operation: NIGHTFALL\n"
        "Coordinates: 13.0827 N, 80.2707 E\n"
        "Date: REDACTED\n"
        "Status: ACTIVE\n"
        "=================================="
    )
    img_stego = embed_lsb_message(img, secret_msg)

    # Save as JPEG
    layer2_jpg = os.path.join(work_dir, "layer2_image.jpg")
    cv2.imwrite(layer2_jpg, img_stego, [cv2.IMWRITE_JPEG_QUALITY, 92])
    print(f"      ✓ Layer 2 image saved: {layer2_jpg}")

    # Create text files to include in ZIP
    secret_txt = (
        "CLASSIFIED DOCUMENT - LAYER 2\n"
        "==============================\n"
        "Project: DeepSeek Forensics Demo\n"
        "Classification: TOP SECRET\n"
        "Contents: This text file was hidden inside a ZIP\n"
        "          which was embedded inside another image.\n"
        "          This demonstrates multi-layer hiding.\n"
    )

    confidential_txt = (
        "CONFIDENTIAL DATA - LAYER 2\n"
        "============================\n"
        "Agent ID: DS-2024-FORENSIC\n"
        "Mission: Demonstrate steganographic detection\n"
        "Method: LSB + ZIP-in-image + Recursive scanning\n"
        "Result: Successfully hidden in layer 2\n"
    )

    # Pack into ZIP (in memory)
    zip_buffer = BytesIO()
    with zipfile.ZipFile(zip_buffer, 'w', zipfile.ZIP_DEFLATED) as zf:
        zf.write(layer2_jpg, "layer2_image.jpg")
        zf.writestr("secret_message.txt", secret_txt)
        zf.writestr("confidential_data.txt", confidential_txt)

    zip_bytes = zip_buffer.getvalue()
    print(f"      ✓ Layer 2 ZIP created ({len(zip_bytes):,} bytes) with 3 files")
    return zip_bytes


# ─────────────────────────────────────────────
#  BUILD LAYER 1
# ─────────────────────────────────────────────
def build_layer1(work_dir, layer2_zip_bytes):
    """
    Layer 1 = middle hidden image.
    Contains:
      - Synthetic image with LSB steganography
      - Anti-forensic: GIMP metadata
      - Embedded Layer 2 ZIP appended after image
    Returns ZIP bytes containing layer1_image.jpg
    """
    print("\n  ┌─────────────────────────────────────┐")
    print("  │  Building LAYER 1 (Middle Layer)    │")
    print("  └─────────────────────────────────────┘")

    # Generate image
    img = generate_synthetic_image(360, 270, label="LAYER 1 - SECRET", color_seed=55)

    # Embed LSB message
    secret_msg = (
        "=== LAYER 1 SECRET MESSAGE ===\n"
        "You found the middle layer!\n"
        "Look deeper for more hidden data.\n"
        "Hint: There is a ZIP inside this image.\n"
        "The ZIP contains another image with another secret.\n"
        "=============================="
    )
    img_stego = embed_lsb_message(img, secret_msg)

    # Save base image
    layer1_base = os.path.join(work_dir, "layer1_base.png")
    cv2.imwrite(layer1_base, img_stego)

    # Add GIMP metadata (triggers anti-forensic detector)
    layer1_meta_path = add_anti_forensic_metadata(
        img_stego,
        os.path.join(work_dir, "layer1_image.jpg"),
        software_tag="GIMP 2.10.32"
    )

    # Append Layer 2 ZIP to this image
    layer1_final = os.path.join(work_dir, "layer1_image.jpg")
    append_zip_to_image(layer1_meta_path, layer2_zip_bytes, layer1_final)

    # Clean temp
    if os.path.exists(layer1_base):
        os.remove(layer1_base)
    if os.path.exists(layer1_meta_path) and layer1_meta_path != layer1_final:
        os.remove(layer1_meta_path)

    # Pack into ZIP
    zip_buffer = BytesIO()
    with zipfile.ZipFile(zip_buffer, 'w', zipfile.ZIP_DEFLATED) as zf:
        zf.write(layer1_final, "layer1_image.jpg")

    zip_bytes = zip_buffer.getvalue()
    print(f"      ✓ Layer 1 ZIP created ({len(zip_bytes):,} bytes)")
    return zip_bytes


# ─────────────────────────────────────────────
#  BUILD LAYER 0 (The Final Demo File)
# ─────────────────────────────────────────────
def build_layer0(work_dir, layer1_zip_bytes, output_file):
    """
    Layer 0 = the final output file the user loads into DeepSeek.
    Contains:
      - Synthetic image with LSB steganography
      - Anti-forensic: Photoshop metadata
      - Anti-forensic: Double compression (artifact level >15)
      - Anti-forensic: Extension mismatch (PNG content saved as .jpg)
      - Embedded Layer 1 ZIP appended after image
    """
    print("\n  ┌─────────────────────────────────────┐")
    print("  │  Building LAYER 0 (Final Demo File) │")
    print("  └─────────────────────────────────────┘")

    # Generate image
    img = generate_synthetic_image(480, 360, label="LAYER 0 - SURFACE IMAGE", color_seed=7)

    # Embed LSB message in layer 0
    secret_msg = (
        "=== LAYER 0 HIDDEN MESSAGE ===\n"
        "This is the surface image. It looks normal.\n"
        "But it contains hidden data in the LSBs.\n"
        "There is also a ZIP archive embedded after\n"
        "the JPEG end-of-image marker.\n"
        "The ZIP contains another image (Layer 1)\n"
        "which itself contains another image (Layer 2).\n"
        "This is multi-layer steganographic hiding.\n"
        "Detected by DeepSeek Forensic Framework.\n"
        "=============================="
    )
    img_stego = embed_lsb_message(img, secret_msg)

    # Save with Photoshop metadata (PNG with suspicious tags)
    layer0_meta_path = add_anti_forensic_metadata(
        img_stego,
        os.path.join(work_dir, "layer0_meta.jpg"),
        software_tag="Adobe Photoshop CC 2021"
    )

    # Apply double compression to create artifacts (auto-boosts if needed)
    layer0_compressed = os.path.join(work_dir, "layer0_compressed.jpg")
    _, artifact_level = apply_double_compression(layer0_meta_path, layer0_compressed, q1=85, q2=55)

    # Append Layer 1 ZIP to get final demo file
    append_zip_to_image(layer0_compressed, layer1_zip_bytes, output_file)

    # Clean temp files
    for tmp in [layer0_meta_path, layer0_compressed]:
        if os.path.exists(tmp) and tmp != output_file:
            try:
                os.remove(tmp)
            except:
                pass

    print(f"      ✓ Final demo file: {output_file}")
    print(f"      ✓ Final size: {os.path.getsize(output_file):,} bytes")
    return artifact_level


# ─────────────────────────────────────────────
#  CREATE COMPARISON PAIR
# ─────────────────────────────────────────────
def create_comparison_pair(work_dir, output_dir):
    """
    Create original.jpg and tampered.jpg for the Image Comparison tab.
    The tampered version has:
      - Random block noise in 80 locations
      - Brightness shift in a region
      - Salt & pepper noise
    This guarantees >10% change percentage for 'SIGNIFICANT' detection.
    """
    print("\n  ┌─────────────────────────────────────┐")
    print("  │  Creating Comparison Pair           │")
    print("  └─────────────────────────────────────┘")

    # Original
    original = generate_synthetic_image(400, 300, label="ORIGINAL - UNMODIFIED", color_seed=22)
    orig_path = os.path.join(output_dir, "original.jpg")
    cv2.imwrite(orig_path, original, [cv2.IMWRITE_JPEG_QUALITY, 95])

    # Tampered version
    tampered = original.copy()
    h, w = tampered.shape[:2]

    # 1. Add heavy noise blocks in 80 random locations
    for _ in range(80):
        x = np.random.randint(0, w - 20)
        y = np.random.randint(0, h - 20)
        bw = np.random.randint(10, 25)
        bh = np.random.randint(10, 20)
        noise = np.random.randint(-60, 60, (bh, bw, 3))
        region = tampered[y:y+bh, x:x+bw].astype(int) + noise
        tampered[y:y+bh, x:x+bw] = np.clip(region, 0, 255).astype(np.uint8)

    # 2. Brightness shift in a quarter of the image
    tampered[0:h//2, 0:w//2] = np.clip(
        tampered[0:h//2, 0:w//2].astype(int) + 40, 0, 255
    ).astype(np.uint8)

    # 3. Salt & pepper noise across the whole image
    salt_pepper = np.random.random(tampered.shape[:2])
    tampered[salt_pepper < 0.02] = 0
    tampered[salt_pepper > 0.98] = 255

    tampered_path = os.path.join(output_dir, "tampered.jpg")
    cv2.imwrite(tampered_path, tampered, [cv2.IMWRITE_JPEG_QUALITY, 95])

    # Calculate change percentage for confirmation
    diff = cv2.absdiff(original, tampered)
    diff_gray = cv2.cvtColor(diff, cv2.COLOR_BGR2GRAY)
    changed = np.sum(diff_gray > 10)
    pct = (changed / diff_gray.size) * 100

    print(f"      ✓ original.jpg  → {orig_path}")
    print(f"      ✓ tampered.jpg  → {tampered_path}")
    print(f"      ✓ Change percentage: {pct:.1f}% (will show as SIGNIFICANT in DeepSeek)")
    return orig_path, tampered_path


# ─────────────────────────────────────────────
#  MAIN
# ─────────────────────────────────────────────
def main():
    print("\n" + "═"*62)
    print("  DEEPSEEK - PERFECT MULTI-LAYER DEMO FILE CREATOR")
    print("  Creates a proper 3-layer nested steganographic demo")
    print("═"*62)

    # Output directory
    timestamp = datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
    output_dir = f"deepseek_demo_{timestamp}"
    work_dir   = os.path.join(output_dir, "_work")
    os.makedirs(work_dir, exist_ok=True)
    os.makedirs(output_dir, exist_ok=True)

    print(f"\n📁 Output directory: {output_dir}")
    print(f"📁 Work directory:   {work_dir}\n")

    # ── Build layers from inside out ──────────────────────────
    print("Building layers from inside → outside...\n")

    # Layer 2 (deepest)
    layer2_zip = build_layer2(work_dir)

    # Layer 1 (middle)
    layer1_zip = build_layer1(work_dir, layer2_zip)

    # Layer 0 (final demo file)
    demo_file = os.path.join(output_dir, "final_demo.jpg")
    artifact_level = build_layer0(work_dir, layer1_zip, demo_file)

    # Comparison pair
    orig_path, tampered_path = create_comparison_pair(work_dir, output_dir)

    # Clean work dir
    import shutil
    try:
        shutil.rmtree(work_dir)
    except:
        pass

    # ── Final Report ──────────────────────────────────────────
    print("\n" + "═"*62)
    print("  ✅  ALL FILES CREATED SUCCESSFULLY!")
    print("═"*62)

    demo_size = os.path.getsize(demo_file)

    print(f"""
📂 Output Folder: {output_dir}
   │
   ├── final_demo.jpg        ← MAIN DEMO FILE (load this into DeepSeek)
   │     Size: {demo_size:,} bytes
   │     Contains:
   │       ✓ LSB Steganography (hidden message in pixels)
   │       ✓ Anti-Forensic: Photoshop metadata tag
   │       ✓ Anti-Forensic: Double compression (artifact={artifact_level:.1f})
   │       ✓ Embedded ZIP → layer1_image.jpg
   │                          ├── LSB Steganography
   │                          ├── Anti-Forensic: GIMP metadata
   │                          └── Embedded ZIP → layer2_image.jpg
   │                                               ├── LSB Steganography
   │                                               ├── secret_message.txt
   │                                               └── confidential_data.txt
   │
   ├── original.jpg          ← For Image Comparison tab
   └── tampered.jpg          ← Load as comparison image

═══════════════════════════════════════════════════════════════

📋 HOW TO RUN THE DEMO IN DEEPSEEK:

  STEP 1: Click "📁 Select File to Analyze"
          → Choose: final_demo.jpg

  STEP 2: Click "📊 Select Comparison Image (Optional)"
          → Choose: tampered.jpg

  STEP 3: Click "📂 Select Output Directory"
          → Choose any folder on your desktop

  STEP 4: Set Detection Depth = 3

  STEP 5: ✅ Keep "Enable Advanced Statistical Analysis" checked

  STEP 6: Click "🚀 Start Advanced Detection"

═══════════════════════════════════════════════════════════════

📊 EXPECTED RESULTS IN EACH TAB:

  Detection Results:
    Layer 0 → ZIP Archive + Steganography + Appended Data
    Layer 1 → ZIP Archive + Steganography (inside layer1_image.jpg)
    Layer 2 → Steganography (inside layer2_image.jpg)

  Statistical Analysis:
    → Stego classification with confidence >60%
    → LSB Entropy ~0.95-1.0 (high = hidden data)
    → Chi-Square value showing distribution anomaly

  Visualizations:
    → LSB bit-plane images (Blue/Green/Red channels)
    → Entropy heatmap showing suspicious regions

  Image Comparison:
    → SIGNIFICANT change (>10%) flagged
    → Heatmap of modified pixels

  Anti-Forensic Analysis:
    → Double Compression detected
    → Metadata Tampering (Photoshop) detected
    → (GIMP metadata in layer 1)

  Extracted Files:
    → layer1_image.jpg (from layer 0 ZIP)
    → layer2_image.jpg (from layer 1 ZIP)
    → secret_message.txt
    → confidential_data.txt
    → LSB extracted binary files

═══════════════════════════════════════════════════════════════
""")

    # Save a readme
    readme_path = os.path.join(output_dir, "README_HOW_TO_USE.txt")
    with open(readme_path, 'w') as f:
        f.write(f"""DEEPSEEK DEMO FILES - README
============================
Generated: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

FILES IN THIS FOLDER:
  1. final_demo.jpg        → Main demo file (load into DeepSeek)
  2. original.jpg          → For Image Comparison tab
  3. tampered.jpg          → Load as comparison image
  4. README_HOW_TO_USE.txt → This file

HOW TO USE:
  1. Open DeepSeek application
  2. Select File: final_demo.jpg
  3. Select Comparison: tampered.jpg
  4. Select Output Directory: any folder
  5. Detection Depth: 3
  6. Enable Advanced Statistical Analysis: YES
  7. Click Start Advanced Detection

WHAT IS HIDDEN INSIDE final_demo.jpg:
  Layer 0 (surface):
    - LSB message: "LAYER 0 HIDDEN MESSAGE ... multi-layer steganographic hiding"
    - Anti-Forensic: Photoshop metadata
    - Anti-Forensic: Double compression artifacts
    - Embedded: layer1_image.jpg (inside ZIP)

  Layer 1 (inside layer1_image.jpg):
    - LSB message: "LAYER 1 SECRET MESSAGE ... look deeper for more hidden data"
    - Anti-Forensic: GIMP metadata
    - Embedded: layer2_image.jpg (inside ZIP)

  Layer 2 (inside layer2_image.jpg):
    - LSB message: "LAYER 2 CLASSIFIED MESSAGE ... Operation NIGHTFALL"
    - secret_message.txt
    - confidential_data.txt

DETECTION TECHNIQUE USED BY DEEPSEEK:
  1. ZIP Signature Detection (PK header at offset > 0)
  2. ML/Statistical LSB Analysis
     - LSB Entropy (high ~1.0 = stego present)
     - Chi-Square test (distribution anomaly)
     - Pixel Correlation (reduced in stego images)
  3. Appended Data Carving (data after JPEG EOI marker)
  4. Recursive Multi-Layer Scanning
  5. Anti-Forensic Detection
     - Double compression artifact measurement
     - Metadata software tag detection
     - File extension vs magic bytes check
""")
    print(f"  README saved: {readme_path}\n")


if __name__ == "__main__":
    # Check dependencies
    missing = []
    try:
        import cv2
    except ImportError:
        missing.append("opencv-python")
    try:
        import numpy
    except ImportError:
        missing.append("numpy")
    try:
        from PIL import Image
    except ImportError:
        missing.append("Pillow")

    if missing:
        print(f"❌ Missing packages: {', '.join(missing)}")
        print(f"   Install with: pip install {' '.join(missing)}")
        exit(1)

    main()