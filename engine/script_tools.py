"""Offline script and scene helpers. These do not claim to be an LLM."""
import re

def split_into_scenes(script: str, max_chars: int = 420) -> list[str]:
    text = re.sub(r"\s+", " ", (script or "").strip())
    if not text:
        raise ValueError("Enter a script or topic first.")
    sentences = re.split(r"(?<=[.!?۔])\s+", text)
    scenes, current = [], ""
    for sentence in sentences:
        if len(current) + len(sentence) + 1 > max_chars and current:
            scenes.append(current.strip())
            current = sentence
        else:
            current = (current + " " + sentence).strip()
    if current:
        scenes.append(current.strip())
    return scenes

def make_visual_prompts(script: str, style: str = "cinematic documentary") -> list[str]:
    return [f"{style}, visually illustrate: {scene}. No text, no subtitles, coherent realistic composition."
            for scene in split_into_scenes(script)]
