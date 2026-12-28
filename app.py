from pathlib import Path
from datetime import datetime
import tempfile
import gradio as gr

from engine.video_generation import generate_video
from engine.voice import clone_authorized_voice
from engine.storage import deliver_file

TEMP_DIR = Path(tempfile.gettempdir()) / "perfect_outputs"
TEMP_DIR.mkdir(parents=True, exist_ok=True)

def output_path(prefix, suffix):
    # Keep only the newest output of each type to limit temporary storage.
    for old in TEMP_DIR.glob(f"{prefix}_*{suffix}"):
        try:
            old.unlink()
        except OSError:
            pass
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    return TEMP_DIR / f"{prefix}_{stamp}{suffix}"

def create_video(prompt, steps, seed, destination, dropbox_folder, progress=gr.Progress()):
    if not prompt or not prompt.strip():
        raise gr.Error("Please enter a video prompt.")
    target = output_path("video", ".mp4")
    try:
        progress(0.05, desc="Loading the free video model (first run downloads model weights)")
        generated = generate_video(prompt.strip(), str(target), int(steps), int(seed))
        delivered, message = deliver_file(generated, destination, dropbox_folder)
        return delivered, message
    except Exception as exc:
        raise gr.Error(str(exc))

def create_voice(text, reference, reference_text, consent, destination, dropbox_folder, progress=gr.Progress()):
    if not consent:
        raise gr.Error("Voice cloning requires the speaker's explicit permission for this use.")
    if not text or not text.strip():
        raise gr.Error("Please enter the text to speak.")
    if not reference:
        raise gr.Error("Please upload a clear voice sample.")
    if not reference_text or not reference_text.strip():
        raise gr.Error("Enter the exact words spoken in the reference recording.")
    target = output_path("voice", ".wav")
    try:
        progress(0.05, desc="Loading the multilingual voice model (first run downloads model weights)")
        generated = clone_authorized_voice(text.strip(), reference, reference_text.strip(), str(target), consent=bool(consent))
        delivered, message = deliver_file(generated, destination, dropbox_folder)
        return delivered, message
    except Exception as exc:
        raise gr.Error(str(exc))

with gr.Blocks(title="PERFECT — AI Video & Voice", theme=gr.themes.Soft()) as demo:
    gr.Markdown("# PERFECT\n### صرف دو کام: AI ویڈیو بنانا اور اجازت کے ساتھ آواز کلون کرنا")
    with gr.Tabs():
        with gr.Tab("AI Video"):
            gr.Markdown("اپنا English prompt لکھیں۔ مفت CogVideoX-2B ماڈل مختصر ویڈیو بنائے گا۔ GPU دستیاب ہونا ضروری ہے۔")
            prompt = gr.Textbox(label="Video prompt", lines=4, placeholder="A cinematic wide shot of a quiet mountain village at sunrise...")
            with gr.Row():
                steps = gr.Slider(10, 30, value=20, step=1, label="Quality steps (زیادہ steps = زیادہ وقت)")
                seed = gr.Number(value=42, precision=0, label="Seed")
            video_destination = gr.Radio(["Download to phone", "Upload to Dropbox"], value="Download to phone", label="Save result")
            video_folder = gr.Textbox(value="/PERFECT", label="Dropbox folder")
            video_button = gr.Button("Generate AI Video", variant="primary")
            video_file = gr.File(label="Generated MP4 — download to phone")
            video_status = gr.Textbox(label="Status", interactive=False)
            video_button.click(create_video, [prompt, steps, seed, video_destination, video_folder], [video_file, video_status])
        with gr.Tab("Voice Clone"):
            gr.Markdown("صرف اسی شخص کی آواز استعمال کریں جس نے واضح طور پر اس cloning اور اس کے استعمال کی اجازت دی ہو۔ ہر بار الگ speaker sample دے سکتے ہیں۔")
            voice_text = gr.Textbox(label="Text to speak (Urdu or English)", lines=6)
            reference = gr.Audio(type="filepath", label="Speaker reference audio (3–10 seconds recommended)")
            reference_text = gr.Textbox(label="Exact transcript of the reference audio", lines=2, placeholder="Write exactly what the speaker says in the uploaded sample.")
            consent = gr.Checkbox(label="I confirm the speaker explicitly agreed to voice cloning and this intended use.", value=False)
            voice_destination = gr.Radio(["Download to phone", "Upload to Dropbox"], value="Download to phone", label="Save result")
            voice_folder = gr.Textbox(value="/PERFECT", label="Dropbox folder")
            voice_button = gr.Button("Clone Voice & Generate Audio", variant="primary")
            voice_file = gr.File(label="Generated WAV — download to phone")
            voice_status = gr.Textbox(label="Status", interactive=False)
            voice_button.click(create_voice, [voice_text, reference, reference_text, consent, voice_destination, voice_folder], [voice_file, voice_status])
    gr.Markdown("**Storage:** Files are temporary in the Kaggle session. Choose Download to save on your phone, or configure a Dropbox API token in the notebook to upload directly. Kaggle session files are cleared when the session ends.")

if __name__ == "__main__":
    import os
    username = os.getenv("PERFECT_USER")
    password = os.getenv("PERFECT_PASSWORD")
    if not username or not password:
        raise RuntimeError("Set PERFECT_USER and PERFECT_PASSWORD in the Kaggle notebook before launching.")
    demo.queue(default_concurrency_limit=1).launch(server_name="0.0.0.0", share=True, auth=(username, password))
