from __future__ import annotations
import uuid
from pathlib import Path
import gradio as gr
from engine.video_builder import build_video
from engine.voice import generate_narration

ROOT = Path(__file__).resolve().parent
UPLOADS = ROOT / "uploads"
OUTPUTS = ROOT / "outputs"
UPLOADS.mkdir(exist_ok=True)
OUTPUTS.mkdir(exist_ok=True)

def create_video(files, script, voice, speed, progress=gr.Progress()):
    if not files:
        raise gr.Error("Please upload at least one video clip.")
    if not (script or "").strip():
        raise gr.Error("Please enter the narration script.")
    job_id = uuid.uuid4().hex[:10]
    saved_clips = []
    for i, item in enumerate(files):
        source = Path(item)
        destination = UPLOADS / f"{job_id}_{i}{source.suffix.lower()}"
        destination.write_bytes(source.read_bytes())
        saved_clips.append(str(destination))
    audio_path = OUTPUTS / f"{job_id}_narration.wav"
    video_path = OUTPUTS / f"{job_id}_final.mp4"
    try:
        progress(0.15, desc="Generating narration locally…")
        generate_narration(script, str(audio_path), voice=voice, speed=int(speed))
        progress(0.45, desc="Preparing and joining video clips…")
        result = build_video(saved_clips, str(audio_path), str(video_path))
        progress(1.0, desc="Video export complete")
        return result, f"Completed successfully. Job ID: {job_id}"
    except Exception as exc:
        raise gr.Error(str(exc)) from exc
    finally:
        for path in saved_clips:
            try:
                Path(path).unlink(missing_ok=True)
            except OSError:
                pass

with gr.Blocks(title="PERFECT | AI Creator Studio", theme=gr.themes.Soft()) as demo:
    gr.Markdown("# PERFECT — AI Creator Studio\nTurn your video clips and narration script into a finished MP4.\n\n**Free-first build:** narration and editing run locally; no paid API key is needed.")
    with gr.Row():
        with gr.Column(scale=1):
            clips = gr.File(label="Upload video clips", file_count="multiple",
                            file_types=[".mp4", ".mov", ".mkv", ".webm", ".avi", ".m4v"])
            script = gr.Textbox(label="Narration script", lines=12, placeholder="Paste your complete narration here…")
            voice = gr.Dropdown(choices=["en", "en-us", "en-gb", "ur"], value="en", label="eSpeak voice (availability depends on system installation)")
            speed = gr.Slider(100, 220, value=155, step=5, label="Narration speed")
            create = gr.Button("Create video", variant="primary")
        with gr.Column(scale=1):
            output = gr.Video(label="Final video")
            status = gr.Textbox(label="Job status", interactive=False)
    create.click(create_video, inputs=[clips, script, voice, speed], outputs=[output, status])
    gr.Markdown("**Current scope:** assembles supplied clips and generated narration. Text-to-video generation and authorized voice cloning are not enabled yet. Do not upload recordings of anyone without their permission.")

if __name__ == "__main__":
    demo.launch()
