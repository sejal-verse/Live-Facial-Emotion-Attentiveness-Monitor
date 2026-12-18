from fastapi import FastAPI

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
def health_check():
    return {
        "status": "healthy"
    }
    