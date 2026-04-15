#!/usr/bin/env python3
"""
social-media-image-resizer
--------------------------
Instantly resize any image for every major social media platform.
Outputs a correctly-sized version for each format in one command.
Smart centre-crop keeps the most important part of your image in frame.

Install:
  pip install Pillow

Usage:
  # Resize one image for all platforms:
  python3 resize.py --image photo.jpg

  # Resize for specific platforms only:
  python3 resize.py --image photo.jpg --platform instagram linkedin

  # Resize an entire folder of images:
  python3 resize.py --source ./photos

  # List all supported platforms and sizes:
  python3 resize.py --list
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

# ---------------------------------------------------------------------------
# Platform size definitions
# All sizes are (width, height) in pixels, sourced from official guidelines.
# ---------------------------------------------------------------------------

PLATFORMS: dict[str, dict[str, tuple[int, int]]] = {
    "instagram": {
        "square":    (1080, 1080),   # Standard post
        "portrait":  (1080, 1350),   # Portrait post (most reach)
        "landscape": (1080,  566),   # Landscape post
        "story":     (1080, 1920),   # Story / Reel
    },
    "twitter": {
        "post":      (1200,  675),   # In-feed image
        "header":    (1500,  500),   # Profile header
        "profile":   ( 400,  400),   # Profile picture
    },
    "linkedin": {
        "post":      (1200,  627),   # Shared image post
        "banner":    (1584,  396),   # Profile banner
        "profile":   ( 400,  400),   # Profile picture
        "company_cover": (1128, 191), # Company page cover
    },
    "facebook": {
        "post":      (1200,  630),   # Shared image
        "cover":     ( 820,  312),   # Page cover photo
        "story":     (1080, 1920),   # Story
        "profile":   ( 170,  170),   # Profile picture
        "event":     (1920, 1005),   # Event cover
    },
    "youtube": {
        "thumbnail": (1280,  720),   # Video thumbnail (HD)
        "banner":    (2560, 1440),   # Channel art / banner
        "profile":   ( 800,  800),   # Channel profile picture
    },
    "tiktok": {
        "profile":   ( 200,  200),   # Profile picture
        "cover":     (1080, 1920),   # Video cover
    },
    "pinterest": {
        "pin":          (1000, 1500),  # Standard pin (2:3 ratio)
        "square_pin":   (1000, 1000),  # Square pin
        "board_cover":  ( 800,  800),  # Board cover
    },
    "snapchat": {
        "story":        (1080, 1920),  # Snap / story
        "ad":           (1080, 1920),  # Snap ad
    },
}

IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp", ".bmp", ".tiff", ".tif"}

QUALITY = 95  # JPEG quality (1-100). 95 is near-lossless for most use cases.


# ---------------------------------------------------------------------------
# Core resize logic
# ---------------------------------------------------------------------------

def smart_crop(image, target_w: int, target_h: int):
    """
    Resize and centre-crop an image to exactly (target_w, target_h).
    Scales up/down so the image fills the frame before cropping —
    no black bars, no stretching.
    """
    src_w, src_h = image.size
    src_ratio = src_w / src_h
    tgt_ratio = target_w / target_h

    if src_ratio > tgt_ratio:
        # Source is wider than target — scale to target height, then crop width
        scale_h = target_h
        scale_w = int(src_w * (target_h / src_h))
    else:
        # Source is taller than target — scale to target width, then crop height
        scale_w = target_w
        scale_h = int(src_h * (target_w / src_w))

    from PIL import Image
    resized = image.resize((scale_w, scale_h), Image.LANCZOS)

    left = (scale_w - target_w) // 2
    top  = (scale_h - target_h) // 2
    return resized.crop((left, top, left + target_w, top + target_h))


def resize_image(src: Path, output_dir: Path, platforms: list[str]) -> list[tuple[str, bool]]:
    """
    Resize one image for all requested platforms.
    Returns a list of (output_path_str, success) tuples.
    """
    from PIL import Image, UnidentifiedImageError

    try:
        img = Image.open(src).convert("RGB")
    except (UnidentifiedImageError, OSError) as e:
        print(f"  ERROR opening {src.name}: {e}", file=sys.stderr)
        return []

    results = []
    for platform in platforms:
        sizes = PLATFORMS.get(platform, {})
        for size_name, (w, h) in sizes.items():
            out_name = f"{src.stem}_{platform}_{size_name}.jpg"
            out_path = output_dir / out_name
            try:
                cropped = smart_crop(img, w, h)
                cropped.save(out_path, "JPEG", quality=QUALITY, optimize=True)
                results.append((str(out_path), True))
            except Exception as e:  # noqa: BLE001
                print(f"  ERROR writing {out_name}: {e}", file=sys.stderr)
                results.append((str(out_path), False))

    return results


# ---------------------------------------------------------------------------
# CLI helpers
# ---------------------------------------------------------------------------

def print_platform_list() -> None:
    print("\nSupported platforms and sizes:\n")
    for platform, sizes in PLATFORMS.items():
        print(f"  {platform}")
        for name, (w, h) in sizes.items():
            print(f"    {name:<20} {w} × {h} px")
    total = sum(len(s) for s in PLATFORMS.values())
    print(f"\n  {len(PLATFORMS)} platforms, {total} sizes total.\n")


def collect_images(source: Path) -> list[Path]:
    return sorted(
        f for f in source.rglob("*")
        if f.is_file() and f.suffix.lower() in IMAGE_EXTENSIONS
    )


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def build_parser() -> argparse.ArgumentParser:
    all_platforms = sorted(PLATFORMS.keys())

    p = argparse.ArgumentParser(
        prog="resize",
        description=(
            "Resize images for every major social media platform — "
            "Instagram, LinkedIn, Twitter/X, YouTube, TikTok, Facebook, Pinterest."
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )

    input_group = p.add_mutually_exclusive_group()
    input_group.add_argument(
        "--image", "-i",
        help="Path to a single image file to resize.",
    )
    input_group.add_argument(
        "--source", "-s",
        help="Path to a folder of images — all images inside will be resized.",
    )

    p.add_argument(
        "--output", "-o",
        default=None,
        help=(
            "Output folder for resized images. "
            "Defaults to 'resized/' next to the input image or source folder."
        ),
    )
    p.add_argument(
        "--platform", "-p",
        nargs="+",
        choices=all_platforms,
        default=all_platforms,
        metavar="PLATFORM",
        help=(
            f"One or more platforms to resize for. "
            f"Choices: {', '.join(all_platforms)}. "
            f"Defaults to all platforms."
        ),
    )
    p.add_argument(
        "--list", "-l",
        action="store_true",
        default=False,
        help="Print all supported platforms and their sizes, then exit.",
    )

    return p


def main() -> None:
    args = build_parser().parse_args()

    if args.list:
        print_platform_list()
        sys.exit(0)

    # Check Pillow is installed
    try:
        import PIL  # noqa: F401
    except ImportError:
        sys.exit(
            "\nError: Pillow is not installed.\n"
            "Run:  pip install Pillow\n"
        )

    if not args.image and not args.source:
        build_parser().print_help()
        sys.exit("\nError: provide --image or --source.")

    # Collect files
    if args.image:
        src_path = Path(args.image).expanduser().resolve()
        if not src_path.is_file():
            sys.exit(f"Error: '{src_path}' is not a file.")
        files = [src_path]
        default_output = src_path.parent / "resized"
    else:
        src_path = Path(args.source).expanduser().resolve()
        if not src_path.is_dir():
            sys.exit(f"Error: '{src_path}' is not a directory.")
        files = collect_images(src_path)
        if not files:
            sys.exit(f"No images found in: {src_path}")
        default_output = src_path / "resized"

    output_dir = Path(args.output).expanduser().resolve() if args.output else default_output
    output_dir.mkdir(parents=True, exist_ok=True)

    platforms = args.platform
    total_sizes = sum(len(PLATFORMS[p]) for p in platforms)

    print(f"\nImages     : {len(files)}")
    print(f"Platforms  : {', '.join(platforms)}")
    print(f"Sizes each : {total_sizes}")
    print(f"Output     : {output_dir}\n")

    total_written = 0
    total_errors  = 0

    for idx, img_path in enumerate(files, start=1):
        print(f"[{idx}/{len(files)}] {img_path.name}")
        results = resize_image(img_path, output_dir, platforms)
        ok    = sum(1 for _, s in results if s)
        errs  = sum(1 for _, s in results if not s)
        total_written += ok
        total_errors  += errs
        print(f"           {ok} files written" + (f", {errs} errors" if errs else ""))

    print(f"\n{'='*50}")
    print(f"Done.  {total_written} images written to: {output_dir}")
    if total_errors:
        print(f"       {total_errors} error(s) — see above for details.")
    print()


if __name__ == "__main__":
    main()
