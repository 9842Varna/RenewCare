
from fastapi import FastAPI

app = FastAPI(
    title="FirstChoice AI",
    description="AI Plant Maintenance Prediction Service",
    version="1.0.0"
)

@app.get("/")
def home():
    return {
        "message": "FirstChoice AI Service Running Successfully"
    }

@app.get("/health")
def health():
    return {
        "status": "healthy"
    }
