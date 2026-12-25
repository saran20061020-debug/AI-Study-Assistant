import os
from datetime import datetime, timedelta, timezone

from jose import jwt
from fastapi import HTTPException
from app.schemas import StudentLogin, TokenResponse
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pwdlib import PasswordHash

from app.database import get_db
from app.models import Student
from app.schemas import StudentRegister, StudentResponse

from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from jose import JWTError
from fastapi import Security
from app.schemas import StudentResponse

router = APIRouter(prefix="/api/auth", tags=["Authentication"])

password_hash = PasswordHash.recommended()


@router.post("/register", response_model=StudentResponse)
def register_student(
    student: StudentRegister,
    db: Session = Depends(get_db)
):
    existing_student = db.query(Student).filter(
        Student.email == student.email
    ).first()

    if existing_student:
        raise HTTPException(
            status_code=400,
            detail="Email already registered"
        )

    new_student = Student(
        full_name=student.full_name,
        email=student.email,
        hashed_password=password_hash.hash(student.password)
    )

    db.add(new_student)
    db.commit()
    db.refresh(new_student)

    return new_student

# JWT configuration
SECRET_KEY = os.getenv("SECRET_KEY")
ALGORITHM = os.getenv("ALGORITHM", "HS256")
ACCESS_TOKEN_EXPIRE_MINUTES = int(
    os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "30")
)


def create_access_token(data: dict):
    if not SECRET_KEY:
        raise RuntimeError("SECRET_KEY is missing in .env")

    to_encode = data.copy()

    expire = datetime.now(timezone.utc) + timedelta(
        minutes=ACCESS_TOKEN_EXPIRE_MINUTES
    )

    to_encode.update({"exp": expire})

    return jwt.encode(
        to_encode,
        SECRET_KEY,
        algorithm=ALGORITHM
    )


@router.post("/login", response_model=TokenResponse)
def login_student(
    student: StudentLogin,
    db: Session = Depends(get_db)
):
    user = db.query(Student).filter(
        Student.email == student.email
    ).first()

    if not user:
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password"
        )

    if not password_hash.verify(
        student.password,
        user.hashed_password
    ):
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password"
        )

    access_token = create_access_token(
        data={"sub": str(user.id)}
    )

    return {
        "access_token": access_token,
        "token_type": "bearer"
    }

# Bearer token authentication
security = HTTPBearer()


def get_current_student(
    credentials: HTTPAuthorizationCredentials = Security(security),
    db: Session = Depends(get_db)
):
    token = credentials.credentials

    try:
        payload = jwt.decode(
            token,
            SECRET_KEY,
            algorithms=[ALGORITHM]
        )

        student_id = payload.get("sub")

        if student_id is None:
            raise HTTPException(
                status_code=401,
                detail="Invalid token"
            )

    except JWTError:
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired token"
        )

    student = db.query(Student).filter(
        Student.id == int(student_id)
    ).first()

    if student is None:
        raise HTTPException(
            status_code=401,
            detail="Student not found"
        )

    return student


# Protected student profile
@router.get("/me", response_model=StudentResponse)
def get_student_profile(
    current_student: Student = Depends(get_current_student)
):
    return current_student
