"""Real Diffusers text-to-video inference with lazy model loading."""
import hashlib
from config import VIDEO_MODEL_ID, device_name, OUTPUT_DIR
from engine.media_utils import require_ffmpeg
_PIPE = None

def _torch():
    try:
        import torch
        return torch
    except Exception as exc:
        raise RuntimeError("PyTorch is missing. Install a compatible build, then requirements-video.txt.") from exc

def generate_video(prompt, seconds=3, fps=8, steps=25, guidance=7.5, seed=42):
    if not prompt or not prompt.strip():
        raise ValueError("Enter a scene prompt.")
    seconds, fps, steps = int(seconds), int(fps), int(steps)
    if not 1 <= seconds <= 6: raise ValueError("Choose 1–6 seconds per clip.")
    if not 4 <= fps <= 16: raise ValueError("FPS must be between 4 and 16.")
    if not 10 <= steps <= 50: raise ValueError("Inference steps must be between 10 and 50.")
    require_ffmpeg()
    torch = _torch()
    try:
        from diffusers import DiffusionPipeline
        from diffusers.utils import export_to_video
    except Exception as exc:
        raise RuntimeError("Install requirements-video.txt and restart the runtime.") from exc
    global _PIPE
    dev = device_name()
    if dev == "cuda" and not torch.cuda.is_available():
        raise RuntimeError("CUDA was selected but no CUDA GPU is available. Set PERFECT_DEVICE=auto.")
    if _PIPE is None:
        dtype = torch.float16 if dev == "cuda" else torch.float32
        try:
            _PIPE = DiffusionPipeline.from_pretrained(VIDEO_MODEL_ID, torch_dtype=dtype).to(dev)
            if dev == "cuda" and hasattr(_PIPE, "enable_vae_slicing"): _PIPE.enable_vae_slicing()
        except Exception as exc:
            _PIPE = None
            raise RuntimeError(f"Could not load model '{VIDEO_MODEL_ID}'. Check internet, model access, RAM/VRAM and package compatibility: {exc}") from exc
    generator = torch.Generator(device="cuda" if dev == "cuda" else "cpu").manual_seed(int(seed))
    try:
        result = _PIPE(prompt.strip(), num_frames=seconds * fps, num_inference_steps=steps,
                       guidance_scale=float(guidance), generator=generator)
        frames = result.frames[0]
    except Exception as exc:
        raise RuntimeError(f"Text-to-video inference failed: {exc}") from exc
    digest = hashlib.sha1(f"{prompt}|{seed}".encode("utf-8")).hexdigest()[:12]
    path = OUTPUT_DIR / f"scene_{digest}.mp4"
    export_to_video(frames, str(path), fps=fps)
    if not path.is_file() or path.stat().st_size == 0:
        raise RuntimeError("The video model returned no usable MP4 file.")
    return str(path.resolve())

def model_status():
    try:
        import diffusers
        version = getattr(diffusers, "__version__", "unknown")
    except Exception:
        return "Video dependencies missing; install requirements-video.txt."
    try:
        import torch
        torch_info = f"PyTorch {torch.__version__}; CUDA available: {torch.cuda.is_available()}"
    except Exception:
        torch_info = "PyTorch missing"
    return f"Diffusers {version}; {torch_info}; configured model: {VIDEO_MODEL_ID}; device: {device_name()}"
