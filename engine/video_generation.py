"""Free-first text-to-video generation with CogVideoX-2B."""
from functools import lru_cache
from pathlib import Path

MODEL_ID = "zai-org/CogVideoX-2b"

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
        pipe = CogVideoXPipeline.from_pretrained(MODEL_ID, torch_dtype=torch.float16)
        # Sequential offload is deliberately memory-conservative for free Kaggle GPUs.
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
        import torch
        from diffusers.utils import export_to_video
        pipe = _load_pipeline()
        generator = torch.Generator(device="cuda").manual_seed(int(seed))
        result = pipe(
            prompt=prompt.strip(),
            num_videos_per_prompt=1,
            num_inference_steps=steps,
            num_frames=49,
            guidance_scale=6.0,
            generator=generator,
        )
        frames = result.frames[0]
        if not frames:
            raise RuntimeError("CogVideoX returned no frames.")
        target = Path(output_path)
        target.parent.mkdir(parents=True, exist_ok=True)
        export_to_video(frames, str(target), fps=8)
    except Exception as exc:
        if isinstance(exc, ValueError):
            raise
        raise RuntimeError(
            "CogVideoX generation failed. Kaggle GPU memory, session limits or model compatibility "
            f"may be the cause. Details: {exc}"
        ) from exc
    if not target.is_file() or target.stat().st_size == 0:
        raise RuntimeError("The video model did not produce a usable MP4.")
    return str(target.resolve())
