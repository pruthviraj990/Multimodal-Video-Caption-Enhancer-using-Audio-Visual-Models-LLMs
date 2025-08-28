import os, time, uuid, tempfile
from app.models.real_integrations import transcribe_with_whisper, diarize_with_pyannote, analyze_frames_with_blip, style_with_openai
import srt
def load_config():
    import yaml
    p = os.environ.get("CE_CONFIG","configs/config.yaml")
    if os.path.exists(p):
        with open(p,"r",encoding="utf-8") as f:
            return yaml.safe_load(f)
    return {}
class Orchestrator:
    def __init__(self):
        self.cfg = load_config()
        self.default_styles = self.cfg.get("style",{}).get("default_styles",["professional"])
        self._srt_dir = os.path.join(tempfile.gettempdir(),"cap_srt")
        os.makedirs(self._srt_dir, exist_ok=True)
        self.asr_backend = self.cfg.get("models",{}).get("asr","auto")
        self.vision_backend = self.cfg.get("models",{}).get("vision","auto")
        self.diar_backend = self.cfg.get("models",{}).get("diarization","auto")
        self.llm_backend = self.cfg.get("models",{}).get("llm","openai")
    def process(self, video_path, styles=None):
        styles = styles or self.default_styles
        t0=time.time()
        asr = transcribe_with_whisper(video_path)
        diar = diarize_with_pyannote(video_path)
        # mock frames
        frames = [type('F',(),{})() for _ in range(2)]
        vis = analyze_frames_with_blip(frames)
        base = asr.get("segments",[{"text":asr.get("transcript","")}])[0]["text"]
        styled = style_with_openai(base, styles)
        subs = []
        for i,seg in enumerate(asr.get("segments",[])):
            start=seg.get("start", i*3.0)
            end=seg.get("end", start+3.0)
            content=seg.get("text","")
            subs.append(srt.Subtitle(index=i+1, start=srt.timedelta(seconds=start), end=srt.timedelta(seconds=end), content=content))
        vid = "VID-"+uuid.uuid4().hex[:8]
        srt_path = os.path.join(self._srt_dir, f"{vid}.srt")
        with open(srt_path,"w",encoding="utf-8") as f:
            f.write(srt.compose(subs))
        return {"video_id":vid, "processing_result":{"audio_analysis": asr, "diarization":diar, "visual_analysis":vis, "enhanced_captions":{"original":base,"styles":styled}}, "srt_path":srt_path, "processing_time_ms":int((time.time()-t0)*1000)}
    def get_srt_path(self, video_id):
        p = os.path.join(self._srt_dir, f"{video_id}.srt")
        return p if os.path.exists(p) else None
