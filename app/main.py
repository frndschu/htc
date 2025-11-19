from fastapi import FastAPI, Depends, UploadFile, File, Form, Request
from fastapi.responses import HTMLResponse, FileResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
import shutil
import os
from .models import Video
from .database import get_db

app = FastAPI()
templates = Jinja2Templates(directory="templates")

VIDEO_FOLDER = "app/static/videos/"
os.makedirs(VIDEO_FOLDER, exist_ok=True)

# Mount static files
app.mount("/static", StaticFiles(directory="app/static"), name="static")

# -----------------------------
# Home page (search)
# -----------------------------
@app.get("/", response_class=HTMLResponse)
def home(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

# -----------------------------
# Search results
# -----------------------------
@app.get("/search", response_class=HTMLResponse)
def search(request: Request, q: str, db: Session = Depends(get_db)):
    query = f"%{q.lower()}%"
    results = db.query(Video).filter(
        (Video.title.ilike(query)) |
        (Video.tags.ilike(query)) |
        (Video.comment.ilike(query))
    ).all()

    # Filter out videos whose files are missing
    results = [v for v in results if os.path.exists(os.path.join(VIDEO_FOLDER, v.file_path))]

    return templates.TemplateResponse("index.html", {"request": request, "results": results})

# -----------------------------
# Upload page (GET)
# -----------------------------
@app.get("/upload", response_class=HTMLResponse)
def upload_page(request: Request):
    return templates.TemplateResponse("upload.html", {"request": request})

# -----------------------------
# Upload endpoint (POST)
# -----------------------------
@app.post("/upload")
def upload_video(
    title: str = Form(...),
    comment: str = Form(...),
    tags: str = Form(...),
    file: UploadFile = File(...),
    doc_link: str = Form(None),
    db: Session = Depends(get_db)
):
    # Save file
    file_location = os.path.join(VIDEO_FOLDER, file.filename)
    with open(file_location, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    # Create DB entry
    new_video = Video(
        title=title,
        comment=comment,
        tags=tags.lower(),
        file_path=file.filename,  # store only filename
        doc_link=doc_link,
        status="pending"          # default status
    )
    db.add(new_video)
    db.commit()
    db.refresh(new_video)

    return {"success": True, "id": new_video.id}

# -----------------------------
# Download video
# -----------------------------
@app.get("/download/{video_id}")
def download_video(video_id: int, db: Session = Depends(get_db)):
    video = db.query(Video).filter(Video.id == video_id).first()
    if not video:
        return {"error": "Video not found"}

    file_path = os.path.join(VIDEO_FOLDER, video.file_path)
    if not os.path.exists(file_path):
        return {"error": "File not found"}

    return FileResponse(
        path=file_path,
        media_type='application/octet-stream',
        filename=os.path.basename(file_path)
    )

# -----------------------------
# Report video
# -----------------------------
@app.get("/report/{video_id}")
def report_video(video_id: int, db: Session = Depends(get_db)):
    video = db.query(Video).filter(Video.id == video_id).first()
    if not video:
        return {"error": "Video not found"}

    video.status = "reported"
    db.commit()
    return RedirectResponse(url="/", status_code=303)

# -----------------------------
# Banners
# -----------------------------

@app.get("/banner_test.html", response_class=HTMLResponse)
def banner_test(request: Request):
    return templates.TemplateResponse("banner_test.html", {"request": request})

@app.get("/banner_test_matrix.html", response_class=HTMLResponse)
def banner_test_matrix(request: Request):
    return templates.TemplateResponse("banner_test_matrix.html", {"request": request})
