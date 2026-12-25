
from datetime import date

from pydantic import BaseModel, EmailStr, Field


class StudentRegister(BaseModel):
    full_name: str = Field(min_length=2, max_length=255)
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)


class StudentResponse(BaseModel):
    id: int
    full_name: str
    email: EmailStr

    class Config:
        from_attributes = True

class StudentLogin(BaseModel):
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str


class StudyMaterialCreate(BaseModel):
    title: str = Field(min_length=2, max_length=255)


class StudyMaterialResponse(BaseModel):
    id: int
    title: str
    filename: str
    student_id: int

    class Config:
        from_attributes = True


class NoteCreate(BaseModel):
    title: str = Field(min_length=1, max_length=255)
    content: str = Field(min_length=1, max_length=20000)


class NoteUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=255)
    content: str | None = Field(default=None, min_length=1, max_length=20000)


class NoteResponse(BaseModel):
    id: int
    title: str
    content: str
    student_id: int

    class Config:
        from_attributes = True


class TaskCreate(BaseModel):
    title: str = Field(min_length=1, max_length=255)
    scheduled_time: str = Field(default="Anytime", max_length=50)
    task_date: date | None = None


class TaskUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=255)
    scheduled_time: str | None = Field(default=None, max_length=50)
    task_date: date | None = None
    done: bool | None = None


class TaskResponse(BaseModel):
    id: int
    title: str
    scheduled_time: str
    task_date: date
    done: bool
    student_id: int

    class Config:
        from_attributes = True


class TutorRequest(BaseModel):
    message: str = Field(min_length=1, max_length=4000)


class TutorMessage(BaseModel):
    id: int
    role: str
    text: str

    class Config:
        from_attributes = True


class QuizCreate(BaseModel):
    topic: str = Field(min_length=2, max_length=255)


class QuizQuestionPublic(BaseModel):
    id: int
    question: str
    options: list[str]


class QuizResponse(BaseModel):
    id: int
    topic: str
    questions: list[QuizQuestionPublic]


class QuizSubmit(BaseModel):
    answers: list[int]


class QuizResult(BaseModel):
    id: int
    topic: str
    score: int
    total: int
    percent: int
    review: list[dict]
