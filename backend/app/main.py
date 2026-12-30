from fastapi import FastAPI, Depends, HTTPException, status
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.routes.auth import router as auth_router
from app.routes.students import router as students_router
from app.routes.teachers import router as teachers_router
from app.routes.classrooms import router as classrooms_router
from app.routes.memberships import router as memberships_router
from app.routes.monitoring import router as monitoring_router


app = FastAPI(
    title="Live Facial Emotion & Attentiveness Monitor API",
    description="Backend API for the AI Smart Classroom project",
    version="1.0.0",
)

app.include_router(auth_router)
app.include_router(students_router)
app.include_router(teachers_router)
app.include_router(classrooms_router)
app.include_router(memberships_router)
app.include_router(monitoring_router)


@app.get("/")
def home():
    return {
        "message": "AI Smart Classroom Backend is running!"
    }


@app.get("/health")
def health_check(db: Session = Depends(get_db)):
    try:
        db.execute(text("SELECT 1"))
    except SQLAlchemyError as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Database unavailable",
        ) from exc

    return {
        "status": "healthy",
        "database": "connected",
    }
    