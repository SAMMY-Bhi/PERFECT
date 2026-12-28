# Architecture

- `app.py`: Gradio dashboard, optional login protection, and workflow orchestration.
- `engine/script_tools.py`: deterministic scene splitting and visual prompt formatting.
- `engine/video_generation.py`: Diffusers text-to-video model loading and inference.
- `engine/voice.py`: local TTS and optional XTTS v2 speaker-conditioned synthesis.
- `engine/workflow.py`: end-to-end scene generation, narration, and final rendering.
- `engine/video_builder.py`: FFmpeg normalization, concatenation, and audio mixing.
- `engine/project.py`: project folders and JSON manifests.
- `engine/captions.py`: simple SRT caption-file generation.
- `engine/jobs.py`: JSON job history.

Model weights are downloaded at runtime and are not stored in Git. Optional model dependencies are loaded lazily so the lightweight dashboard and non-model tests can import without initializing a GPU.
