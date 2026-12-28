from pathlib import Path
def generate_basic_voice(text,out,rate=165):
 if not text or not text.strip(): raise ValueError("Narration text is empty.")
 try: import pyttsx3
 except Exception as e: raise RuntimeError("Install pyttsx3 and a supported system speech engine.") from e
 t=pyttsx3.init(); t.setProperty("rate",max(100,min(240,int(rate)))); t.save_to_file(text.strip(),out); t.runAndWait(); t.stop()
 if not Path(out).exists() or not Path(out).stat().st_size: raise RuntimeError("TTS did not create audio.")
 return str(Path(out).resolve())
def clone_authorized_voice(text,reference,out,language="en"):
 if not text or not text.strip(): raise ValueError("Narration text is empty.")
 if not reference or not Path(reference).is_file(): raise ValueError("Upload your own or explicitly authorized voice sample.")
 try: from TTS.api import TTS
 except Exception as e: raise RuntimeError("Install requirements-voice.txt to enable XTTS.") from e
 import torch
 tts=TTS("tts_models/multilingual/multi-dataset/xtts_v2",gpu=torch.cuda.is_available())
 tts.tts_to_file(text=text.strip(),speaker_wav=reference,language=language,file_path=out)
 return str(Path(out).resolve())
