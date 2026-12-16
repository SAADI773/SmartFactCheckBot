
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from app.config import APP_NAME, APP_VERSION, DEBUG
from app.schemas import NewsRequest, NewsResponse
from app.services.predictor import predict_news, load_prediction_model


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
