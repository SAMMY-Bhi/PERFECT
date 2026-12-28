# PERFECT — Free Kaggle AI Video + Voice Clone

A minimal two-tool app. No templates, AI writing, scene planner, editing timeline, or paid inference APIs.

## What it does

1. **Text-to-video:** CogVideoX-2B creates a short silent MP4 from an English prompt (49 frames, 8 fps; about 6 seconds).
2. **Authorized voice cloning:** OmniVoice creates a WAV from new text using a 3–10 second reference recording and its exact transcript. Urdu and English are selectable.

The MP4 and WAV are separate outputs. This project does not merge, edit, or add narration to the video.

## Kaggle and ChatGPT connection\n\nThere is no one-click Kaggle-to-ChatGPT connector. Use Kaggle's **File → Link to GitHub** feature to sync this notebook with this repository. ChatGPT can inspect/edit the GitHub files, but cannot control your private Kaggle GPU session or read its live output. See [KAGGLE_CONNECT.md](KAGGLE_CONNECT.md).\n\n## Free Kaggle setup

1. Open `notebooks/AI_Creator_Studio_Kaggle.ipynb` in Kaggle.
2. In Notebook Settings, choose **GPU** (T4x2 if available) and enable **Internet**.
3. Run notebook cells in order. The GPU preflight stops if CUDA is unavailable or the required packages cannot import.
4. Enter a private dashboard username/password. Dropbox token is optional.
5. Open the Gradio app and generate a video or cloned voice.

Kaggle free GPU access, weekly quota, queues, session duration, disk and GPU type are controlled by Kaggle and may change. No code can guarantee that a free GPU session will be granted or that a large model will fit every assigned GPU. Model weights download to temporary Kaggle storage on first run.

### Video model constraints

- Model: `zai-org/CogVideoX-2b` using Diffusers.
- The model card lists English prompt support and short video output. It documents memory-saving CPU offload and VAE slicing/tiling; generation may be slow on free GPUs.
- The code uses sequential CPU offload to reduce peak GPU memory. If the session runs out of memory or time, the app reports the failure rather than returning a fake video.
- Model license: Apache 2.0.

### Voice model constraints

- Model: `k2-fsa/OmniVoice`.
- Provide a clear 3–10 second sample and the exact words spoken in that sample. Urdu and English are supported.
- Voice cloning is only for a speaker who explicitly agreed to cloning and the intended use. The consent checkbox is a user declaration, not independent verification.
- Similarity varies by sample, language, and recording quality. No fixed similarity percentage is guaranteed.
- Important: OmniVoice's pretrained weights are **CC-BY-NC (non-commercial use only)**. Do not use these weights for monetized/commercial work unless you have separate rights that permit it. The model's code license does not override the weights license.

## Storage

- **Download to phone:** the generated MP4/WAV appears as a downloadable file in Gradio. On Android, download it to your chosen folder.
- **Dropbox:** optional direct upload uses a Dropbox API access token entered privately in the Kaggle notebook. This is separate from ChatGPT's Dropbox connection. After a successful upload, the local output file is deleted.
- Outputs and downloaded model weights use temporary Kaggle disk space. Kaggle clears session storage when the session ends. Model weights are cached during the active session so repeated generations do not redownload them.

## Dependencies

Kaggle's existing CUDA-enabled PyTorch and torchaudio are used. The notebook installs:
- Gradio 5.x
- Diffusers 0.42.x and Transformers 5.x
- OmniVoice 0.2.1+

## Testing and honest status

GitHub Actions runs lightweight validation tests for empty inputs, consent enforcement, and local file delivery. These tests do **not** run GPU inference.

The app reports success only after it finds a non-empty MP4/WAV output file. However, this repository has not yet completed a real inference run on the user's Kaggle session. The first real MP4 and WAV generation must be verified inside Kaggle. A passing GitHub test cannot prove the Kaggle GPU model inference will succeed.

## Privacy and safety

- Never commit voice recordings, generated media, Dropbox tokens, or dashboard passwords to GitHub.
- Only use a speaker's voice with their explicit permission for the intended use.
- The Gradio share URL is public-facing; use a strong password and do not share the link.
