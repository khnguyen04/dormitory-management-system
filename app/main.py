from dotenv import load_dotenv
from pathlib import Path
load_dotenv(dotenv_path=Path(__file__).parent / ".env")

from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from fastapi import FastAPI
from app.routers import authenticate, login, manager_funtion, student_function


app = FastAPI()

# Mount static files
app.mount("/static", StaticFiles(directory="app/static"), name="static")

# Set up template rendering (views folder)
templates = Jinja2Templates(directory="app/templates")

# Include auth router
app.include_router(login.router)
app.include_router(authenticate.router)
app.include_router(manager_funtion.router)
app.include_router(student_function.router)
