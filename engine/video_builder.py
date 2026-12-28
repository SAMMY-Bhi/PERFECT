"""Build a narrated MP4 from user-provided clips with FFmpeg."""
from __future__ import annotations
import shutil
import subprocess
import tempfile
from pathlib import Path

SUPPORTED = {".mp4", ".mov", ".mkv", ".webm", ".avi", ".m4v"}

def _run(command: list[str]) -> None:
    result = subprocess.run(command, capture_output=True, text=True)
    if result.returncode:
        raise RuntimeError((result.stderr or result.stdout or "FFmpeg failed")[-3500:])

def build_video(clips: list[str], narration: str, output_path: str, width: int = 1280, height: int = 720) -> str:
    """Normalize clips, concatenate them, and mix in narration audio."""
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        raise RuntimeError("FFmpeg is missing. Install FFmpeg and try again.")
    valid = [Path(p) for p in (clips or []) if p and Path(p).is_file()]
    if not valid:
        raise ValueError("Upload at least one video clip.")
    if not narration or not Path(narration).is_file():
        raise ValueError("Narration audio was not created.")
    if any(p.suffix.lower() not in SUPPORTED for p in valid):
        raise ValueError("One or more uploaded files are not supported video formats.")
    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="perfect_video_") as temp_dir:
        temp = Path(temp_dir)
        normalized = []
        for index, clip in enumerate(valid):
            target = temp / f"clip_{index:03d}.mp4"
            _run([ffmpeg, "-y", "-i", str(clip), "-an",
                  "-vf", f"scale={width}:{height}:force_original_aspect_ratio=increase,crop={width}:{height},setsar=1,fps=25",
                  "-c:v", "libx264", "-preset", "veryfast", "-pix_fmt", "yuv420p",
                  "-movflags", "+faststart", str(target)])
            normalized.append(target)
        concat_file = temp / "clips.txt"
        concat_file.write_text("".join(f"file '{p.as_posix()}'\n" for p in normalized), encoding="utf-8")
        silent_video = temp / "joined.mp4"
        _run([ffmpeg, "-y", "-f", "concat", "-safe", "0", "-i", str(concat_file), "-c", "copy", str(silent_video)])
        _run([ffmpeg, "-y", "-i", str(silent_video), "-i", narration,
              "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy", "-c:a", "aac",
              "-b:a", "160k", "-shortest", "-movflags", "+faststart", str(output)])
    return str(output)
