"""
Preprocess handwritten math submission images to mitigate VLM downscaling / low-contrast errors:
1. Fix EXIF orientation
2. Convert to clean high-contrast enhanced grayscale (autocontrast + sharpen)
3. Check minimum resolution and warn if blurry/too small
4. Split tall or wide multi-problem photos into overlapping zoomed tiles
"""

import argparse
import json
from pathlib import Path
from PIL import Image, ImageEnhance, ImageFilter, ImageOps

IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".webp", ".bmp"}


def enhance_handwriting(img: Image.Image) -> Image.Image:
    """Normalize orientation, clean lighting/paper background, and crisp up ink strokes."""
    img = ImageOps.exif_transpose(img)
    gray = img.convert("L")
    gray = ImageOps.autocontrast(gray, cutoff=1)
    gray = ImageEnhance.Contrast(gray).enhance(1.35)
    gray = gray.filter(ImageFilter.UnsharpMask(radius=1.4, percent=140, threshold=3))
    return gray


def split_tiles(
    img: Image.Image,
    max_tile_height: int = 1100,
    max_tile_width: int = 1600,
    overlap_ratio: float = 0.15,
) -> list[tuple[str, Image.Image]]:
    """Slice large images into overlapping tiles so small subscripts remain readable."""
    w, h = img.size
    if w <= max_tile_width and h <= max_tile_height:
        return [("full", img)]

    def compute_ranges(total: int, max_len: int) -> list[tuple[int, int]]:
        if total <= max_len:
            return [(0, total)]
        step = max(1, int(max_len * (1.0 - overlap_ratio)))
        ranges = []
        start = 0
        while start < total:
            end = min(total, start + max_len)
            ranges.append((start, end))
            if end == total:
                break
            start += step
        return ranges

    x_ranges = compute_ranges(w, max_tile_width)
    y_ranges = compute_ranges(h, max_tile_height)
    tiles = []
    for yi, (y0, y1) in enumerate(y_ranges, start=1):
        for xi, (x0, x1) in enumerate(x_ranges, start=1):
            tiles.append((f"r{yi}_c{xi}", img.crop((x0, y0, x1, y1))))
    return tiles


def process_directory(
    input_dir: Path,
    output_dir: Path,
    max_tile_height: int,
    max_tile_width: int,
) -> dict:
    if not input_dir.exists():
        raise FileNotFoundError(f"Input directory not found: {input_dir}")

    output_dir.mkdir(parents=True, exist_ok=True)
    files = sorted(
        p for p in input_dir.iterdir()
        if p.is_file() and p.suffix.lower() in IMAGE_EXTS
    )

    report = {"input_dir": str(input_dir), "output_dir": str(output_dir), "items": []}
    for src in files:
        with Image.open(src) as raw:
            enhanced = enhance_handwriting(raw)
            w, h = enhanced.size
            warnings = []
            if w < 800:
                warnings.append(f"low_resolution_width_{w}px_recommend_ge_1200px")

            enhanced_path = output_dir / f"{src.stem}_enhanced.png"
            enhanced.save(enhanced_path, format="PNG")

            tiles = split_tiles(
                enhanced,
                max_tile_height=max_tile_height,
                max_tile_width=max_tile_width,
            )
            tile_paths = []
            if len(tiles) > 1:
                for tag, tile_img in tiles:
                    tp = output_dir / f"{src.stem}_{tag}.png"
                    tile_img.save(tp, format="PNG")
                    tile_paths.append(str(tp))
            else:
                tile_paths.append(str(enhanced_path))

            report["items"].append(
                {
                    "source": str(src),
                    "size": [w, h],
                    "warnings": warnings,
                    "enhanced": str(enhanced_path),
                    "read_targets": tile_paths,
                }
            )
    return report


def main() -> None:
    parser = argparse.ArgumentParser(description="Preprocess handwritten calculus submissions")
    parser.add_argument("--input", required=True, help="Directory containing submitted photos")
    parser.add_argument("--output", required=True, help="Directory for enhanced images and tiles")
    parser.add_argument("--max-height", type=int, default=1100)
    parser.add_argument("--max-width", type=int, default=1600)
    args = parser.parse_args()

    report = process_directory(
        Path(args.input),
        Path(args.output),
        max_tile_height=args.max_height,
        max_tile_width=args.max_width,
    )
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
