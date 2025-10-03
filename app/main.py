from fastapi import FastAPI
from app.routers import forecast_router
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="FiscalGuide Forecast Service")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # allow all origins for dev, tighten in prod
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(forecast_router.router, prefix="/forecast", tags=["Forecast"])
