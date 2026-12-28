# PERFECT — Free AI Video + Voice Cloning

PERFECT is a minimal Kaggle-first project with only two user-facing tools:

1. **AI text-to-video:** generate a short video from an English prompt using CogVideoX-2B.
2. **Consent-based voice cloning:** upload a speaker reference clip and its exact transcript, then generate speech from new text using OmniVoice. Urdu and many other languages are supported by the model.

There are no templates, AI writing tools, scene planners, editing timelines, or project-management features.

## Free runtime

- Designed for Kaggle notebooks with Internet enabled and a GPU selected.
- No paid API keys or subscriptions are required for model inference.
- Kaggle free GPU availability, quota, RAM, disk and session duration are limited and not guaranteed.
- First use downloads model weights into the Kaggle runtime. This can take time and use temporary disk space.
- CogVideoX-2B is a 2-billion-parameter model. Use short prompts; inference can be slow on a free T4 GPU.
- If Kaggle runs out of memory or time, restart the session and try again. Do not expect long-form video generation in one free session.

## Model licenses — important

- **Video:** `zai-org/CogVideoX-2b` is released under Apache 2.0. See its model card for usage notes and language limitations.
- **Voice:** `k2-fsa/OmniVoice` code is Apache 2.0, but its pretrained weights are **CC-BY-NC**. This means the pretrained voice model is restricted to non-commercial use. Do not use those weights for monetized/commercial work unless you have separate rights or a different appropriately licensed model.
- Voice cloning is only for a speaker who explicitly agrees to cloning and the intended use. The checkbox is a user confirmation, not independent identity or consent verification.
- Similarity is variable; no fixed percentage such as 96% can be guaranteed.

## Kaggle setup

1. Open `notebooks/AI_Creator_Studio_Kaggle.ipynb` in Kaggle.
2. In Notebook settings, select a GPU accelerator and enable Internet.
3. Run the notebook cells in order. The first installation and model downloads may take a while.
4. The notebook asks for a private dashboard username and password.
5. Open the Gradio link, then use only the **AI Video** and **Voice Clone** tabs.

## Storage

- **Download to phone:** the app exposes the generated MP4/WAV as a downloadable file. On Android, download it to the desired phone folder.
- **Upload to Dropbox:** optionally set `DROPBOX_ACCESS_TOKEN` in the Kaggle session. The notebook accepts it privately using a hidden password prompt. This is separate from a Dropbox connection inside ChatGPT.
- Generated outputs are kept temporarily in the Kaggle runtime for download. Dropbox uploads remove the local generated file after a successful upload. Kaggle session storage is temporary and is cleared when the session ends.

## Local development

The intended supported deployment is Kaggle. A compatible CUDA GPU is required for model inference.

```bash
pip install -r requirements.txt
pip install -r requirements-video.txt
pip install -r requirements-voice.txt
python app.py
```

Set `PERFECT_USER` and `PERFECT_PASSWORD` before launching. Set `DROPBOX_ACCESS_TOKEN` only if you want Dropbox upload.

## Honest status

The app code and model integration have been added, but a complete Kaggle GPU run has not yet been verified from this repository. A successful GitHub commit does not prove that the model will run on every Kaggle GPU session. The first real test must be performed in Kaggle with Internet and GPU enabled.

## Privacy

Do not commit recordings, Dropbox tokens, dashboard passwords, generated media or model weights to GitHub. Use voice samples only with the speaker's explicit permission.
