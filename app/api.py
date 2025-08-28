from fastapi import APIRouter, UploadFile, File, Form, HTTPException
from fastapi.responses import JSONResponse, FileResponse
import json, os
from app.pipeline.orchestrator import Orchestrator
from app.utils.media import save_temp
api_router = APIRouter()
orch = Orchestrator()
@api_router.get("/health")
def health():
    return {"status":"ok"}
@api_router.post("/process")
async def process(file: UploadFile = File(...), styles: str = Form(None)):
    try:
        style_list = json.loads(styles) if styles else None
    except Exception:
        raise HTTPException(status_code=400, detail="styles must be JSON list")
    tmp = save_temp(file)
    try:
        res = orch.process(tmp, styles=style_list)
        return JSONResponse(res)
    finally:
        try:
            os.remove(tmp)
        except:
            pass
@api_router.get("/download/srt/{video_id}")
def download_srt(video_id: str):
    p = orch.get_srt_path(video_id)
    if p and os.path.exists(p):
        return FileResponse(p, media_type="text/plain", filename=os.path.basename(p))
    raise HTTPException(status_code=404, detail="Not found")
