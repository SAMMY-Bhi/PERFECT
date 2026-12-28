import shutil,subprocess
def require_ffmpeg():
 p=shutil.which("ffmpeg")
 if not p: raise RuntimeError("FFmpeg is required. Install it and add it to PATH.")
 return p
def run(args):
 p=subprocess.run(args,capture_output=True,text=True)
 if p.returncode: raise RuntimeError(p.stderr[-3000:] or "FFmpeg failed.")
