import os, logging
log = logging.getLogger(__name__)
def transcribe_with_whisper(audio_path, device="cpu"):
    try:
        from faster_whisper import WhisperModel
        model = WhisperModel(os.environ.get("FW_MODEL","small"), device=device)
        segments, info = model.transcribe(audio_path, beam_size=5, word_timestamps=True)
        segs=[]
        text=[]
        for s in segments:
            segs.append({"start": s.start, "end": s.end, "text": s.text})
            text.append(s.text)
        return {"transcript":" ".join(text), "segments":segs, "language": info.language}
    except Exception as e:
        log.warning("faster-whisper not available: %s", e)
    try:
        import whisper
        m = whisper.load_model(os.environ.get("WHISPER_MODEL","small"))
        r = m.transcribe(audio_path)
        segments = [{"start": s["start"], "end": s["end"], "text": s["text"]} for s in r.get("segments",[])]
        return {"transcript": r.get("text",""), "segments": segments, "language": r.get("language","en")}
    except Exception as e:
        log.warning("whisper not available: %s", e)
    return {"transcript":"mock transcript", "segments":[{"start":0,"end":3,"text":"mock transcript"}], "language":"en"}

def diarize_with_pyannote(audio_path):
    try:
        from pyannote.audio import Pipeline
        token = os.environ.get("HUGGINGFACE_HUB_TOKEN")
        pipeline = Pipeline.from_pretrained("pyannote/speaker-diarization", use_auth_token=token)
        diar = pipeline(audio_path)
        out=[]
        for turn, _, speaker in diar.itertracks(yield_label=True):
            out.append({"start":turn.start,"end":turn.end,"speaker":speaker})
        return out
    except Exception as e:
        log.warning("pyannote not available: %s", e)
    return [{"start":0,"end":3,"speaker":"SPK_001"},{"start":3,"end":6,"speaker":"SPK_002"}]

def analyze_frames_with_blip(frames):
    try:
        from transformers import Blip2Processor, Blip2ForConditionalGeneration
        import torch
        device = "cuda" if torch.cuda.is_available() else "cpu"
        proc = Blip2Processor.from_pretrained("Salesforce/blip2-opt-2.7b")
        model = Blip2ForConditionalGeneration.from_pretrained("Salesforce/blip2-opt-2.7b").to(device)
        caps=[]
        for img in frames:
            inputs = proc(images=img, return_tensors="pt").to(device)
            outs = model.generate(**inputs, max_new_tokens=64)
            caps.append({"timestamp": getattr(img,"timestamp",None),"caption": proc.decode(outs[0], skip_special_tokens=True)})
        return {"scene_descriptions": caps}
    except Exception as e:
        log.warning("BLIP not available: %s", e)
    return {"scene_descriptions":[{"timestamp":None,"caption":"mock scene"}]}

def style_with_openai(text, styles):
    try:
        import openai, os
        key = os.environ.get("OPENAI_API_KEY")
        if not key:
            raise RuntimeError("OPENAI_API_KEY not set")
        openai.api_key = key
        out={}
        for s in styles:
            prompt = f"Rewrite the following in {s} style:\n\n{text}"
            resp = openai.ChatCompletion.create(model=os.environ.get("OPENAI_MODEL","gpt-4o-mini"), messages=[{"role":"user","content":prompt}], temperature=0.7)
            out[s]=resp["choices"][0]["message"]["content"].strip()
        return out
    except Exception as e:
        log.warning("OpenAI not available: %s", e)
    T={"professional":"Good afternoon. {base}","humorous":"Buckle up! {base} 😂","poetic":"Like whispers, {base}","casual":"Hey! {base}"}
    return {s:T.get(s,"{base}").format(base=text) for s in styles}
