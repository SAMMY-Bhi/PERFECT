"""Create a simple SRT caption track from supplied narration text."""
import re
from pathlib import Path

def _stamp(seconds: float) -> str:
    ms = int(max(0, seconds) * 1000)
    h, ms = divmod(ms, 3600000); m, ms = divmod(ms, 60000); s, ms = divmod(ms, 1000)
    return f"{h:02}:{m:02}:{s:02},{ms:03}"

def create_srt(text: str, output: str, seconds_per_caption: float = 3.5) -> str:
    chunks = [x.strip() for x in re.split(r"(?<=[.!?۔])\s+", (text or "").strip()) if x.strip()]
    if not chunks:
        raise ValueError("Caption text is empty.")
    lines = []
    for i, chunk in enumerate(chunks, 1):
        start = (i - 1) * seconds_per_caption
        lines += [str(i), f"{_stamp(start)} --> {_stamp(start + seconds_per_caption)}", chunk, ""]
    path = Path(output); path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines), encoding="utf-8")
    return str(path.resolve())
