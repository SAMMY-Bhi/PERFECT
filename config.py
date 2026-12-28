import os
from pathlib import Path
ROOT = Path(__file__).resolve().parent
OUTPUT_DIR = Path(os.getenv("PERFECT_OUTPUT_DIR", ROOT / "outputs"))
VIDEO_MODEL_ID = os.getenv("PERFECT_VIDEO_MODEL", "damo-vilab/text-to-video-ms-1.7b")
DEVICE = os.getenv("PERFECT_DEVICE", "auto").lower()
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
def device_name():
    if DEVICE != "auto":
        return DEVICE
    try:
        import torch
        return "cuda" if torch.cuda.is_available() else "cpu"
    except Exception:
        return "cpu"
