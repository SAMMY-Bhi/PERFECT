from datetime import datetime
from pathlib import Path
import tempfile
import gradio as gr
import torch

from engine.video_generation import generate_video
from engine.voice import clone_authorized_voice
from engine.storage import deliver_file

TEMP_DIR = Path(tempfile.gettempdir()) / "perfect_outputs"
TEMP_DIR.mkdir(parents=True, exist_ok=True)

def output_path(prefix, suffix):
    for old in TEMP_DIR.glob(f"{prefix}_*{suffix}"):
        try:
            old.unlink()
        except OSError:
            pass
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    return TEMP_DIR / f"{prefix}_{stamp}{suffix}"

def runtime_status():
    if not torch.cuda.is_available():
        return "🔴 GPU دستیاب نہیں — Kaggle Settings میں GPU منتخب کریں اور Notebook restart کریں۔"
    devices = []
    for index in range(torch.cuda.device_count()):
        props = torch.cuda.get_device_properties(index)
        total = props.total_memory / (1024 ** 3)
        free, _ = torch.cuda.mem_get_info(index)
        devices.append(f"GPU {index}: {props.name} | {free / (1024**3):.1f}/{total:.1f} GB free")
    return "🟢 CUDA GPU detected\n" + "\n".join(devices)

def create_video(prompt, steps, seed, destination, dropbox_folder, progress=gr.Progress()):
    if not prompt or not prompt.strip():
        raise gr.Error("Please enter a video prompt.")
    target = output_path("video", ".mp4")
    try:
        progress(0.03, desc="Checking Kaggle GPU…")
        if not torch.cuda.is_available():
            raise RuntimeError("No GPU detected. Select GPU in Kaggle Notebook settings and restart.")
        progress(0.08, desc="Loading CogVideoX-2B (first run downloads model weights)…")
        generated = generate_video(prompt.strip(), str(target), int(steps), int(seed))
        progress(0.92, desc="Video generated. Saving result…")
        delivered, message = deliver_file(generated, destination, dropbox_folder)
        return delivered, message + " | MP4 generated successfully."
    except Exception as exc:
        raise gr.Error(str(exc))

def create_voice(text, reference, reference_text, language, consent, destination, dropbox_folder, progress=gr.Progress()):
    if not consent:
        raise gr.Error("Voice cloning requires the speaker's explicit permission for this intended use.")
    if not text or not text.strip():
        raise gr.Error("Please enter the text to speak.")
    if not reference:
        raise gr.Error("Please upload a clear 3–10 second speaker sample.")
    if not reference_text or not reference_text.strip():
        raise gr.Error("Enter the exact words spoken in the reference recording.")
    target = output_path("voice", ".wav")
    try:
        progress(0.03, desc="Checking Kaggle GPU…")
        if not torch.cuda.is_available():
            raise RuntimeError("No GPU detected. Select GPU in Kaggle Notebook settings and restart.")
        progress(0.08, desc="Loading OmniVoice (first run downloads model weights)…")
        generated = clone_authorized_voice(
            text.strip(), reference, reference_text.strip(), str(target),
            consent=bool(consent), language=language
        )
        progress(0.92, desc="Audio generated. Saving result…")
        delivered, message = deliver_file(generated, destination, dropbox_folder)
        return delivered, message + " | WAV generated successfully."
    except Exception as exc:
        raise gr.Error(str(exc))

CSS = """
.gradio-container {max-width: 1050px !important; margin: auto !important;}
#hero {padding: 24px; border-radius: 18px; background: linear-gradient(120deg,#172554,#312e81); color: white;}
#hero h1 {font-size: 2.2rem; margin-bottom: 4px;}
#hero p {opacity: .9;}
"""

with gr.Blocks(title="PERFECT — AI Video & Voice", theme=gr.themes.Soft(), css=CSS) as demo:
    gr.HTML("""
    <div id="hero">
      <h1>PERFECT</h1>
      <p>Free Kaggle AI Studio · Text-to-Video + Authorized Voice Cloning</p>
    </div>
    """)
    with gr.Row():
        runtime = gr.Textbox(label="Kaggle runtime / GPU status", value=runtime_status(), interactive=False, lines=3, scale=5)
        refresh = gr.Button("Refresh status", scale=1, variant="secondary")
    refresh.click(runtime_status, outputs=runtime)

    with gr.Tabs():
        with gr.Tab("🎬 AI Video"):
            gr.Markdown("### Text → Video\nCogVideoX-2B سے مختصر ویڈیو بنائیں۔ Prompt انگریزی میں لکھیں؛ ماڈل کا اصل prompt support English ہے۔")
            prompt = gr.Textbox(label="Video prompt", lines=4, placeholder="A cinematic wide shot of a quiet mountain village at sunrise, soft golden light, realistic...")
            with gr.Row():
                steps = gr.Slider(10, 30, value=20, step=1, label="Inference steps")
                seed = gr.Number(value=42, precision=0, label="Random seed")
            with gr.Row():
                video_destination = gr.Radio(["Download to phone", "Upload to Dropbox"], value="Download to phone", label="Save output")
                video_folder = gr.Textbox(value="/PERFECT", label="Dropbox folder")
            video_button = gr.Button("Generate AI Video", variant="primary", size="lg")
            video_file = gr.File(label="Generated MP4")
            video_status = gr.Textbox(label="Generation result", interactive=False)
            video_button.click(create_video, [prompt, steps, seed, video_destination, video_folder], [video_file, video_status])

        with gr.Tab("🎙️ Voice Clone"):
            gr.Markdown("### Reference Voice → New Speech\nہر مرتبہ مختلف speaker کا sample اپلوڈ کیا جا سکتا ہے۔ صرف اسی شخص کی آواز کلون کریں جس نے واضح اجازت دی ہو۔")
            voice_text = gr.Textbox(label="Text to speak (Urdu / English)", lines=5, placeholder="یہاں وہ متن لکھیں جو آواز میں سننا چاہتے ہیں۔")
            reference = gr.Audio(type="filepath", label="Speaker reference audio (3–10 seconds)")
            reference_text = gr.Textbox(label="Exact transcript of reference audio", lines=2, placeholder="Sample میں جو الفاظ بولے گئے ہیں، بالکل وہی لکھیں۔")
            language = gr.Dropdown(["Auto", "Urdu", "English"], value="Auto", label="Output language")
            consent = gr.Checkbox(label="I confirm the speaker explicitly agreed to voice cloning and this intended use.", value=False)
            with gr.Row():
                voice_destination = gr.Radio(["Download to phone", "Upload to Dropbox"], value="Download to phone", label="Save output")
                voice_folder = gr.Textbox(value="/PERFECT", label="Dropbox folder")
            voice_button = gr.Button("Clone Voice & Generate Audio", variant="primary", size="lg")
            voice_file = gr.File(label="Generated WAV")
            voice_status = gr.Textbox(label="Generation result", interactive=False)
            voice_button.click(create_voice, [voice_text, reference, reference_text, language, consent, voice_destination, voice_folder], [voice_file, voice_status])

    gr.Markdown("""
    ---
    **Storage:** Generated files stay temporarily in the Kaggle session for download. Dropbox upload deletes the local output after a successful upload. Kaggle session files disappear when the session ends.

    **Free runtime note:** Kaggle GPU quota and availability are controlled by Kaggle. Model weights download on first use. Generation is real model inference, not a mock preview.
    """)

if __name__ == "__main__":
    import os
    username = os.getenv("PERFECT_USER")
    password = os.getenv("PERFECT_PASSWORD")
    if not username or not password:
        raise RuntimeError("Set PERFECT_USER and PERFECT_PASSWORD in the Kaggle notebook before launching.")
    demo.queue(default_concurrency_limit=1).launch(
        server_name="0.0.0.0",
        share=True,
        auth=(username, password),
        show_error=True,
    )
