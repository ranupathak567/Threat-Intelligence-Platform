from fastapi import FastAPI

from database import engine
from models import Base

from routers.auth import router as auth_router
from routers.ioc import router as ioc_router
from routers.dashboard import router as dashboard_router
from routers.virustotal import router as vt_router   

from logger import logger

app = FastAPI(
    title="Threat Intelligence Platform API",
    version="1.0.0"
)

# 👇 Ye yahan hoga, FastAPI() ke baad
logger.info("Application Started Successfully")

Base.metadata.create_all(bind=engine)

app.include_router(auth_router)
app.include_router(ioc_router)
app.include_router(dashboard_router)
app.include_router(vt_router)


@app.get("/")
def home():
    return {
        "message": "Welcome to Threat Intelligence Platform"
    }
 