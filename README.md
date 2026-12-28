# PERFECT — AI Creator Studio

A free-first, on-demand video creation workspace designed to run in a Kaggle notebook.

## Current working features
- Upload multiple video clips and provide a narration script.
- Generate narration locally with eSpeak NG (no paid API key).
- Automatically fit, join, and export clips as an MP4.
- Add generated narration to the final video.
- Download the result from the dashboard.

## Run locally
1. Install Python 3.10+ and FFmpeg.
2. Install dependencies: `pip install -r requirements.txt`.
3. Run: `python app.py`.
4. Open the local Gradio URL shown in the terminal.

## Run on Kaggle
Open `notebooks/AI_Creator_Studio_Kaggle.ipynb` in Kaggle, enable Internet (needed to install packages), and run the cells. GPU is optional for this first editing pipeline. Kaggle sessions are temporary and resource limits apply.

## Important limitations
This first version is a working clip-editing and narration pipeline, not yet a text-to-video generative model. AI video generation and user-authorized voice cloning require separate model setup and hardware testing. Free Kaggle GPU availability and runtime are not guaranteed.

## Privacy and safety
Do not commit voice recordings, private videos, passwords, tokens, or API keys. Use only media you own or have permission to use. Voice-cloning support must only be used with the speaker's explicit permission; this project does not impersonate other people.

## Project layout
- `app.py` — Gradio dashboard
- `engine/voice.py` — local narration
- `engine/video_builder.py` — FFmpeg video assembly
- `notebooks/` — Kaggle entry point
- `outputs/` — generated files (ignored by Git)
