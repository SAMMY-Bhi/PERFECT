"""Kaggle runtime diagnostics. Reports facts; does not pretend models were tested."""
import importlib.metadata
import shutil
import torch

def runtime_report():
    lines = []
    lines.append(f"PyTorch: {torch.__version__}")
    lines.append(f"CUDA available: {torch.cuda.is_available()}")
    if torch.cuda.is_available():
        lines.append(f"CUDA runtime: {torch.version.cuda}")
        for index in range(torch.cuda.device_count()):
            props = torch.cuda.get_device_properties(index)
            free, total = torch.cuda.mem_get_info(index)
            lines.append(
                f"GPU {index}: {props.name} | free {free / 1024**3:.1f} GB / "
                f"{total / 1024**3:.1f} GB"
            )
    else:
        lines.append("GPU: None. Select GPU in Kaggle Notebook Settings and restart.")
    disk = shutil.disk_usage("/kaggle/working" if __import__("os").path.isdir("/kaggle/working") else "/tmp")
    lines.append(f"Disk free: {disk.free / 1024**3:.1f} GB / {disk.total / 1024**3:.1f} GB")
    for package in ("gradio", "diffusers", "transformers", "omnivoice", "dropbox", "imageio-ffmpeg"):
        try:
            lines.append(f"{package}: {importlib.metadata.version(package)}")
        except importlib.metadata.PackageNotFoundError:
            lines.append(f"{package}: NOT INSTALLED")
    lines.append("Model inference status: NOT RUN until you generate a real MP4 and WAV.")
    return "\n".join(lines)
