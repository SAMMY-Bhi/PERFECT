"""Free-first text-to-video generation with CogVideoX-2B."""
from pathlib import Path
from functools import lru_cache

MODEL_ID = "zai-org/CogVideoX-2b"

@lru_cache(maxsize=1)
def _load_pipeline():
    try:
        import torch
        from diffusers import CogVideoXPipeline
    except Exception as exc:
        raise RuntimeError("Video dependencies are missing. Install requirements-video.txt in Kaggle.") from exc
    if not torch.cuda.is_available():
        raise RuntimeError("AI video generation requires a Kaggle GPU. In Notebook settings, select GPU.")
    pipe = CogVideoXPipeline.from_pretrained(MODEL_ID, torch_dtype=torch.float16)
    # Sequential offload and VAE tiling reduce peak GPU memory on free T4-class GPUs.
    pipe.enable_sequential_cpu_offload()
    pipe.vae.enable_slicing()
    pipe.vae.enable_tiling()
    return pipe

def generate_video(prompt, output_path, steps=20, seed=42):
    if not prompt or not prompt.strip():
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
        target = Path(output_path)
        target.parent.mkdir(parents=True, exist_ok=True)
        export_to_video(frames, str(target), fps=8)
    except Exception as exc:
        raise RuntimeError(
            "CogVideoX generation failed. Free Kaggle GPUs can run out of memory or time; "
            f"try fewer steps or restart the GPU session. Details: {exc}"
        ) from exc
    if not target.is_file() or target.stat().st_size == 0:
        raise RuntimeError("The video model did not produce a usable MP4.")
    return str(target.resolve())
