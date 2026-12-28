from pathlib import Path
from datetime import datetime
import gradio as gr
from config import OUTPUT_DIR, VIDEO_MODEL_ID, device_name
from engine.video_generation import generate_video, generate_image_video, model_status
from engine.voice import generate_basic_voice, clone_authorized_voice
from engine.video_builder import build_video
from engine.jobs import record
from engine.script_tools import make_visual_prompts
from engine.project import create_project, load_project
from engine.workflow import produce_from_script
from engine.captions import create_srt

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

def gen(prompt, seconds, fps, steps, guidance, seed):
    output = generate_video(prompt, int(seconds), int(fps), int(steps), float(guidance), int(seed))
    record("video", {"prompt": prompt}, output)
    return output, "AI clip generated."

def image_video(image, frames, fps, motion, noise, seed):
    output = generate_image_video(image, int(frames), int(fps), int(motion), float(noise), int(seed))
    record("image_to_video", {"frames": int(frames)}, output)
    return output, "Image-to-video clip generated."

def voice(text, mode, reference, language, rate, consent):
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    output = str(OUTPUT_DIR / f"narration_{stamp}.wav")
    if mode == "Clone a supplied voice sample":
        output = clone_authorized_voice(text, reference, output, language, bool(consent))
    else:
        output = generate_basic_voice(text, output, rate)
    record("voice", {"mode": mode, "language": language}, output)
    return output, "Narration created successfully."

def render(files, narration, music, music_volume, name):
    paths = [x if isinstance(x, str) else x.get("path") for x in (files or [])]
    paths = [x for x in paths if x]
    if not paths:
        raise gr.Error("Upload at least one video clip.")
    clean = "".join(c for c in (name or "perfect_video") if c.isalnum() or c in "_-") or "perfect_video"
    output = str(OUTPUT_DIR / f"{clean}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.mp4")
    build_video(paths, output, narration or None, music or None, float(music_volume))
    record("render", {"clips": len(paths)}, output)
    return output, "Final MP4 exported."

def plan_scenes(script, style):
    prompts = make_visual_prompts(script, style)
    return "\n\n".join(f"SCENE {i}: {p}" for i, p in enumerate(prompts, 1))

def make_captions(text):
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    output = str(OUTPUT_DIR / f"captions_{stamp}.srt")
    return create_srt(text, output)

def new_project(name, topic):
    if not name or not name.strip():
        raise gr.Error("Enter a project name.")
    folder = create_project(name, topic)
    return folder, f"Project folder created: {folder}"

def full_production(script, style, voice_mode, voice_sample, language, consent, music, music_volume, seconds, fps, progress=gr.Progress()):
    return produce_from_script(script, style, voice_mode, voice_sample, language, consent, music, music_volume, seconds, fps, progress)

def status():
    try:
        device = device_name()
    except Exception as exc:
        device = f"Unavailable ({exc})"
    return (f"Device: {device}\nConfigured video model: {VIDEO_MODEL_ID}\n"
            f"{model_status()}\nFFmpeg is required for final rendering.\n"
            "Model weights download at runtime; they are not stored in this repository.")

with gr.Blocks(title="PERFECT AI Creator Studio", theme=gr.themes.Soft()) as demo:
    gr.Markdown("# PERFECT · AI Creator Studio\n### Plan scenes · Generate clips · Create narration · Export MP4")
    with gr.Tabs():
        with gr.Tab("Project"):
            project_name = gr.Textbox(label="Project name", value="my_first_video")
            topic = gr.Textbox(label="Video topic / notes", lines=3)
            create_btn = gr.Button("Create project", variant="primary")
            project_path = gr.Textbox(label="Project folder", interactive=False)
            project_msg = gr.Textbox(label="Status", interactive=False)
            create_btn.click(new_project, [project_name, topic], [project_path, project_msg])
        with gr.Tab("Script & Scenes"):
            script = gr.Textbox(label="Paste your script or scene notes", lines=9)
            style = gr.Dropdown(["cinematic documentary", "realistic educational", "historical film", "nature documentary", "minimal animation"], value="cinematic documentary", label="Visual style")
            plan_btn = gr.Button("Create scene prompts", variant="primary")
            scene_prompts = gr.Textbox(label="Generated visual prompts (offline scene splitter)", lines=12)
            plan_btn.click(plan_scenes, [script, style], scene_prompts)
            gr.Markdown("This helper splits your supplied text and formats visual prompts. It is not an online AI scriptwriter.")
        with gr.Tab("AI Video"):
            prompt = gr.Textbox(label="Scene prompt", lines=4, placeholder="Describe one short visual scene...")
            with gr.Row():
                seconds = gr.Slider(1, 6, value=3, step=1, label="Seconds")
                fps = gr.Slider(4, 16, value=8, step=1, label="FPS")
            with gr.Row():
                steps = gr.Slider(10, 50, value=25, step=1, label="Inference steps")
                guidance = gr.Slider(1, 12, value=7.5, label="Guidance")
                seed = gr.Number(value=42, precision=0, label="Seed")
            generate_btn = gr.Button("Generate AI clip", variant="primary")
            generated_video = gr.Video(label="Generated clip")
            video_msg = gr.Textbox(label="Status", interactive=False)
            generate_btn.click(gen, [prompt, seconds, fps, steps, guidance, seed], [generated_video, video_msg])
        with gr.Tab("Image to Video"):
            source_image = gr.Image(type="filepath", label="Upload an image to animate")
            with gr.Row():
                image_frames = gr.Slider(14, 25, value=25, step=1, label="Frames")
                image_fps = gr.Slider(5, 12, value=7, step=1, label="FPS")
            with gr.Row():
                motion = gr.Slider(1, 255, value=127, step=1, label="Motion strength")
                noise = gr.Slider(0, 0.1, value=0.02, label="Image variation")
                image_seed = gr.Number(value=42, precision=0, label="Seed")
            image_btn = gr.Button("Animate image", variant="primary")
            image_video_output = gr.Video(label="Generated image-to-video clip")
            image_video_status = gr.Textbox(label="Status", interactive=False)
            image_btn.click(image_video, [source_image, image_frames, image_fps, motion, noise, image_seed], [image_video_output, image_video_status])
            gr.Markdown("This uses Stable Video Diffusion, not Kling/PixVerse. It requires a compatible CUDA GPU and can be memory-intensive.")
        with gr.Tab("Voice Studio"):
            narration_text = gr.Textbox(label="Narration script", lines=9)
            voice_mode = gr.Radio(["Basic local TTS", "Clone a supplied voice sample"], value="Basic local TTS", label="Voice mode")
            voice_sample = gr.Audio(type="filepath", label="Upload the speaker voice sample (WAV recommended)")
            consent = gr.Checkbox(label="I confirm the speaker explicitly agreed to this voice cloning and use.", value=False)
            language = gr.Dropdown(["en", "ar", "es", "fr", "de", "it", "pt", "tr", "ru", "zh-cn", "ja", "ko"], value="en", label="XTTS language")
            rate = gr.Slider(100, 240, value=165, step=5, label="Basic TTS speed")
            voice_btn = gr.Button("Create narration", variant="primary")
            audio_output = gr.Audio(type="filepath", label="Narration output")
            voice_msg = gr.Textbox(label="Status", interactive=False)
            voice_btn.click(voice, [narration_text, voice_mode, voice_sample, language, rate, consent], [audio_output, voice_msg])
            gr.Markdown("The uploaded sample is used as a speaker reference. Use only a voice whose speaker has explicitly agreed to cloning and the intended use. Keep recordings private; never commit them to GitHub. Similarity varies by sample quality, language and model; no percentage match is guaranteed.")
        with gr.Tab("Final Video"):
            clips = gr.File(file_count="multiple", file_types=[".mp4", ".mov", ".mkv", ".webm", ".avi"], type="filepath", label="Video clips (upload in desired order)")
            narration_file = gr.Audio(type="filepath", label="Narration (optional)")
            music_file = gr.Audio(type="filepath", label="Licensed background music (optional)")
            music_volume = gr.Slider(0, 1, value=0.12, label="Background music volume")
            output_name = gr.Textbox(value="perfect_video", label="Output name")
            render_btn = gr.Button("Build final MP4", variant="primary")
            final_video = gr.Video(label="Final video")
            render_msg = gr.Textbox(label="Status", interactive=False)
            render_btn.click(render, [clips, narration_file, music_file, music_volume, output_name], [final_video, render_msg])
            gr.Markdown("### Optional subtitle file")
            caption_text = gr.Textbox(label="Caption text", lines=4)
            caption_btn = gr.Button("Create SRT subtitle file")
            caption_file = gr.File(label="SRT output")
            caption_btn.click(make_captions, inputs=caption_text, outputs=caption_file)
        with gr.Tab("One-click Production"):
            gr.Markdown("Create a complete short video from one narration script. Scene generation runs one clip at a time.")
            full_script = gr.Textbox(label="Full narration script", lines=10)
            full_style = gr.Dropdown(["cinematic documentary", "realistic educational", "historical film", "nature documentary", "minimal animation"], value="cinematic documentary", label="Visual style")
            full_voice_mode = gr.Radio(["Basic local TTS", "Clone a supplied voice sample"], value="Basic local TTS", label="Narration voice")
            full_voice_sample = gr.Audio(type="filepath", label="Speaker voice sample")
            full_consent = gr.Checkbox(label="I confirm the speaker explicitly agreed to this voice cloning and use.", value=False)
            full_language = gr.Dropdown(["en", "ar", "es", "fr", "de", "it", "pt", "tr", "ru", "zh-cn", "ja", "ko"], value="en", label="Voice language")
            full_music = gr.Audio(type="filepath", label="Optional licensed background music")
            full_music_volume = gr.Slider(0, 1, value=0.12, label="Music volume")
            full_seconds = gr.Slider(1, 6, value=3, step=1, label="Seconds per generated scene")
            full_fps = gr.Slider(4, 16, value=8, step=1, label="Frames per second")
            full_btn = gr.Button("Create complete video", variant="primary")
            full_video = gr.Video(label="Finished MP4")
            full_clips = gr.Textbox(label="Generated scene files", lines=5)
            full_status = gr.Textbox(label="Production status", interactive=False)
            full_btn.click(full_production,
                [full_script, full_style, full_voice_mode, full_voice_sample, full_language,
                 full_consent, full_music, full_music_volume, full_seconds, full_fps],
                [full_video, full_clips, full_status])
        with gr.Tab("System"):
            system_info = gr.Textbox(value=status(), lines=7, label="Runtime status")
            gr.Button("Refresh status").click(status, outputs=system_info)

if __name__ == "__main__":
    import os
    username = os.getenv("PERFECT_USER")
    password = os.getenv("PERFECT_PASSWORD")
    auth = (username, password) if username and password else None
    demo.queue(default_concurrency_limit=1).launch(server_name="0.0.0.0", share=True, auth=auth)
