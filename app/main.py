from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from app.api import api_router

app = FastAPI(title="Caption Enhancer API")

# Register API router
app.include_router(api_router, prefix="/api", tags=["API"])

# Serve frontend
app.mount("/", StaticFiles(directory="frontend", html=True), name="frontend")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
