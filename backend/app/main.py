from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.database import Base, engine
from app.models import segment, reading  # importing them registers the tables with Base
from app.routes import segments, status, readings, alerts

app = FastAPI(title="Pipeline Monitor API")

# Websites allowed to call this API from a browser.
# Add the deployed frontend address here once it exists.
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Create any tables that don't exist yet in Supabase
Base.metadata.create_all(bind=engine)

app.include_router(segments.router)
app.include_router(status.router)
app.include_router(readings.router)
app.include_router(alerts.router)

@app.get("/")
def root():
    return {"message": "Pipeline Monitor API is running"}
