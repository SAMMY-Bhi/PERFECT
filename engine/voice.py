"""Local narration and optional authorized speaker-conditioned XTTS synthesis."""
from pathlib import Path
from functools import lru_cache
import os

SUPPORTED_LANGUAGES = {"en", "es", "fr", "de", "it", "pt", "pl", "tr", "ru", "nl", "cs", "ar", "zh-cn", "ja", "ko", "hu"}

def _check_text(text):
    if not text or not text.strip():
        raise ValueError("Narration text is empty.")
    if len(text) > 12000:
        raise ValueError("Split long narration into smaller sections (12,000 characters max).")

def generate_basic_voice(text, out, rate=165):
    _check_text(text)
    try:
        import pyttsx3
    except Exception as exc:
        raise RuntimeError("Basic TTS needs pyttsx3 and a system speech engine such as eSpeak NG.") from exc
    target = Path(out); target.parent.mkdir(parents=True, exist_ok=True)
    engine = pyttsx3.init()
    engine.setProperty("rate", max(100, min(240, int(rate))))
    engine.save_to_file(text.strip(), str(target))
    engine.runAndWait()
    engine.stop()
    if not target.is_file() or target.stat().st_size == 0:
        raise RuntimeError("The speech engine did not create an audio file.")
    return str(target.resolve())

@lru_cache(maxsize=1)
def _load_xtts():
    try:
        from TTS.api import TTS
        import torch
    except Exception as exc:
        raise RuntimeError("Install requirements-voice.txt to enable XTTS voice cloning.") from exc
    return TTS("tts_models/multilingual/multi-dataset/xtts_v2", gpu=torch.cuda.is_available())

def clone_authorized_voice(text, reference, out, language="en", consent=False):
    _check_text(text)
    if not consent:
        raise PermissionError("Confirm that the uploaded sample is your own voice or used with the speaker's explicit permission.")
    if not reference or not Path(reference).is_file():
        raise ValueError("Upload a valid voice sample first.")
    if Path(reference).stat().st_size < 1024:
        raise ValueError("The voice sample is too small to be a usable recording.")
    language = (language or "en").lower()
    if language not in SUPPORTED_LANGUAGES:
        raise ValueError(f"Unsupported XTTS language: {language}")
    target = Path(out); target.parent.mkdir(parents=True, exist_ok=True)
    _load_xtts().tts_to_file(text=text.strip(), speaker_wav=str(reference), language=language, file_path=str(target))
    if not target.is_file() or target.stat().st_size == 0:
        raise RuntimeError("XTTS did not create the narration file.")
    return str(target.resolve())
