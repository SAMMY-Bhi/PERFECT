from pathlib import Path
import gradio as gr
from config import OUTPUT_DIR,VIDEO_MODEL_ID,device_name
from engine.video_generation import generate_video,model_status
from engine.voice import generate_basic_voice,clone_authorized_voice
from engine.video_builder import build_video
from engine.jobs import record
OUTPUT_DIR.mkdir(exist_ok=True)
def gen(p,s,f,st,g,seed):
 o=generate_video(p,int(s),int(f),int(st),float(g),int(seed)); record("video",{"prompt":p},o); return o,"Clip generated."
def voice(t,m,r,l,rate):
 o=str(OUTPUT_DIR/"narration.wav")
 if m=="Clone my authorized voice":
  if not r: raise gr.Error("Upload your own or explicitly authorized voice sample.")
  clone_authorized_voice(t,r,o,l)
 else: generate_basic_voice(t,o,rate)
 record("voice",{"mode":m,"language":l},o); return o,"Narration created."
def render(files,a,m,v,n):
 paths=[x if isinstance(x,str) else x.get("path") for x in (files or [])]
 paths=[x for x in paths if x]
 if not paths: raise gr.Error("Upload at least one clip.")
 name="".join(c for c in (n or "perfect_video") if c.isalnum() or c in "_-") or "perfect_video"
 o=str(OUTPUT_DIR/(name+".mp4")); build_video(paths,o,a or None,m or None,float(v)); record("render",{"clips":len(paths)},o); return o,"Final MP4 ready."
def status(): return f"Device: {device_name()}\nModel: {VIDEO_MODEL_ID}\n{model_status()}\nFFmpeg required for assembly. Models and weights are not bundled."
with gr.Blocks(title="PERFECT AI Creator Studio",theme=gr.themes.Soft()) as demo:
 gr.Markdown("# PERFECT · AI Creator Studio\nGenerate scenes · Create narration · Produce MP4")
 with gr.Tabs():
  with gr.Tab("AI Video"):
   p=gr.Textbox(label="Scene prompt",lines=4)
   with gr.Row():
    s=gr.Slider(1,6,value=3,step=1,label="Seconds"); f=gr.Slider(4,16,value=8,step=1,label="FPS")
   with gr.Row():
    st=gr.Slider(10,50,value=25,step=1,label="Steps"); g=gr.Slider(1,12,value=7.5,label="Guidance"); seed=gr.Number(value=42,precision=0,label="Seed")
   b=gr.Button("Generate AI clip",variant="primary"); vid=gr.Video(); msg=gr.Textbox(interactive=False)
   b.click(gen,[p,s,f,st,g,seed],[vid,msg])
  with gr.Tab("Voice Studio"):
   t=gr.Textbox(label="Narration script",lines=8)
   m=gr.Radio(["Basic local TTS","Clone my authorized voice"],value="Basic local TTS",label="Voice mode")
   r=gr.Audio(type="filepath",label="Your voice sample (consent required)")
   l=gr.Dropdown(["en","ur","es","fr","de","it","pt","ar"],value="en",label="XTTS language")
   rate=gr.Slider(100,240,value=165,step=5,label="Basic TTS speed")
   b2=gr.Button("Create narration",variant="primary"); audio=gr.Audio(type="filepath"); msg2=gr.Textbox(interactive=False)
   b2.click(voice,[t,m,r,l,rate],[audio,msg2])
   gr.Markdown("Use only your own voice or a voice whose owner has explicitly agreed. Keep private samples out of GitHub.")
  with gr.Tab("Final Video"):
   files=gr.File(file_count="multiple",file_types=[".mp4",".mov",".mkv",".webm",".avi"],type="filepath",label="Video clips")
   a=gr.Audio(type="filepath",label="Narration (optional)"); music=gr.Audio(type="filepath",label="Licensed background music (optional)")
   v=gr.Slider(0,1,value=.12,label="Music volume"); n=gr.Textbox(value="perfect_video",label="Output name")
   b3=gr.Button("Build final MP4",variant="primary"); final=gr.Video(); msg3=gr.Textbox(interactive=False)
   b3.click(render,[files,a,music,v,n],[final,msg3])
  with gr.Tab("System"):
   info=gr.Textbox(value=status(),lines=6,label="Runtime status"); gr.Button("Refresh").click(status,outputs=info)
if __name__=="__main__": demo.queue(default_concurrency_limit=1).launch(server_name="0.0.0.0",share=True)
