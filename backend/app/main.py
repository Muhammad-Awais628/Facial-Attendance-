from fastapi import FastAPI,Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text
from sqlalchemy.orm import Session
from app.database import get_db

app=FastAPI(
    title="Attendance API",
    description="Facial Recognization Attendance system",
    version="1.0.0"
)
# allow react frontend to connect with backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]

)
@app.get("/")
def home():
    return{
        "message":"Welcome to FaceAttend API",
        "status":"running"
    }
@app.get("/api/health")
def health():
    return{
        "backend": "Running",
        "message":"Backend Running"
    }

@app.get("/api/database-test")
def database_test(db:Session = Depends(get_db)):
    try:
        results=db.execute(
            text("SELECT current_database()")
        )
        database_name=results.scalar()
        return{
            "status":"Connected",
            "database":database_name,
            "message":"Database connected Successfully"
        }
    except Exception as error:
        return{
        "status":"Failed",
        "message":str(error)
        }