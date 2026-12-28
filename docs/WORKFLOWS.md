# Voice and video generation

## Voice Studio
The user can upload a speaker reference recording for each narration job. XTTS v2 performs speaker-conditioned synthesis from that reference; it does not train a permanent voice model. Each speaker must explicitly agree to cloning and the intended use. The consent checkbox is a required runtime gate. Do not use a recording obtained secretly or impersonate someone deceptively.

Voice similarity is not a fixed score. It varies with recording clarity, language, accent, speaking style and the model. Do not promise 96% similarity. The current XTTS v2 integration supports its published language set; Urdu is not currently exposed as a supported XTTS v2 language in this project. A separate Urdu-capable model/provider must be integrated and tested before Urdu voice cloning can be claimed.

## Video generation
- Text-to-video: Diffusers pipeline using the configured text-to-video checkpoint.
- Image-to-video: Stable Video Diffusion image-to-video checkpoint.
- These are local open model pipelines, not the proprietary Kling or PixVerse services. Their visual quality, motion consistency, clip length and speed will differ. GPU memory and model compatibility are important constraints.
- Start with short clips, inspect results, and assemble the selected clips in the editor.

## Privacy
Voice samples are uploaded at runtime and are not stored in Git. Use a private runtime, protect the Gradio session, and delete temporary recordings when no longer needed.
