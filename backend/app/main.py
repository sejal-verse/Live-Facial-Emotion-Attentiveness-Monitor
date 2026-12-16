from fastapi import FastAPI

from app.routes.auth import router as auth_router


# Create the FastAPI application
app = FastAPI(
    title="Live Facial Emotion & Attentiveness Monitor API",
    description="Backend API for the AI Smart Classroom project",
    version="1.0.0"
)

app.include_router(auth_router)

# Welcome route
@app.get("/")
def home():
    return {
        "message": "AI Smart Classroom Backend is running!"
    }


# Health check route
@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }
    