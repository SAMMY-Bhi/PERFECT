# PERFECT — AI Creator Studio

A modular, free-first AI video creation studio for Kaggle or a local Python environment.

## Included workflows

1. **Text-to-video:** generate short AI scenes from prompts with a configurable Diffusers model.
2. **Voice studio:** local TTS, plus optional XTTS v2 speaker-conditioned synthesis for your own voice or a voice you have explicit permission to use.
3. **Final video:** normalize and concatenate clips, add narration and optional licensed background music, and export MP4.
4. **One-click production:** split a supplied narration script into scenes, generate each scene, create narration, and render an MP4.
5. **Project tools:** create project folders, store job records, and generate simple SRT captions.
6. **Dashboard:** Gradio tabs for projects, scene planning, generation, narration, rendering, and runtime status.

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

- `app.py`: user interface and orchestration
- `engine/video_generation.py`: text-to-video inference
- `engine/voice.py`: local TTS and optional XTTS v2
- `engine/video_builder.py`: FFmpeg production pipeline
- `engine/jobs.py`: job metadata
- `engine/workflow.py`: end-to-end production orchestration
- `engine/script_tools.py`: offline scene splitting and visual prompt formatting
- `engine/project.py`: project manifests
- `engine/captions.py`: SRT caption generation
- `docs/ARCHITECTURE.md`: architecture notes

## Reality check

The repository includes real model-loading and media-processing code paths, plus an end-to-end short-video workflow. They still require compatible packages, model downloads, hardware, and runtime testing. No one can guarantee that a 20–30 minute AI-generated video will fit in a free Kaggle session. Generate short scenes, save them, and assemble in stages. The scene splitter is a deterministic helper, not an AI scriptwriter. The one-click workflow still depends on a compatible text-to-video model and can take a long time. The dashboard does not bundle model weights.

## Privacy and rights

Use only media you own or are licensed to use. Voice cloning is for your own voice or an explicitly authorized speaker only. Never commit voice samples, credentials, API keys, or model weights to GitHub. The Gradio share link is reachable over the internet; set `PERFECT_USER` and `PERFECT_PASSWORD` before launching, and do not share the link publicly.

MIT License — see `LICENSE`.
