"""Daily Tracker — Personal Productivity System Demo"""
import os
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

app = FastAPI()

DIR = os.path.dirname(os.path.abspath(__file__))

app.mount("/static", StaticFiles(directory=DIR), name="static")


@app.get("/")
async def root():
    return FileResponse(os.path.join(DIR, "index.html"))
