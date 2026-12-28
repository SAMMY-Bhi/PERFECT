"""Text-to-video and image-to-video inference using Diffusers pipelines."""
import hashlib
from pathlib import Path
from config import VIDEO_MODEL_ID, device_name, OUTPUT_DIR
from engine.media_utils import require_ffmpeg

_TEXT_PIPE = None
_IMAGE_PIPE = None
IMAGE_VIDEO_MODEL_ID = "stabilityai/stable-video-diffusion-img2vid-xt"

def _torch():
    try:
        import torch
        return torch
    except Exception as exc:
        raise RuntimeError("PyTorch is missing. Install a compatible build, then requirements-video.txt.") from exc

def _load_text_pipeline(torch, dev):
    global _TEXT_PIPE
    if _TEXT_PIPE is None:
        from diffusers import DiffusionPipeline
        dtype = torch.float16 if dev == "cuda" else torch.float32
        _TEXT_PIPE = DiffusionPipeline.from_pretrained(VIDEO_MODEL_ID, torch_dtype=dtype).to(dev)
        if dev == "cuda" and hasattr(_TEXT_PIPE, "enable_vae_slicing"):
            _TEXT_PIPE.enable_vae_slicing()
    return _TEXT_PIPE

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
        from diffusers.utils import export_to_video
        dev = device_name()
        if dev == "cuda" and not torch.cuda.is_available():
            raise RuntimeError("CUDA selected but no CUDA GPU is available.")
        pipe = _load_text_pipeline(torch, dev)
        generator = torch.Generator(device="cuda" if dev == "cuda" else "cpu").manual_seed(int(seed))
        result = pipe(prompt.strip(), num_frames=seconds * fps, num_inference_steps=steps,
                      guidance_scale=float(guidance), generator=generator)
        frames = result.frames[0]
        digest = hashlib.sha1(f"{prompt}|{seed}".encode("utf-8")).hexdigest()[:12]
        path = OUTPUT_DIR / f"text_scene_{digest}.mp4"
        export_to_video(frames, str(path), fps=fps)
    except Exception as exc:
        raise RuntimeError(f"Text-to-video generation failed. Check model compatibility, memory and dependencies: {exc}") from exc
    if not path.is_file() or path.stat().st_size == 0:
        raise RuntimeError("The video model returned no usable MP4 file.")
    return str(path.resolve())

def generate_image_video(image_path, frames=25, fps=7, motion_bucket=127, noise_aug=0.02, seed=42):
    """Animate one uploaded image with Stable Video Diffusion."""
    if not image_path or not Path(image_path).is_file():
        raise ValueError("Upload a source image first.")
    frames, fps = int(frames), int(fps)
    if not 14 <= frames <= 25: raise ValueError("Choose 14–25 frames.")
    if not 5 <= fps <= 12: raise ValueError("Choose 5–12 FPS.")
    require_ffmpeg()
    torch = _torch()
    try:
        from diffusers import StableVideoDiffusionPipeline
        from diffusers.utils import load_image, export_to_video
        from PIL import Image
        dev = device_name()
        if dev != "cuda" or not torch.cuda.is_available():
            raise RuntimeError("Stable Video Diffusion image-to-video requires a CUDA GPU in this configuration.")
        global _IMAGE_PIPE
        if _IMAGE_PIPE is None:
            _IMAGE_PIPE = StableVideoDiffusionPipeline.from_pretrained(
                IMAGE_VIDEO_MODEL_ID, torch_dtype=torch.float16, variant="fp16"
            )
            _IMAGE_PIPE.enable_model_cpu_offload()
            _IMAGE_PIPE.enable_vae_slicing()
        image = load_image(image_path).convert("RGB").resize((1024, 576))
        generator = torch.Generator(device="cuda").manual_seed(int(seed))
        result = _IMAGE_PIPE(image, num_frames=frames, decode_chunk_size=4,
                             motion_bucket_id=int(motion_bucket),
                             noise_aug_strength=float(noise_aug), generator=generator)
        digest = hashlib.sha1(f"{image_path}|{seed}".encode("utf-8")).hexdigest()[:12]
        path = OUTPUT_DIR / f"image_scene_{digest}.mp4"
        export_to_video(result.frames[0], str(path), fps=fps)
    except Exception as exc:
        raise RuntimeError(f"Image-to-video generation failed. SVD needs a compatible CUDA GPU and substantial VRAM: {exc}") from exc
    if not path.is_file() or path.stat().st_size == 0:
        raise RuntimeError("Image-to-video model returned no usable MP4 file.")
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
    return (f"Diffusers {version}; {torch_info}; text-to-video: {VIDEO_MODEL_ID}; "
            f"image-to-video: {IMAGE_VIDEO_MODEL_ID}; device: {device_name()}")
