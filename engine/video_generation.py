"""Kaggle-aware text-to-video generation with CogVideoX-2B."""
from functools import lru_cache
from pathlib import Path
import gc

MODEL_ID = "zai-org/CogVideoX-2b"

def unload_video_pipeline():
    _load_pipeline.cache_clear()
    gc.collect()
    try:
        import torch
        if torch.cuda.is_available():
            torch.cuda.empty_cache()
    except Exception:
        pass

@lru_cache(maxsize=1)
def _load_pipeline():
    try:
        import torch
        from diffusers import CogVideoXPipeline
    except Exception as exc:
        raise RuntimeError("Video dependencies are missing. Run the Kaggle setup cells again.") from exc
    if not torch.cuda.is_available():
        raise RuntimeError("No Kaggle GPU detected. Select Settings → Accelerator → GPU and restart the session.")

    try:
        if torch.cuda.device_count() >= 2:
            # Kaggle T4x2: spread the model across both 16 GB cards.
            # Keep headroom for activations and CUDA context.
            memory = {index: "14GiB" for index in range(torch.cuda.device_count())}
            try:
                pipe = CogVideoXPipeline.from_pretrained(
                    MODEL_ID,
                    torch_dtype=torch.float16,
                    device_map="balanced",
                    max_memory=memory,
                )
            except Exception:
                # Safe fallback for device-map incompatibility on a changing runtime image.
                gc.collect()
                torch.cuda.empty_cache()
                pipe = CogVideoXPipeline.from_pretrained(MODEL_ID, torch_dtype=torch.float16)
                pipe.enable_sequential_cpu_offload()
        else:
            pipe = CogVideoXPipeline.from_pretrained(MODEL_ID, torch_dtype=torch.float16)
            # Sequential CPU offload is memory-conservative but can be very slow.
            pipe.enable_sequential_cpu_offload()
        pipe.vae.enable_slicing()
        pipe.vae.enable_tiling()
        return pipe
    except Exception as exc:
        raise RuntimeError(f"CogVideoX-2B could not load on this Kaggle GPU: {exc}") from exc

def generate_video(prompt, output_path, steps=20, seed=42):
    if not isinstance(prompt, str) or not prompt.strip():
        raise ValueError("Enter a video prompt.")
    steps = max(10, min(30, int(steps)))
    try:
        from engine.voice import unload_voice_model
        unload_voice_model()
        import torch
        from diffusers.utils import export_to_video
        pipe = _load_pipeline()
        generator = torch.Generator(device="cuda:0").manual_seed(int(seed))
        result = pipe(
            prompt=prompt.strip(),
            num_videos_per_prompt=1,
            num_inference_steps=steps,
            num_frames=49,
            guidance_scale=6.0,
            generator=generator,
        )
        frames = result.frames[0]
        if frames is None or len(frames) != 49:
            raise RuntimeError(f"Expected 49 generated frames; received {0 if frames is None else len(frames)}.")
        target = Path(output_path)
        target.parent.mkdir(parents=True, exist_ok=True)
        export_to_video(frames, str(target), fps=8)
    except Exception as exc:
        if isinstance(exc, ValueError):
            raise
        raise RuntimeError(
            "CogVideoX generation failed. Check Kaggle GPU memory, available disk, session quota and model compatibility. "
            f"Details: {exc}"
        ) from exc
    if not target.is_file() or target.stat().st_size < 1024:
        raise RuntimeError("CogVideoX did not produce a valid MP4 file.")
    return str(target.resolve())
