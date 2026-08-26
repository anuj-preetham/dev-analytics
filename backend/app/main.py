from fastapi import FastAPI

from app.api.auth import router as auth_router
from app.api.users import router as users_router
from app.api.github import router as github_router

app = FastAPI()

app.include_router(auth_router)
app.include_router(users_router)
app.include_router(github_router)


@app.get("/")
def root():
    return {"message": "Developer Analytics API"}