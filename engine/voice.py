"""Local narration generation using eSpeak NG."""
from __future__ import annotations
import shutil
import subprocess
from pathlib import Path

def generate_narration(text: str, output_path: str, voice: str = "en", speed: int = 155) -> str:
    """Create a WAV narration locally. Requires the espeak-ng executable."""
    text = (text or "").strip()
    if not text:
        raise ValueError("Please enter a narration script.")
    executable = shutil.which("espeak-ng") or shutil.which("espeak")
    if not executable:
        raise RuntimeError("eSpeak NG was not found. Install it first (Kaggle/Linux: apt-get install espeak-ng).")
    target = Path(output_path)
    target.parent.mkdir(parents=True, exist_ok=True)
    safe_speed = max(100, min(int(speed), 220))
    subprocess.run([executable, "-v", voice, "-s", str(safe_speed), "-w", str(target), text],
                   check=True, capture_output=True, text=True)
    if not target.exists() or target.stat().st_size == 0:
        raise RuntimeError("Narration generation did not produce an audio file.")
    return str(target)
