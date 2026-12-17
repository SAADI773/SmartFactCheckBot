
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from app.config import APP_NAME, APP_VERSION, DEBUG
from app.schemas import NewsRequest, NewsResponse
from app.services.predictor import predict_news, load_prediction_model

from starlette.middleware.sessions import SessionMiddleware

from app.config import SECRET_KEY, SESSION_MAX_AGE
from app.auth import router as auth_router

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Load the trained model once when the server starts
    load_prediction_model()
    yield
    # Server shutdown


app = FastAPI(
    title=APP_NAME,
    description="AI-powered Fake News Classification System",
    version=APP_VERSION,
    debug=DEBUG,
    lifespan=lifespan
)

# Secure session middleware
app.add_middleware(
    SessionMiddleware,
    secret_key=SECRET_KEY,
    session_cookie="sfb_session",
    max_age=SESSION_MAX_AGE,
    same_site="lax",
    https_only=not DEBUG
)

# Authentication routes
app.include_router(auth_router)

# Static Files
app.mount(
    "/static",
    StaticFiles(directory="app/static"),
    name="static"
)


# HTML Templates
templates = Jinja2Templates(directory="app/templates")


# Home Route
@app.get("/", response_class=HTMLResponse)
def home(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={}
    )


# Health Check
@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "application": APP_NAME,
        "version": APP_VERSION
    }


# News Prediction
@app.post("/predict", response_model=NewsResponse)
def predict(request: NewsRequest):
    result = predict_news(request.text)
    return result
