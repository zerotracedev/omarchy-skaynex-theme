#!/usr/bin/env python3
"""Render the twelve gallery scenes (night + Frost twin) for one accent.

    python3 tools/skaynex_gallery.py <accent|#rrggbb> <theme dir> [--seeds 1 2] [--size 2560x1440]
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from skaynex_art.derive import resolve_palette  # noqa: E402
from skaynex_art.frost import frost  # noqa: E402
from skaynex_art.gallery import GALLERY  # noqa: E402

p = argparse.ArgumentParser()
p.add_argument("spec"); p.add_argument("theme", type=Path)
p.add_argument("--seeds", type=int, nargs="+", default=[1, 2]); p.add_argument("--size", default="2560x1440")
a = p.parse_args()
w, h = map(int, a.size.split("x"))
pal = resolve_palette(a.spec)
night, day = a.theme / "backgrounds", a.theme / "frost" / "backgrounds"
night.mkdir(parents=True, exist_ok=True); day.mkdir(parents=True, exist_ok=True)
for i, scene in enumerate(GALLERY):
    for seed in a.seeds:
        name = f"{5 + i:02d}-gallery-{scene.slug}-{seed}.jpg"
        scene.render(pal, w, h, day=False, seed=seed).save(night / name, quality=92)
        scene.render(frost(pal), w, h, day=True, seed=seed).save(day / name, quality=92)
        print("wrote", name, flush=True)
