import os, tempfile
ALLOWED={".mp4",".mov",".webm",".mkv",".avi"}
def validate_ext(fn):
    ext = os.path.splitext(fn)[1].lower()
    if ext not in ALLOWED:
        raise ValueError("Unsupported ext")
def save_temp(uploaded_file):
    validate_ext(uploaded_file.filename)
    fd,path = tempfile.mkstemp(suffix=os.path.splitext(uploaded_file.filename)[1])
    with os.fdopen(fd,"wb") as f:
        f.write(uploaded_file.file.read())
    return path
