"""Kaggle runtime diagnostics. Reports facts; does not pretend models were tested."""
import importlib.metadata
import os
import shutil
import torch

def runtime_report():
    lines = []
    lines.append(f"PyTorch: {torch.__version__}")
    lines.append(f"CUDA available: {torch.cuda.is_available()}")
    count = torch.cuda.device_count() if torch.cuda.is_available() else 0
    if count:
        lines.append(f"CUDA devices detected: {count}")
        for index in range(count):
            props = torch.cuda.get_device_properties(index)
            free, total = torch.cuda.mem_get_info(index)
            lines.append(
                f"GPU {index}: {props.name} | free {free / 1024**3:.1f} GB / "
                f"{total / 1024**3:.1f} GB"
            )
        if count >= 2:
            lines.append("Video mode: CogVideoX will try balanced placement across both GPUs.")
        else:
            lines.append("Video mode: single-GPU sequential CPU offload (slower).")
        lines.append("Voice mode: OmniVoice uses the GPU with the most free VRAM.")
    else:
        lines.append("GPU: None. Select GPU in Kaggle Notebook Settings and restart.")
    disk_root = "/kaggle/working" if os.path.isdir("/kaggle/working") else "/tmp"
    disk = shutil.disk_usage(disk_root)
    lines.append(f"Disk free: {disk.free / 1024**3:.1f} GB / {disk.total / 1024**3:.1f} GB")
    for package in ("gradio", "diffusers", "transformers", "omnivoice", "dropbox", "imageio-ffmpeg"):
        try:
            lines.append(f"{package}: {importlib.metadata.version(package)}")
        except importlib.metadata.PackageNotFoundError:
            lines.append(f"{package}: NOT INSTALLED")
    lines.append("Model inference status: NOT RUN until a real MP4 and WAV have been generated.")
    return "\n".join(lines)
