"""Intro and loop videos for the Skaynex wallpapers, encoded the way Omarchy
expects them (docs/theming.md in the Omarchy source):

- an intro (backgrounds/intros/<still>.mp4) runs five to seven seconds, opens
  on the scene being set up and ends exactly on the still;
- a loop (backgrounds/loops/<still>.mp4) starts on the still and its last frame
  leads straight back into its first, under twenty seconds, H.264, one keyframe
  per loop, no B-frames, colour tags matching the matrix it was encoded with.

The scenes are functions of time (Wallpaper.render(moment=...)), so both
conditions hold exactly rather than by eye.
"""

from __future__ import annotations

import subprocess
from dataclasses import dataclass
from pathlib import Path

from PIL import Image, ImageChops

from .palette import Palette
from .wallpapers import Wallpaper


@dataclass(frozen=True)
class Clip:
    """What to render: an intro plays once and ends on the still; a loop repeats."""

    kind: str  # "intro" or "loop"
    seconds: float
    fps: int
    width: int
    height: int
    # A loop is one keyframe followed by hundreds of predicted frames, and the
    # rounding they accumulate shows as a jolt when the clip wraps back to its
    # keyframe; a lower CRF keeps that drift below what the eye can see.
    crf: int = 20

    @property
    def frames(self) -> int:
        return round(self.seconds * self.fps)

    def moment(self, index: int) -> float:
        if self.kind == "intro":
            # Runs 0 -> 1 inclusive: the last frame is the still itself.
            return index / (self.frames - 1)
        # Runs 0 -> 1 exclusive: frame N would equal frame 0, so it is left out.
        return index / self.frames


INTRO = Clip("intro", seconds=6.0, fps=30, width=2560, height=1440)
LOOP = Clip("loop", seconds=12.0, fps=24, width=1920, height=1080, crf=12)


class StaticGrain:
    """One grain pattern for every frame: grain that changed per frame would
    crawl on screen and cost most of the bitrate."""

    def __init__(self, size: tuple[int, int], strength: int = 6):
        noise = Image.effect_noise(size, 64).point(lambda v: max(0, v - 128) * strength // 128)
        self.layer = Image.merge("RGB", (noise, noise, noise))

    def apply(self, image: Image.Image) -> Image.Image:
        return ImageChops.add(image, self.layer)


class VideoEncoder:
    """Streams RGB frames into ffmpeg as H.264 with BT.709 colour tags."""

    def __init__(self, path: Path, clip: Clip):
        self.path = path
        self.clip = clip
        keyframes = ["-g", str(clip.frames), "-keyint_min", str(clip.frames), "-sc_threshold", "0"] \
            if clip.kind == "loop" else ["-g", str(clip.fps * 2)]
        command = [
            "ffmpeg", "-loglevel", "error", "-y",
            "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{clip.width}x{clip.height}", "-r", str(clip.fps),
            "-i", "-",
            "-an",
            "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p",
            "-c:v", "libx264", "-preset", "slow", "-crf", str(clip.crf), "-tune", "film",
            "-bf", "0", *keyframes,
            "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv",
            "-movflags", "+faststart",
            str(path),
        ]
        path.parent.mkdir(parents=True, exist_ok=True)
        self.process = subprocess.Popen(command, stdin=subprocess.PIPE)

    def write(self, frame: Image.Image) -> None:
        assert self.process.stdin is not None
        self.process.stdin.write(frame.convert("RGB").tobytes())

    def close(self) -> None:
        assert self.process.stdin is not None
        self.process.stdin.close()
        if self.process.wait() != 0:
            raise RuntimeError(f"ffmpeg failed for {self.path}")


def render_clip(scene: Wallpaper, palette: Palette, clip: Clip, path: Path) -> Path:
    """Encode to a temporary file and move it into place only when complete, so
    an interrupted render never leaves a truncated video for Omarchy to play."""
    partial = path.with_name(f".{path.stem}.partial{path.suffix}")
    grain = StaticGrain((clip.width, clip.height))
    encoder = VideoEncoder(partial, clip)
    try:
        for index in range(clip.frames):
            frame = scene.render(palette, clip.width, clip.height, moment=clip.moment(index), with_grain=False)
            encoder.write(grain.apply(frame))
        encoder.close()
    except BaseException:
        encoder.process.kill()
        partial.unlink(missing_ok=True)
        raise
    partial.replace(path)
    return path
