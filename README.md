# PERFECT — AI Creator Studio

A modular, free-first AI video creation studio for Kaggle or a local Python environment.

## Included workflows

1. **Text-to-video:** generate short AI scenes from prompts using a configurable Diffusers model.
2. **Image-to-video:** animate an uploaded still image using Stable Video Diffusion.
3. **Flexible voice studio:** upload a different speaker reference recording for each narration job and synthesize speech conditioned on that sample with XTTS v2. The speaker must explicitly consent to cloning and the intended use.
4. **Final video:** normalize and concatenate clips, add narration and optional licensed background music, and export MP4.
5. **One-click production:** split a supplied narration script into scenes, generate each scene, create narration, and render an MP4.
6. **Project tools:** create project folders, store job records, and generate simple SRT captions.

## Important model distinctions

The video pipelines are open model integrations, not the proprietary Kling or PixVerse services. Their quality, motion consistency, clip duration and performance will differ from those commercial systems. Image-to-video with Stable Video Diffusion requires a compatible CUDA GPU and substantial VRAM.

Voice similarity cannot be guaranteed as a percentage such as 96%. It depends on sample quality, language, accent, recording conditions and the model. XTTS v2 has a fixed supported-language list; Urdu voice cloning is not claimed by this version. A separate Urdu-capable voice model must be integrated and tested before it is offered as supported.

## Kaggle setup

Open `notebooks/AI_Creator_Studio_Kaggle.ipynb`, enable Internet, select a GPU if available, and run the cells. Free GPU availability and session duration are not guaranteed. Begin with short scenes.

## Local setup

Python 3.10/3.11 and FFmpeg are recommended.

```bash
git clone https://github.com/SAMMY-Bhi/PERFECT.git
cd PERFECT
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
pip install -r requirements-video.txt
pip install -r requirements-voice.txt
python app.py
```

Install a PyTorch build compatible with your CUDA runtime before the optional video stack if necessary. Model weights download at runtime and are not included in this repository.

## Configuration

Copy `.env.example` to `.env`. Set `PERFECT_VIDEO_MODEL` to a compatible Diffusers text-to-video model ID if you want to change the default. The default is `damo-vilab/text-to-video-ms-1.7b`.

## Project map

- `app.py`: dashboard and workflow orchestration
- `engine/video_generation.py`: text-to-video and image-to-video inference
- `engine/voice.py`: local TTS and speaker-reference synthesis
- `engine/video_builder.py`: FFmpeg production pipeline
- `engine/workflow.py`: end-to-end production orchestration
- `engine/script_tools.py`: offline scene splitting and prompt formatting
- `engine/project.py`: project manifests
- `engine/captions.py`: SRT caption generation
- `docs/ARCHITECTURE.md`: architecture notes
- `docs/WORKFLOWS.md`: detailed workflows and limitations

## Reality check

The repository contains real model-loading and media-processing code paths, but they still require compatible packages, model downloads, hardware and runtime testing. No one can guarantee that a 20–30 minute AI-generated video will fit in a free Kaggle session. Generate short scenes, save them, and assemble in stages. The scene splitter is a deterministic helper, not an AI scriptwriter.

## Privacy and rights

Use only media you own or are licensed to use. Voice cloning is permitted only when the speaker has explicitly agreed to cloning and the intended use. Never commit voice samples, credentials, API keys or model weights to GitHub. Protect the public-facing Gradio link with a username and strong password.

MIT License — see `LICENSE`.
