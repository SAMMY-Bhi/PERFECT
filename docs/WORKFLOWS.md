# Workflows

## Create a video
1. Open AI Video and enter a scene prompt.
2. Generate short clips (start with 2–3 seconds on a GPU).
3. Save generated clips locally; model weights are fetched on first use.
4. Open Voice Studio. Use local TTS or upload a voice sample you own and explicitly authorize.
5. Open Final Video, upload the clips in order, add narration and optional licensed music, then export MP4.

## Voice sample
The uploaded recording is used as a speaker reference by XTTS v2. It is not a training dataset and is not committed to Git. Keep the recording private and use only your own voice or a speaker who gave explicit permission. Remove it from the runtime after use.

## Resource limits
Text-to-video is computationally expensive. Kaggle GPU access, RAM, internet and session duration vary. Generate short scenes and save outputs between sessions. A free notebook session cannot be assumed to render a complete long-form video in one run.

## What is and is not automated
The scene splitter is a deterministic offline helper, not an AI scriptwriter. Text-to-video inference requires a compatible Diffusers model. XTTS requires its optional dependency and downloads model weights. Each stage reports errors rather than returning fake output.
