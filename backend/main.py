from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.database import Base, engine
from app.routers import scenarios, export

# Create all database tables on startup
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Mini QA Tool",
    description="Gerador de casos de teste a partir de cenários estruturados",
    version="1.0.0",
)

# Allow requests from the React dev server
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3004", "http://127.0.0.1:3004"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(scenarios.router)
app.include_router(export.router)


@app.get("/")
def root():
    return {"message": "Mini QA Tool API is running"}
