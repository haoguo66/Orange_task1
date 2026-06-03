from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import os

from .database import engine, SessionLocal, Base
from .models import *  # noqa: F401,F403
from .routers import auth, devices, inspections, workorders, dashboard
from .seed import init_sample_data

app = FastAPI(title="设备巡检与异常工单系统")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(devices.router)
app.include_router(inspections.router)
app.include_router(workorders.router)
app.include_router(dashboard.router)

os.makedirs("uploads", exist_ok=True)
app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")


@app.on_event("startup")
def startup():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        init_sample_data(db)
    finally:
        db.close()


@app.get("/api/health")
def health():
    return {"status": "ok"}
