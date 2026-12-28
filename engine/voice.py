"""Consent-gated multilingual voice cloning using the open OmniVoice model."""
from pathlib import Path
from functools import lru_cache

def _check_text(text, label):
    if not text or not text.strip():
        raise ValueError(f"{label} is empty.")
    if len(text) > 6000:
        raise ValueError("Keep each voice generation under 6,000 characters to fit free GPU sessions.")

@lru_cache(maxsize=1)
def _load_model():
    try:
        import torch
        from omnivoice import OmniVoice
    except Exception as exc:
        raise RuntimeError("Voice model dependencies are missing. Install requirements-voice.txt in Kaggle.") from exc
    if not torch.cuda.is_available():
        raise RuntimeError("Voice cloning needs a Kaggle GPU session. In Notebook settings, select GPU.")
    return OmniVoice.from_pretrained(
        "k2-fsa/OmniVoice",
        device_map="cuda:0",
        dtype=torch.float16,
    )

def clone_authorized_voice(text, reference_audio, reference_text, output_path, consent=False):
    _check_text(text, "Text to speak")
    _check_text(reference_text, "Reference transcript")
    if not consent:
        raise PermissionError("The speaker must explicitly agree to voice cloning and the intended use.")
    if not reference_audio or not Path(reference_audio).is_file():
        raise ValueError("Upload a valid speaker reference recording.")
    if Path(reference_audio).stat().st_size < 1024:
        raise ValueError("The reference recording is too small.")
    try:
        import soundfile as sf
        model = _load_model()
        audio = model.generate(
            text=text.strip(),
            ref_audio=str(reference_audio),
            ref_text=reference_text.strip(),
        )
        if not audio:
            raise RuntimeError("The voice model returned no audio.")
        target = Path(output_path)
        target.parent.mkdir(parents=True, exist_ok=True)
        sf.write(str(target), audio[0], 24000)
    except Exception as exc:
        if isinstance(exc, (ValueError, PermissionError, RuntimeError)):
            raise
        raise RuntimeError(f"Voice cloning failed. Check GPU memory, model download and reference audio: {exc}") from exc
    if not target.is_file() or target.stat().st_size == 0:
        raise RuntimeError("No usable WAV file was generated.")
    return str(target.resolve())
