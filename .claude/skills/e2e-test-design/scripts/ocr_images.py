#!/usr/bin/env python3
"""
OCR Images — Extract text from wiki screenshot images using EasyOCR.

Scans _assets/ directory for image files and runs OCR,
saving results as .txt files alongside each image.

Cross-platform: macOS, Linux, Windows.

Handles EasyOCR language compatibility automatically:
  - Japanese (ja) and Korean (ko) only work with English (en)
  - Latin-based languages (vi, en, fr, de...) work together
  - When mixing incompatible languages (e.g. en+vi+ja), the script
    runs multiple passes and merges results.

Usage:
    python scripts/ocr_images.py --assets-dir test-cases/_assets/
    python scripts/ocr_images.py --assets-dir test-cases/_assets/ --page-id 360682
    python scripts/ocr_images.py --assets-dir test-cases/_assets/ --languages en vi ja
    python scripts/ocr_images.py --assets-dir test-cases/_assets/ --force
"""

import argparse
import os
import platform
import ssl
import sys
import time
import warnings

IMAGE_EXTENSIONS = {'.png', '.jpg', '.jpeg', '.gif', '.bmp', '.webp'}

# EasyOCR languages that ONLY work with English (not with Latin-based langs)
CJK_EXCLUSIVE_LANGS = {'ja', 'ko', 'ch_sim', 'ch_tra', 'th', 'ta', 'te',
                        'kn', 'bn', 'hi', 'mr', 'ne', 'ar', 'fa', 'ur',
                        'ug', 'mn', 'ab'}


def _fix_ssl_certificates():
    """Fix SSL certificate verification on macOS and other platforms.

    macOS Python installers don't use system certificates by default,
    causing SSL: CERTIFICATE_VERIFY_FAILED errors when EasyOCR downloads
    language models. This sets the SSL_CERT_FILE env var using certifi.
    """
    if os.environ.get('SSL_CERT_FILE'):
        return  # Already set by user

    try:
        import certifi
        os.environ['SSL_CERT_FILE'] = certifi.where()
        # Also patch the default context for urllib
        ssl._create_default_https_context = ssl.create_default_context
    except ImportError:
        if platform.system() == 'Darwin':
            print(
                "Warning: certifi not installed. EasyOCR model download may fail on macOS.\n"
                "  Fix: pip install certifi",
                file=sys.stderr
            )


def _suppress_pytorch_warnings():
    """Suppress noisy PyTorch warnings (e.g. MPS pin_memory on Apple Silicon)."""
    warnings.filterwarnings('ignore', message=".*pin_memory.*")
    warnings.filterwarnings('ignore', category=UserWarning, module='torch')


def split_language_groups(languages):
    """Split languages into compatible groups for EasyOCR.

    EasyOCR requires certain scripts (Japanese, Korean, Chinese, etc.)
    to be in their own reader with only English. Latin-based languages
    can be grouped together.

    Returns a list of language lists, each compatible for one EasyOCR Reader.
    """
    latin_langs = []
    exclusive_langs = []

    for lang in languages:
        if lang in CJK_EXCLUSIVE_LANGS:
            exclusive_langs.append(lang)
        else:
            latin_langs.append(lang)

    groups = []

    # Latin group (vi, en, fr, de, etc.) — all compatible together
    if latin_langs:
        groups.append(latin_langs)

    # Each CJK/exclusive language gets its own group with 'en'
    for lang in exclusive_langs:
        group = [lang]
        if 'en' not in group:
            group.append('en')
        groups.append(group)

    return groups


def find_images(assets_dir, page_id=None):
    """Find all image files in assets directory."""
    images = []
    scan_dir = os.path.join(assets_dir, str(page_id)) if page_id else assets_dir

    if not os.path.isdir(scan_dir):
        print(f"Error: Directory not found: {scan_dir}", file=sys.stderr)
        sys.exit(1)

    for root, _, files in os.walk(scan_dir):
        for f in sorted(files):
            ext = os.path.splitext(f)[1].lower()
            if ext in IMAGE_EXTENSIONS:
                images.append(os.path.join(root, f))

    return images


def ocr_image(reader, image_path):
    """Run OCR on a single image file. Returns (text, avg_confidence).

    Uses detail=1 (default) to get per-region confidence scores.
    Returns the joined text and average confidence across all detected regions.

    Confidence-based selection is critical for multi-language OCR:
    Japanese/Chinese characters encode more meaning per character than Latin,
    so correct CJK text is inherently shorter than garbled Latin transliterations.
    Using confidence instead of text length picks the correct result.
    """
    results = reader.readtext(image_path)  # detail=1: returns [(bbox, text, confidence), ...]
    if not results:
        return '', 0.0
    texts = [r[1] for r in results]
    confidences = [r[2] for r in results]
    avg_confidence = sum(confidences) / len(confidences) if confidences else 0.0
    text = '\n'.join(texts)
    return text, avg_confidence


def ocr_image_multi_pass(readers, image_path):
    """Run OCR with multiple readers, pick result with highest confidence.

    Uses average confidence score instead of text length to select the best
    result. This correctly handles CJK languages where correct text is shorter
    than garbled Latin transliterations but has higher confidence.
    """
    best_text = ''
    best_confidence = 0.0
    for reader in readers:
        try:
            text, confidence = ocr_image(reader, image_path)
            if confidence > best_confidence:
                best_text = text
                best_confidence = confidence
        except Exception:
            continue
    return best_text


def main():
    parser = argparse.ArgumentParser(
        description='OCR wiki screenshot images using EasyOCR'
    )
    parser.add_argument(
        '--assets-dir', required=True,
        help='Path to _assets/ directory containing downloaded images'
    )
    parser.add_argument(
        '--page-id', default=None,
        help='Only process images for a specific wiki page ID'
    )
    parser.add_argument(
        '--languages', nargs='+', default=['en'],
        help='OCR languages (default: en). Add project-specific languages '
             'as needed (e.g., --languages en vi ja). Incompatible languages '
             'are automatically split into separate passes.'
    )
    parser.add_argument(
        '--force', action='store_true',
        help='Re-run OCR even if .txt file already exists'
    )
    parser.add_argument(
        '--gpu', action='store_true',
        help='Use GPU acceleration if available'
    )

    args = parser.parse_args()

    # Validate assets directory
    if not os.path.isdir(args.assets_dir):
        print(f"Error: Assets directory not found: {args.assets_dir}", file=sys.stderr)
        sys.exit(1)

    # Find images
    images = find_images(args.assets_dir, args.page_id)
    if not images:
        print("No image files found.")
        return

    # Filter: skip images that already have .txt (unless --force)
    to_process = []
    skipped = 0
    for img_path in images:
        txt_path = img_path + '.txt'
        if os.path.exists(txt_path) and not args.force:
            skipped += 1
        else:
            to_process.append(img_path)

    print(f"Found {len(images)} images, {len(to_process)} to process, {skipped} skipped (already have .txt)")

    if not to_process:
        print("Nothing to process.")
        return

    # Fix SSL certificates (must run BEFORE easyocr import/model download)
    _fix_ssl_certificates()

    # Suppress noisy PyTorch warnings (MPS pin_memory, etc.)
    _suppress_pytorch_warnings()

    # Import easyocr (lazy import — heavy dependency)
    try:
        import easyocr
    except ImportError:
        activate_cmd = (
            r".venv\Scripts\activate"
            if platform.system() == 'Windows'
            else "source .venv/bin/activate"
        )
        print(
            f"Error: easyocr not installed. Run:\n"
            f"  {activate_cmd}\n"
            f"  pip install -r requirements.txt",
            file=sys.stderr
        )
        sys.exit(1)

    # Split languages into compatible groups
    lang_groups = split_language_groups(args.languages)
    multi_pass = len(lang_groups) > 1

    if multi_pass:
        print(f"Languages {args.languages} require {len(lang_groups)} separate OCR passes:")
        for i, group in enumerate(lang_groups, 1):
            print(f"  Pass {i}: {group}")
    else:
        print(f"Languages: {lang_groups[0]}")

    # Initialize readers
    print("(First run downloads language models ~100MB per language, please wait...)")
    readers = []
    start = time.time()
    for i, group in enumerate(lang_groups):
        label = f"Reader {i+1}/{len(lang_groups)}" if multi_pass else "Reader"
        print(f"Initializing {label} with languages: {group} ... ", end='', flush=True)
        reader = easyocr.Reader(group, gpu=args.gpu, verbose=False)
        readers.append(reader)
        print("OK")
    print(f"EasyOCR ready in {time.time() - start:.1f}s")

    # Process images
    processed = 0
    failed = 0

    for i, img_path in enumerate(to_process, 1):
        rel_path = os.path.relpath(img_path, args.assets_dir)
        txt_path = img_path + '.txt'

        print(f"[{i}/{len(to_process)}] OCR: {rel_path} ... ", end='', flush=True)

        try:
            if multi_pass:
                text = ocr_image_multi_pass(readers, img_path)
            else:
                text, _ = ocr_image(readers[0], img_path)

            with open(txt_path, 'w', encoding='utf-8') as f:
                f.write(text)
            char_count = len(text)
            print(f"OK ({char_count} chars)")
            processed += 1
        except Exception as e:
            print(f"FAILED: {e}")
            failed += 1

    # Summary
    print(f"\n{'='*50}")
    print(f"OCR Complete:")
    print(f"  Processed: {processed}")
    print(f"  Skipped:   {skipped}")
    print(f"  Failed:    {failed}")
    print(f"  Total:     {len(images)}")
    if multi_pass:
        print(f"  Passes:    {len(lang_groups)} (best result per image)")


if __name__ == '__main__':
    main()
