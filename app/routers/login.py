from fastapi.responses import RedirectResponse
from fastapi import status, Request
from fastapi.templating import Jinja2Templates
from fastapi import APIRouter

router = APIRouter()
templates = Jinja2Templates(directory="app/templates")

@router.get("/", include_in_schema=False)
async def root():
    return RedirectResponse(url="/login")

@router.get("/login", include_in_schema=False)
async def login_page(request: Request):
    return templates.TemplateResponse("login.html", {"request": request})