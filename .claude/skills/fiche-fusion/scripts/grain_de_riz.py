"""Tileable height map of a 'grain de riz' (5-bar) aluminium tread plate, used as a bump texture in Blender.

Usage: grain_de_riz.py <out.png> [block_mm=20] [px=400]
Square blocks of 5 parallel grains, blocks alternating at 90 deg like a checker, the whole grid turned 45 deg to the
sheet edges. The checker repeats every block * sqrt(2) along the sheet axes: that is the tile size (printed).
Dimensions are typical of 5-bar plates (estimated, not measured on the real sheet).
"""
import math, sys
import numpy as np
from PIL import Image

out = sys.argv[1]
block = float(sys.argv[2]) if len(sys.argv) > 2 else 20.0
n = int(sys.argv[3]) if len(sys.argv) > 3 else 400
tile = block * math.sqrt(2)
pitch = block / 5
grain_l, grain_w = 0.82 * block, 0.62 * pitch

coords = (np.arange(n) + 0.5) * tile / n
x, y = np.meshgrid(coords, coords)
u = (x + y) / math.sqrt(2)          # grid axes, 45 deg to the sheet
v = (y - x) / math.sqrt(2)
i, j = np.floor(u / block), np.floor(v / block)
lu, lv = u - (i + 0.5) * block, v - (j + 0.5) * block
even = (i + j) % 2 == 0
along = np.where(even, lu, lv)      # along the grains
across = np.where(even, lv, lu)
h = np.zeros_like(x)
half = (grain_l - grain_w) / 2
for k in range(-2, 3):
    d = np.hypot(np.clip(np.abs(along) - half, 0, None), across - k * pitch) / (grain_w / 2)
    h = np.maximum(h, np.sqrt(np.clip(1 - d ** 2, 0, 1)))
Image.fromarray((h * 255).astype(np.uint8), 'L').save(out)
print('TILE_MM %.3f' % tile, out)
