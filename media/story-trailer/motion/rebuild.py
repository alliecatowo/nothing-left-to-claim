"""Rebuild the two picture inserts as silent, 24 fps, 1280 x 720 H.264."""
import argparse
import importlib.util
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent

def generate(script, callback, frames, size, quality, output, ffmpeg):
    spec = importlib.util.spec_from_file_location("drawing", script)
    drawing = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(drawing)
    paint = getattr(drawing, callback)
    # The ferry uses a 320 x 180 grid. Exact integer scaling preserves its paint.
    video_filter = "scale=1280:720:flags=neighbor:out_color_matrix=bt709:out_range=tv,setsar=1,format=yuv444p"
    with TemporaryDirectory(dir=output.parent) as scratch:
        movie = Path(scratch) / output.name
        cmd = [ffmpeg, "-hide_banner", "-v", "error", "-nostdin", "-y",
               "-f", "rawvideo", "-pixel_format", "rgb24", "-video_size", size,
               "-framerate", "24", "-i", "pipe:0", "-an", "-vf", video_filter,
               "-c:v", "libx264", "-preset", "slow", "-crf", str(quality),
               "-g", "24", "-colorspace", "bt709", "-color_primaries", "bt709",
               "-color_trc", "iec61966-2-1", "-color_range", "tv",
               "-movflags", "+faststart", str(movie)]
        with subprocess.Popen(cmd, stdin=subprocess.PIPE) as encoder:
            try:
                for index in range(frames):
                    encoder.stdin.write(paint(index).tobytes())
            finally:
                encoder.stdin.close()
            if encoder.wait():
                raise RuntimeError(f"FFmpeg failed rendering {output.name}")
        os.replace(movie, output)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ffmpeg", default="ffmpeg")
    parser.add_argument("--output", type=Path, default=HERE)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    generate(HERE/"ferry.py", "paint", 144, "320x180", 0, args.output/"ferry.mp4", args.ffmpeg)
    generate(HERE/"ticket-art"/"animate.py", "frame", 96, "1280x720", 12, args.output/"ticket.mp4", args.ffmpeg)

if __name__ == "__main__":
    main()
