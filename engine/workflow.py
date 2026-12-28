"""End-to-end script -> scenes -> narration -> MP4 orchestration."""
from pathlib import Path
from datetime import datetime
from config import OUTPUT_DIR
from engine.script_tools import make_visual_prompts
from engine.video_generation import generate_video
from engine.voice import generate_basic_voice, clone_authorized_voice
from engine.video_builder import build_video
from engine.jobs import record

def produce_from_script(script, style="cinematic documentary", voice_mode="Basic local TTS",
                        voice_sample=None, language="en", consent=False, music=None,
                        music_volume=0.12, seconds_per_scene=3, fps=8, progress=None):
    if not script or not script.strip():
        raise ValueError("Enter a complete narration script.")
    prompts = make_visual_prompts(script, style)
    if not prompts:
        raise ValueError("No scenes could be created from the script.")
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    project_dir = OUTPUT_DIR / "projects" / f"auto_{stamp}"
    project_dir.mkdir(parents=True, exist_ok=True)
    clips = []
    total = len(prompts) + 2
    for index, prompt in enumerate(prompts, 1):
        if progress:
            progress((index - 1) / total, desc=f"Generating scene {index}/{len(prompts)}")
        clip = generate_video(prompt, seconds_per_scene, fps, 20, 7.5, 42 + index)
        clips.append(clip)
    if progress:
        progress(len(prompts) / total, desc="Creating narration")
    narration = str(project_dir / "narration.wav")
    if voice_mode == "Clone a supplied voice sample":
        clone_authorized_voice(script, voice_sample, narration, language, consent)
    else:
        generate_basic_voice(script, narration)
    if progress:
        progress((len(prompts) + 1) / total, desc="Rendering final MP4")
    final = str(project_dir / "final_video.mp4")
    build_video(clips, final, narration, music, music_volume)
    record("full_production", {"scenes": len(clips), "voice_mode": voice_mode}, final)
    if progress:
        progress(1.0, desc="Production complete")
    return final, "\n".join(clips), f"Completed: {len(clips)} scenes + narration."
