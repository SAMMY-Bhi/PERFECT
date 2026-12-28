from pathlib import Path
import tempfile
from engine.media_utils import require_ffmpeg,run
def build_video(clips,out,narration=None,music=None,music_volume=.12,width=1280,height=720,fps=30):
 if not clips: raise ValueError("Add at least one video clip.")
 ff=require_ffmpeg()
 for c in clips:
  if not Path(c).is_file(): raise FileNotFoundError(c)
 with tempfile.TemporaryDirectory() as d:
  norm=[]
  for i,c in enumerate(clips):
   p=Path(d)/f"c{i}.mp4"
   run([ff,"-y","-i",c,"-an","-vf",f"scale={width}:{height}:force_original_aspect_ratio=decrease,pad={width}:{height}:(ow-iw)/2:(oh-ih)/2,setsar=1","-r",str(fps),"-c:v","libx264","-preset","veryfast","-pix_fmt","yuv420p",str(p)])
   norm.append(p)
  listing=Path(d)/"list.txt"; listing.write_text("".join(f"file '{p.as_posix()}'\n" for p in norm))
  joined=Path(d)/"joined.mp4"; run([ff,"-y","-f","concat","-safe","0","-i",str(listing),"-c","copy",str(joined)])
  args=[ff,"-y","-i",str(joined)]
  if narration: args+=["-i",narration]
  if music: args+=["-i",music]
  if narration and music: args+=["-filter_complex",f"[1:a]volume=1[voice];[2:a]volume={max(0,min(1,music_volume))}[bg];[voice][bg]amix=inputs=2:duration=first[a]","-map","0:v","-map","[a]","-c:a","aac"]
  elif narration: args+=["-map","0:v","-map","1:a","-c:a","aac"]
  elif music: args+=["-filter_complex",f"[1:a]volume={max(0,min(1,music_volume))}[a]","-map","0:v","-map","[a]","-c:a","aac"]
  else: args+=["-an"]
  args+=["-c:v","copy","-shortest","-movflags","+faststart",out]; run(args)
 if not Path(out).is_file(): raise RuntimeError("Final render failed.")
 return str(Path(out).resolve())
