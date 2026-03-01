from fastapi import FastAPI, Request
from fastapi.templating import Jinja2Templates
from src.api import tires, wheels
from src.config import settings
from src.logger.logger import setup_logging
import logging

setup_logging()
logger = logging.getLogger(__name__)

app = FastAPI(title="Client API for Tires and Wheels Shop")
templates = Jinja2Templates(directory="templates")

# UI маршруты (до API роутеров)
@app.get("/tires/ui")
async def tires_ui(request: Request):
    return templates.TemplateResponse("tires.html", {"request": request})

@app.get("/wheels/ui")
async def wheels_ui(request: Request):
    return templates.TemplateResponse("wheels.html", {"request": request})

# API роутеры
app.include_router(tires.router)
app.include_router(wheels.router)

@app.get("/")
async def root():
    return {"message": "Client API is running. Use /tires or /wheels endpoints."}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("src.main:app", host=settings.HOST, port=settings.PORT, reload=True)