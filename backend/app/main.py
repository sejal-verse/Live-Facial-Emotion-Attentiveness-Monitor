from fastapi import FastAPI

# Create the FastAPI application
app = FastAPI(
    title="Live Facial Emotion & Attentiveness Monitor API",
    description="Backend API for the AI Smart Classroom project",
    version="1.0.0"
)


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
    