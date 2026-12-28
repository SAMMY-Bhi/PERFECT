from pathlib import Path
import torch
from config import VIDEO_MODEL_ID,device_name,OUTPUT_DIR
from engine.media_utils import require_ffmpeg
_PIPE=None
def generate_video(prompt,seconds=3,fps=8,steps=25,guidance=7.5,seed=42):
 if not prompt or not prompt.strip(): raise ValueError("Enter a scene prompt.")
 if not 1<=int(seconds)<=6: raise ValueError("Choose 1–6 seconds per clip.")
 if not 4<=int(fps)<=16: raise ValueError("FPS must be between 4 and 16.")
 require_ffmpeg()
 try:
  from diffusers import DiffusionPipeline
  from diffusers.utils import export_to_video
 except Exception as e: raise RuntimeError("Install requirements-video.txt first.") from e
 global _PIPE
 if _PIPE is None:
  dev=device_name(); dtype=torch.float16 if dev=="cuda" else torch.float32
  _PIPE=DiffusionPipeline.from_pretrained(VIDEO_MODEL_ID,torch_dtype=dtype).to(dev)
 gen=torch.Generator(device=device_name()).manual_seed(int(seed))
 try:
  result=_PIPE(prompt.strip(),num_frames=int(seconds)*int(fps),num_inference_steps=int(steps),guidance_scale=float(guidance),generator=gen)
  frames=result.frames[0]
 except Exception as e: raise RuntimeError(f"Text-to-video inference failed: {e}") from e
 path=OUTPUT_DIR/f"scene_{abs(hash((prompt,seed)))%99999999}.mp4"
 export_to_video(frames,str(path),fps=int(fps))
 return str(path.resolve())
def model_status():
 try: import diffusers
 except Exception: return "Video dependencies missing; install requirements-video.txt."
 try: dev=device_name()
 except Exception: dev="unknown"
 return f"Video inference dependencies found. Configured model: {VIDEO_MODEL_ID}; device: {dev}"
