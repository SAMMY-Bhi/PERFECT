"""Audio input normalization for OmniVoice reference samples."""
from pathlib import Path
import subprocess

def normalize_reference_audio(source_path, destination_path):
    source = Path(source_path)
    target = Path(destination_path)
    if not source.is_file():
        raise FileNotFoundError("Reference audio file was not found.")
    try:
        import imageio_ffmpeg
        import soundfile as sf
    except Exception as exc:
        raise RuntimeError("Audio tools are missing. Re-run the Kaggle setup cell.") from exc

    target.parent.mkdir(parents=True, exist_ok=True)
    command = [
        imageio_ffmpeg.get_ffmpeg_exe(), "-y", "-i", str(source),
        "-vn", "-ac", "1", "-ar", "24000", "-c:a", "pcm_s16le",
        str(target),
    ]
    result = subprocess.run(command, capture_output=True, text=True, timeout=120)
    if result.returncode != 0 or not target.is_file():
        detail = (result.stderr or "Unknown FFmpeg error")[-1200:]
        raise ValueError(f"Could not decode the reference audio. {detail}")
    info = sf.info(str(target))
    duration = info.frames / float(info.samplerate)
    if duration < 3 or duration > 15:
        target.unlink(missing_ok=True)
        raise ValueError("Use a clear 3–10 second reference recording (maximum accepted: 15 seconds).")
    if info.channels != 1 or info.samplerate != 24000:
        raise ValueError("Reference audio conversion did not produce mono 24 kHz audio.")
    return str(target.resolve())
