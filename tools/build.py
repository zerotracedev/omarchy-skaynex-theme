#!/usr/bin/env python3
"""Build every Skaynex variant's Omarchy theme files from templates/.

    python3 tools/build.py            # theme files only (fast)
    python3 tools/build.py --art      # also re-render wallpapers and mockups first
"""

from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
ROOT = TOOLS.parent
sys.path.insert(0, str(TOOLS))

from skaynex_theme.builder import ThemeBuilder  # noqa: E402


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--art", action="store_true", help="re-render wallpapers and mockups first")
    args = parser.parse_args()

    if args.art:
        subprocess.run([sys.executable, "-I", str(TOOLS / "render.py"), "all"], check=True)

    for path in ThemeBuilder(ROOT).build_all():
        print(f"wrote {path.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
