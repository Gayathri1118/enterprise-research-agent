from fastapi import FastAPI

from .database import Base, engine
from .api.research import router as research_router

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Enterprise Research Intelligence Agent",
    description="AI-powered enterprise research and intelligence platform",
    version="1.0.0"
)

# Register research routes
app.include_router(research_router)


@app.get("/")
def root():
    return {
        "message": "Enterprise Research Intelligence Agent is running",
        "status": "healthy"
    }


@app.get("/health")
def health():
    return {
        "status": "ok"
    }