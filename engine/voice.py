"""Consent-gated multilingual voice cloning with OmniVoice."""
from functools import lru_cache
from pathlib import Path
import gc
from engine.audio_utils import normalize_reference_audio

def _check_text(text, label):
    if not isinstance(text, str) or not text.strip():
        raise ValueError(f"{label} is empty.")
    if len(text) > 6000:
        raise ValueError("Keep each generation under 6,000 characters for free Kaggle sessions.")

def unload_voice_model():
    _load_model.cache_clear()
    gc.collect()
    try:
        import torch
        if torch.cuda.is_available():
            torch.cuda.empty_cache()
    except Exception:
        pass

@lru_cache(maxsize=1)
def _load_model():
    try:
        import torch
        from omnivoice import OmniVoice
    except Exception as exc:
        raise RuntimeError("OmniVoice is not installed. Run the Kaggle setup cells again.") from exc
    if not torch.cuda.is_available():
        raise RuntimeError("No Kaggle GPU detected. Select Settings → Accelerator → GPU and restart the session.")
    try:
        # Choose the GPU with the most currently free VRAM. The video pipeline is
        # unloaded before this point, so OmniVoice can use one card by itself.
        free_by_device = [torch.cuda.mem_get_info(i)[0] for i in range(torch.cuda.device_count())]
        device_index = max(range(len(free_by_device)), key=free_by_device.__getitem__)
        return OmniVoice.from_pretrained(
            "k2-fsa/OmniVoice",
            device_map=f"cuda:{device_index}",
            dtype=torch.float16,
        )
    except Exception as exc:
        raise RuntimeError(f"OmniVoice could not load on this Kaggle GPU: {exc}") from exc

def clone_authorized_voice(text, reference_audio, reference_text, output_path, consent=False, language="Auto"):
    _check_text(text, "Text to speak")
    _check_text(reference_text, "Reference transcript")
    if not consent:
        raise PermissionError("The speaker must explicitly agree to voice cloning and this intended use.")
    if not reference_audio or not Path(reference_audio).is_file():
        raise ValueError("Upload a valid speaker reference recording.")

    target = Path(output_path)
    target.parent.mkdir(parents=True, exist_ok=True)
    normalized = target.with_name(target.stem + "_reference.wav")
    try:
        from engine.video_generation import unload_video_pipeline
        unload_video_pipeline()
        import soundfile as sf
        normalized_path = normalize_reference_audio(reference_audio, normalized)
        model = _load_model()
        kwargs = {
            "text": text.strip(),
            "ref_audio": normalized_path,
            "ref_text": reference_text.strip(),
        }
        if language and language != "Auto":
            kwargs["language"] = language
        generated = model.generate(**kwargs)
        if not generated or generated[0] is None or len(generated[0]) == 0:
            raise RuntimeError("OmniVoice returned no audio.")
        sf.write(str(target), generated[0], 24000)
    except Exception as exc:
        if isinstance(exc, (ValueError, PermissionError)):
            raise
        raise RuntimeError(
            "Voice generation failed. Check Kaggle GPU memory, model download, language and sample quality. "
            f"Details: {exc}"
        ) from exc
    finally:
        normalized.unlink(missing_ok=True)
    if not target.is_file() or target.stat().st_size < 1024:
        raise RuntimeError("OmniVoice did not produce a valid WAV file.")
    return str(target.resolve())
