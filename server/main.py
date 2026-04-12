from fastapi import FastAPI, HTTPException, File, UploadFile, Form, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from typing import Optional
import shutil
import os

try:
    from . import database, ai_engine
except ImportError:
    import database
    import ai_engine

app = FastAPI()

uploads_dir = os.path.join(os.path.dirname(__file__), "uploads")
os.makedirs(uploads_dir, exist_ok=True)
app.mount("/uploads", StaticFiles(directory=uploads_dir), name="uploads")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

database.init_db()


class NewComplaint(BaseModel):
    student_name: Optional[str] = "Anonymous"
    description: str


class StatusUpdate(BaseModel):
    status: str
    resolution: Optional[str] = ""


class FeedbackSubmit(BaseModel):
    feedback: str


@app.post("/api/complaints")
async def file_complaint(
    request: Request,
    description: str = Form(...),
    student_name: str = Form("Anonymous"),
    image: Optional[UploadFile] = File(None)
):
    photo_url = None
    if image:
        save_path = os.path.join(uploads_dir, image.filename)
        with open(save_path, "wb") as f:
            shutil.copyfileobj(image.file, f)
        base_url = str(request.base_url).rstrip("/")
        photo_url = f"{base_url}/uploads/{image.filename}"

    result = ai_engine.classify_issue(description)
    
    # Check for duplicates
    recent_issues = database.get_recent_unresolved_complaints(result["category"])
    duplicate_info = ai_engine.check_duplicate(description, result["category"], recent_issues)
    
    if duplicate_info and duplicate_info.get("is_duplicate") and duplicate_info.get("matching_tracking_id"):
        tid = duplicate_info["matching_tracking_id"]
        count = database.increment_duplicate_count(tid)
        return {
            "tracking_id": tid, 
            "analysis": result,
            "is_duplicate": True,
            "duplicate_count": count
        }

    tid = database.add_complaint(
        description=description,
        category=result["category"],
        department=result["department"],
        executive=result["executive"],
        priority=result["priority"],
        confidence=result["confidence"],
        student_name=student_name,
        image_url=photo_url
    )
    return {
        "tracking_id": tid, 
        "analysis": result,
        "is_duplicate": False,
        "duplicate_count": 0
    }


@app.get("/api/complaints")
async def list_complaints():
    return database.get_all_complaints()


@app.get("/api/complaints/student/{name}")
async def complaints_by_student(name: str):
    return database.get_complaints_by_student(name)


@app.patch("/api/complaints/{tid}")
async def update_status(tid: str, body: StatusUpdate):
    database.update_complaint_status(tid, body.status, body.resolution)
    return {"status": "success"}


@app.post("/api/complaints/{tid}/feedback")
async def submit_feedback(tid: str, body: FeedbackSubmit):
    database.add_feedback(tid, body.feedback)
    return {"status": "success"}


@app.post("/api/analyze-image")
async def analyze_image_endpoint(image: UploadFile = File(...)):
    import base64
    content = await image.read()
    b64 = base64.b64encode(content).decode('utf-8')
    description = ai_engine.analyze_image(b64)
    return {"description": description}

@app.get("/api/stats")
async def dashboard_stats():
    by_cat, by_status = database.get_dashboard_stats()
    return {"categories": by_cat, "statuses": by_status}
