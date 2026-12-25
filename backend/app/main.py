
import json
import os
from datetime import datetime, timedelta, timezone
from pathlib import Path
from uuid import uuid4

from dotenv import load_dotenv
from fastapi import Depends, FastAPI, File, Form, HTTPException, UploadFile, status

# Load backend/.env for local runs (database.py also loads it; this makes main standalone-safe).
load_dotenv(Path(__file__).resolve().parent.parent / ".env", override=False)
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from fastapi.staticfiles import StaticFiles
from jose import JWTError, jwt
from passlib.context import CryptContext
from sqlalchemy import text
from sqlalchemy.orm import Session

from app import models, schemas
from app.database import Base, engine, get_db
from app.tutor import answer_question, build_quiz

# JWT configuration
SECRET_KEY = os.getenv("SECRET_KEY")
if not SECRET_KEY:
    raise RuntimeError(
        "SECRET_KEY is missing. Set it in backend/.env (see backend/.env.example)."
    )

ALGORITHM = os.getenv("ALGORITHM", "HS256")
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "60"))

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
bearer_scheme = HTTPBearer()

# Create FastAPI application
app = FastAPI(
    title="StudyAI API",
    description="AI-powered Student Study Assistant",
    version="1.0.0",
)

# Study materials upload configuration
_default_upload = Path(__file__).resolve().parent.parent / "uploads"
UPLOAD_DIR = Path(os.getenv("UPLOAD_DIR", str(_default_upload)))
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MB

# CORS configuration (comma-separated origins). Use "*" for quick local testing only.
cors_origins_raw = os.getenv(
    "CORS_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173"
)
cors_origins = [origin.strip() for origin in cors_origins_raw.split(",") if origin.strip()]
allow_all_origins = cors_origins == ["*"]

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"] if allow_all_origins else cors_origins,
    allow_credentials=not allow_all_origins,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Serve built frontend (single-service deploy). Built files live in ../frontend/dist.
FRONTEND_DIST = Path(__file__).resolve().parent.parent.parent / "frontend" / "dist"
FRONTEND_INDEX = FRONTEND_DIST / "index.html"


# Create database tables
Base.metadata.create_all(bind=engine)


# Password functions
def hash_password(password: str):
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str):
    return pwd_context.verify(plain_password, hashed_password)


# Generate JWT token
def create_access_token(student_id: int):
    expire = datetime.now(timezone.utc) + timedelta(
        minutes=ACCESS_TOKEN_EXPIRE_MINUTES
    )

    payload = {
        "sub": str(student_id),
        "exp": expire
    }

    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)


# Get currently logged-in student
def get_current_student(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
    db: Session = Depends(get_db)
):
    token = credentials.credentials

    # keep the rest of your existing code here
    credentials_error = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid or expired authentication token",
        headers={"WWW-Authenticate": "Bearer"}
    )

    try:
        payload = jwt.decode(
            token,
            SECRET_KEY,
            algorithms=[ALGORITHM]
        )

        student_id = payload.get("sub")

        if student_id is None:
            raise credentials_error

        student_id = int(student_id)

    except (JWTError, ValueError, TypeError):
        raise credentials_error

    student = db.query(models.Student).filter(
        models.Student.id == student_id
    ).first()

    if student is None:
        raise credentials_error

    return student


# Home API (serves frontend build when available, else JSON status)
@app.get("/")
def home():
    if FRONTEND_INDEX.exists():
        return FileResponse(FRONTEND_INDEX)
    return {
        "message": "Welcome to StudyAI Backend!",
        "status": "Running successfully",
    }


# Health API
@app.get("/api/health")
def health_check():
    return {
        "status": "healthy",
        "application": "StudyAI"
    }


# MySQL connection check
@app.get("/api/db-check")
def database_check():
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))

        return {
            "status": "success",
            "message": "MySQL connected successfully!"
        }

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="MySQL connection failed"
        )


# Student registration
@app.post(
    "/api/auth/register",
    response_model=schemas.StudentResponse
)
def register_student(
    student_data: schemas.StudentRegister,
    db: Session = Depends(get_db)
):
    existing_student = db.query(models.Student).filter(
        models.Student.email == student_data.email
    ).first()

    if existing_student:
        raise HTTPException(
            status_code=400,
            detail="Email already registered"
        )

    new_student = models.Student(
        full_name=student_data.full_name,
        email=student_data.email,
        hashed_password=hash_password(student_data.password)
    )

    try:
        db.add(new_student)
        db.commit()
        db.refresh(new_student)

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Student registration failed"
        )

    return new_student


# Student login
@app.post("/api/auth/login", response_model=schemas.TokenResponse)
def login_student(
    login_data: schemas.StudentLogin,
    db: Session = Depends(get_db)
):
    student = db.query(models.Student).filter(
        models.Student.email == login_data.email
    ).first()

    if not student or not verify_password(
        login_data.password,
        student.hashed_password
    ):
        raise HTTPException(
            status_code=401,
            detail="Incorrect email or password"
        )

    access_token = create_access_token(student.id)

    return {
        "access_token": access_token,
        "token_type": "bearer"
    }


# Protected student profile
@app.get(
    "/api/auth/me",
    response_model=schemas.StudentResponse
)
def get_student_profile(
    current_student: models.Student = Depends(get_current_student)
):
    return current_student

@app.post("/api/materials/upload")
async def upload_study_material(
    title: str = Form(...),
    file: UploadFile = File(...),
    current_student: models.Student = Depends(get_current_student),
    db: Session = Depends(get_db)
):
    # Validate filename extension
    original_name = Path(file.filename or "").name

    if Path(original_name).suffix.lower() != ".pdf":
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are allowed"
        )

    # Validate PDF content type
    if file.content_type != "application/pdf":
        raise HTTPException(
            status_code=400,
            detail="Invalid file content type"
        )

    # Read and validate file size
    content = await file.read(MAX_FILE_SIZE + 1)

    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=413,
            detail="File size exceeds 10 MB limit"
        )

    # Verify PDF signature
    if not content.startswith(b"%PDF-"):
        raise HTTPException(
            status_code=400,
            detail="Invalid PDF file"
        )

    # Generate unique filename
    unique_filename = f"{uuid4().hex}.pdf"
    file_path = UPLOAD_DIR / unique_filename

    try:
        file_path.write_bytes(content)

        material = models.StudyMaterial(
            title=title,
            filename=original_name,
            file_path=str(file_path),
            student_id=current_student.id
        )

        db.add(material)
        db.commit()
        db.refresh(material)

        return {
            "message": "Study material uploaded successfully",
            "id": material.id,
            "title": material.title,
            "filename": material.filename,
            "student_id": material.student_id
        }

    except Exception:
        db.rollback()
        file_path.unlink(missing_ok=True)
        raise HTTPException(
            status_code=500,
            detail="Study material upload failed"
        )

    finally:
        await file.close()


def _today():
    return datetime.now().date()


def _owned_or_404(record, label: str):
    if record is None:
        raise HTTPException(status_code=404, detail=f"{label} not found")
    return record


@app.get("/api/materials", response_model=list[schemas.StudyMaterialResponse])
def list_study_materials(
    current_student: models.Student = Depends(get_current_student),
    db: Session = Depends(get_db),
):
    return (
        db.query(models.StudyMaterial)
        .filter(models.StudyMaterial.student_id == current_student.id)
        .order_by(models.StudyMaterial.id.desc())
        .all()
    )


@app.get("/api/notes", response_model=list[schemas.NoteResponse])
def list_notes(
    current_student: models.Student = Depends(get_current_student),
    db: Session = Depends(get_db),
):
    return (
        db.query(models.Note)
        .filter(models.Note.student_id == current_student.id)
        .order_by(models.Note.id.desc())
        .all()
    )


@app.post("/api/notes", response_model=schemas.NoteResponse)
def create_note(
    note_data: schemas.NoteCreate,
    current_student: models.Student = Depends(get_current_student),
    db: Session = Depends(get_db),
):
    note = models.Note(
        title=note_data.title.strip(),
        content=note_data.content.strip(),
        student_id=current_student.id,
    )
    db.add(note)
    db.commit()
    db.refresh(note)
    return note


@app.put("/api/notes/{note_id}", response_model=schemas.NoteResponse)
def update_note(
    note_id: int,
    note_data: schemas.NoteUpdate,
    current_student: models.Student = Depends(get_current_student),
    db: Session = Depends(get_db),
):
    note = _owned_or_404(
        db.query(models.Note)
        .filter(
            models.Note.id == note_id,
            models.Note.student_id == current_student.id,
        )
        .first(),
        "Note",
    )
    if note_data.title is not None:
        note.title = note_data.title.strip()
    if note_data.content is not None:
        note.content = note_data.content.strip()
    db.commit()
    db.refresh(note)
    return note


@app.delete("/api/notes/{note_id}")
def delete_note(
    note_id: int,
    current_student: models.Student = Depends(get_current_student),
    db: Session = Depends(get_db),
):
    note = _owned_or_404(
        db.query(models.Note)
        .filter(
            models.Note.id == note_id,
            models.Note.student_id == current_student.id,
        )
        .first(),
        "Note",
    )
    db.delete(note)
    db.commit()
    return {"message": "Note deleted"}


@app.get("/api/tasks", response_model=list[schemas.TaskResponse])
def list_tasks(
    current_student: models.Student = Depends(get_current_student),
    db: Session = Depends(get_db),
):
    return (
        db.query(models.StudyTask)
        .filter(models.StudyTask.student_id == current_student.id)
        .order_by(models.StudyTask.task_date.asc(), models.StudyTask.id.asc())
        .all()
    )


@app.post("/api/tasks", response_model=schemas.TaskResponse)
def create_task(
    task_data: schemas.TaskCreate,
    current_student: models.Student = Depends(get_current_student),
    db: Session = Depends(get_db),
):
    task = models.StudyTask(
        title=task_data.title.strip(),
        scheduled_time=(task_data.scheduled_time or "Anytime").strip() or "Anytime",
        task_date=task_data.task_date or _today(),
        done=False,
        student_id=current_student.id,
    )
    db.add(task)
    db.commit()
    db.refresh(task)
    return task


@app.patch("/api/tasks/{task_id}", response_model=schemas.TaskResponse)
def update_task(
    task_id: int,
    task_data: schemas.TaskUpdate,
    current_student: models.Student = Depends(get_current_student),
    db: Session = Depends(get_db),
):
    task = _owned_or_404(
        db.query(models.StudyTask)
        .filter(
            models.StudyTask.id == task_id,
            models.StudyTask.student_id == current_student.id,
        )
        .first(),
        "Task",
    )
    if task_data.title is not None:
        task.title = task_data.title.strip()
    if task_data.scheduled_time is not None:
        task.scheduled_time = task_data.scheduled_time.strip() or "Anytime"
    if task_data.task_date is not None:
        task.task_date = task_data.task_date
    if task_data.done is not None:
        task.done = task_data.done
    db.commit()
    db.refresh(task)
    return task


@app.delete("/api/tasks/{task_id}")
def delete_task(
    task_id: int,
    current_student: models.Student = Depends(get_current_student),
    db: Session = Depends(get_db),
):
    task = _owned_or_404(
        db.query(models.StudyTask)
        .filter(
            models.StudyTask.id == task_id,
            models.StudyTask.student_id == current_student.id,
        )
        .first(),
        "Task",
    )
    db.delete(task)
    db.commit()
    return {"message": "Task deleted"}


@app.get("/api/dashboard")
def student_dashboard(
    current_student: models.Student = Depends(get_current_student),
    db: Session = Depends(get_db),
):
    today = _today()
    week_start = today - timedelta(days=today.weekday())
    tasks = (
        db.query(models.StudyTask)
        .filter(models.StudyTask.student_id == current_student.id)
        .all()
    )
    quizzes = (
        db.query(models.QuizSession)
        .filter(
            models.QuizSession.student_id == current_student.id,
            models.QuizSession.score.is_not(None),
        )
        .all()
    )

    today_tasks = [task for task in tasks if task.task_date == today]
    completed_today = sum(1 for task in today_tasks if task.done)
    week_done = [
        task for task in tasks
        if task.done and week_start <= task.task_date <= week_start + timedelta(days=6)
    ]
    weekly = []
    for offset in range(7):
        day = week_start + timedelta(days=offset)
        count = sum(1 for task in week_done if task.task_date == day)
        weekly.append(count)
    peak = max(weekly) if weekly else 0
    weekly_heights = [round(count / peak * 100) if peak else 0 for count in weekly]

    done_days = {task.task_date for task in tasks if task.done}
    streak = 0
    cursor = today if today in done_days else today - timedelta(days=1)
    while cursor in done_days:
        streak += 1
        cursor -= timedelta(days=1)

    if quizzes:
        quiz_average = round(
            sum((quiz.score / quiz.total) * 100 for quiz in quizzes if quiz.total) / len(quizzes)
        )
    else:
        quiz_average = 0

    goal_percent = round((completed_today / len(today_tasks)) * 100) if today_tasks else 0

    return {
        "study_hours": round(len(week_done) * 1.0, 1),
        "tasks_completed": completed_today,
        "tasks_total": len(today_tasks),
        "quiz_average": quiz_average,
        "study_streak": streak,
        "goal_percent": goal_percent,
        "weekly": weekly_heights,
        "week_counts": weekly,
    }


@app.get("/api/tutor/messages", response_model=list[schemas.TutorMessage])
def tutor_history(
    current_student: models.Student = Depends(get_current_student),
    db: Session = Depends(get_db),
):
    return (
        db.query(models.ChatMessage)
        .filter(models.ChatMessage.student_id == current_student.id)
        .order_by(models.ChatMessage.id.asc())
        .all()
    )


@app.post("/api/tutor", response_model=schemas.TutorMessage)
def ask_tutor(
    payload: schemas.TutorRequest,
    current_student: models.Student = Depends(get_current_student),
    db: Session = Depends(get_db),
):
    question = payload.message.strip()
    reply = answer_question(question)
    db.add(models.ChatMessage(role="user", text=question, student_id=current_student.id))
    assistant = models.ChatMessage(role="assistant", text=reply, student_id=current_student.id)
    db.add(assistant)
    db.commit()
    db.refresh(assistant)
    return assistant


@app.post("/api/quizzes", response_model=schemas.QuizResponse)
def create_quiz(
    payload: schemas.QuizCreate,
    current_student: models.Student = Depends(get_current_student),
    db: Session = Depends(get_db),
):
    topic = payload.topic.strip()
    questions = build_quiz(topic)
    session = models.QuizSession(
        topic=topic,
        questions_json=json.dumps(questions),
        score=None,
        total=len(questions),
        student_id=current_student.id,
    )
    db.add(session)
    db.commit()
    db.refresh(session)
    return {
        "id": session.id,
        "topic": session.topic,
        "questions": [
            {"id": item["id"], "question": item["question"], "options": item["options"]}
            for item in questions
        ],
    }


@app.post("/api/quizzes/{quiz_id}/submit", response_model=schemas.QuizResult)
def submit_quiz(
    quiz_id: int,
    payload: schemas.QuizSubmit,
    current_student: models.Student = Depends(get_current_student),
    db: Session = Depends(get_db),
):
    session = _owned_or_404(
        db.query(models.QuizSession)
        .filter(
            models.QuizSession.id == quiz_id,
            models.QuizSession.student_id == current_student.id,
        )
        .first(),
        "Quiz",
    )
    questions = json.loads(session.questions_json)
    if len(payload.answers) != len(questions):
        raise HTTPException(status_code=400, detail="Answer every question before submitting")

    score = 0
    review = []
    for question, chosen in zip(questions, payload.answers):
        correct = question["answer"]
        is_correct = chosen == correct
        if is_correct:
            score += 1
        review.append({
            "question": question["question"],
            "chosen": question["options"][chosen] if 0 <= chosen < len(question["options"]) else "No answer",
            "correct": question["options"][correct],
            "is_correct": is_correct,
        })

    session.score = score
    db.commit()
    percent = round((score / session.total) * 100) if session.total else 0
    return {
        "id": session.id,
        "topic": session.topic,
        "score": score,
        "total": session.total,
        "percent": percent,
        "review": review,
    }

# Serve frontend static assets / SPA routes (must be after API routes)
if FRONTEND_DIST.exists():
    assets_dir = FRONTEND_DIST / "assets"
    if assets_dir.exists():
        app.mount("/assets", StaticFiles(directory=assets_dir), name="assets")

    @app.get("/{full_path:path}")
    def serve_spa(full_path: str):
        # Don't shadow API routes
        if full_path.startswith("api"):
            raise HTTPException(status_code=404, detail="Not found")
        candidate = FRONTEND_DIST / full_path
        if full_path and candidate.is_file():
            return FileResponse(candidate)
        if FRONTEND_INDEX.exists():
            return FileResponse(FRONTEND_INDEX)
        raise HTTPException(status_code=404, detail="Not found")

