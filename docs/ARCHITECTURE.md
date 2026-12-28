# Architecture
- app.py: Gradio dashboard and workflow orchestration.
- engine/video_generation.py: real Diffusers text-to-video inference.
- engine/voice.py: local TTS and optional XTTS v2 voice conditioning.
- engine/video_builder.py: FFmpeg clip normalization, concat, audio mix.
- engine/jobs.py: JSON job history.
Model weights are downloaded at runtime and are not stored in Git.
