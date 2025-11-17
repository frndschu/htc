from fastapi import FastAPI, Depends, UploadFile, File, Form, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
import shutil
from .models import Video
from .database import get_db
from .auth import get_current_user, allow_upload

app = FastAPI()
templates = Jinja2Templates(directory="templates")
VIDEO_FOLDER = "app/static/videos/"

# Home page (search)
@app.get("/", response_class=HTMLResponse)
def home(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

# Search results
@app.get("/search", response_class=HTMLResponse)
def search(request: Request, q: str, db: Session = Depends(get_db)):
    query = f"%{q.lower()}%"
    results = db.query(Video).filter(
        (Video.title.ilike(query)) |
        (Video.tags.ilike(query)) |
        (Video.comment.ilike(query))
    ).all()
    return templates.TemplateResponse("results.html", {"request": request, "results": results})

# Upload page (GET)
@app.get("/upload", response_class=HTMLResponse)
def upload_page(request: Request):
    return templates.TemplateResponse("upload.html", {"request": request})

# Upload endpoint (POST)
@app.post("/upload")
def upload_video(
    title: str = Form(...),
    comment: str = Form(...),
    tags: str = Form(...),
    file: UploadFile = File(...),
    doc_link: str = Form(None),
    db: Session = Depends(get_db)
):
    

    file_location = VIDEO_FOLDER + file.filename
    with open(file_location, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    new_video = Video(
        title=title,
        comment=comment,
        tags=tags.lower(),
        file_path="/" + file_location,
        doc_link=doc_link
    )
    db.add(new_video)
    db.commit()
    db.refresh(new_video)

    return {"success": True, "id": new_video.id}
