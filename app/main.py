from fastapi import FastAPI
from app.routes.extraction_routes import router

app = FastAPI()

app.include_router(router)


@app.get("/")
def root():
    return {"message": "API is running"}