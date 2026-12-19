import os, uuid, subprocess, shutil
from pathlib import Path
from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.responses import FileResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles

BASE = Path(__file__).resolve().parent
WORK = Path(os.getenv("WORK_DIR", "/tmp/yt-cutter"))
WORK.mkdir(parents=True, exist_ok=True)
MAX_MB = int(os.getenv("MAX_UPLOAD_MB", "1500"))
app = FastAPI(title="YT CUTTER")
app.mount("/static", StaticFiles(directory=str(BASE / "static")), name="static")

jobs = {}

@app.get("/", response_class=HTMLResponse)
def home():
    return (BASE / "static" / "index.html").read_text(encoding="utf-8")

@app.get("/api/health")
def health():
    return {"ok": True, "ffmpeg": shutil.which("ffmpeg") is not None}

@app.post("/api/cut")
async def cut_video(
    file: UploadFile = File(...),
    start: str = Form("00:00:00"),
    end: str = Form("00:00:20"),
    resolution: str = Form("source"),
):
    if resolution not in {"source", "1080p", "4k"}:
        raise HTTPException(400, "Invalid resolution")
    if not shutil.which("ffmpeg"):
        raise HTTPException(500, "FFmpeg is not installed on the server")
    suffix = Path(file.filename or "video.mp4").suffix.lower()
    if suffix not in {".mp4", ".mov", ".mkv", ".webm", ".m4v", ".avi"}:
        suffix = ".mp4"
    job_id = uuid.uuid4().hex
    source = WORK / f"{job_id}_source{suffix}"
    output = WORK / f"{job_id}_clip.mp4"
    size = 0
    try:
        with source.open("wb") as dst:
            while True:
                chunk = await file.read(1024 * 1024)
                if not chunk:
                    break
                size += len(chunk)
                if size > MAX_MB * 1024 * 1024:
                    raise HTTPException(413, f"Upload is larger than {MAX_MB} MB")
                dst.write(chunk)
    except Exception:
        source.unlink(missing_ok=True)
        raise
    finally:
        await file.close()

    # Validate time inputs as HH:MM:SS or MM:SS, and ensure end > start.
    def to_seconds(value):
        parts = [int(x) for x in value.strip().split(":")]
        if not 1 <= len(parts) <= 3 or any(x < 0 for x in parts):
            raise ValueError()
        if len(parts) == 3:
            return parts[0]*3600 + parts[1]*60 + parts[2]
        if len(parts) == 2:
            return parts[0]*60 + parts[1]
        return parts[0]
    try:
        s, e = to_seconds(start), to_seconds(end)
        if e <= s:
            raise ValueError()
    except Exception:
        source.unlink(missing_ok=True)
        raise HTTPException(400, "Enter valid start/end times; end must be after start")

    cmd = ["ffmpeg", "-y", "-ss", str(s), "-i", str(source), "-t", str(e-s), "-map", "0:v:0?", "-map", "0:a:0?", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart"]
    if resolution == "1080p":
        cmd += ["-vf", "scale=1920:1080:force_original_aspect_ratio=decrease,pad=1920:1080:(ow-iw)/2:(oh-ih)/2"]
    elif resolution == "4k":
        cmd += ["-vf", "scale=3840:2160:force_original_aspect_ratio=decrease:flags=lanczos,pad=3840:2160:(ow-iw)/2:(oh-ih)/2"]
    cmd += [str(output)]
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=60*60)
        if result.returncode != 0 or not output.exists():
            raise RuntimeError((result.stderr or "FFmpeg processing failed")[-2500:])
    except subprocess.TimeoutExpired:
        source.unlink(missing_ok=True)
        raise HTTPException(504, "Processing took too long on this server")
    except Exception as ex:
        source.unlink(missing_ok=True)
        raise HTTPException(500, f"Processing failed: {str(ex)}")
    source.unlink(missing_ok=True)
    jobs[job_id] = output
    return {"job_id": job_id, "download_url": f"/api/download/{job_id}"}

@app.get("/api/download/{job_id}")
def download(job_id: str):
    path = jobs.get(job_id)
    if not path or not path.exists():
        raise HTTPException(404, "File expired or not found")
    return FileResponse(path, media_type="video/mp4", filename="YT_CUTTER_Export.mp4")
