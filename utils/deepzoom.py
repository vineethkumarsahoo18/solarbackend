from __future__ import annotations
from pathlib import Path
from typing import Tuple
from PIL import Image
import math

# Simple DeepZoom tile generator (DZI-like)
# Output structure:
#   base_dir/
#     {key}.dzi (xml)
#     {key}_files/
#         {level}/
#            x_y.jpg


def _dzi_xml(width: int, height: int, tile_size: int = 256, overlap: int = 1, fmt: str = "jpg") -> str:
    return (
        f"<?xml version='1.0' encoding='UTF-8'?>\n"
        f"<Image TileSize='{tile_size}' Overlap='{overlap}' Format='{fmt}' xmlns='http://schemas.microsoft.com/deepzoom/2008'>\n"
        f"  <Size Width='{width}' Height='{height}'/>\n"
        f"</Image>\n"
    )


def _num_levels(width: int, height: int) -> int:
    max_dim = max(width, height)
    return int(math.ceil(math.log(max_dim, 2))) + 1


def generate_tiles(src_path: Path, out_dir: Path, key: str, tile_size: int = 256) -> Tuple[int, int, Path, Path]:
    out_dir.mkdir(parents=True, exist_ok=True)
    img = Image.open(src_path).convert("RGB")
    width, height = img.size

    files_dir = out_dir / f"{key}_files"
    files_dir.mkdir(parents=True, exist_ok=True)

    levels = _num_levels(width, height)

    # Create tiles
    for level in range(levels):
        # scale image to this level size
        scale = 2 ** (levels - level - 1)
        lvl_w = int(math.ceil(width / scale))
        lvl_h = int(math.ceil(height / scale))
        lvl_img = img.resize((lvl_w, lvl_h), Image.LANCZOS)

        lvl_dir = files_dir / str(level)
        lvl_dir.mkdir(parents=True, exist_ok=True)

        for y in range(0, lvl_h, tile_size):
            for x in range(0, lvl_w, tile_size):
                box = (x, y, min(x + tile_size, lvl_w), min(y + tile_size, lvl_h))
                tile = lvl_img.crop(box)
                tile_path = lvl_dir / f"{x // tile_size}_{y // tile_size}.jpg"
                tile.save(tile_path, format="JPEG", quality=85)

    # Write DZI xml
    dzi_path = out_dir / f"{key}.dzi"
    dzi_path.write_text(_dzi_xml(width, height), encoding="utf-8")
    return width, height, dzi_path, files_dir
