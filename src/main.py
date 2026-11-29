from contextlib import asynccontextmanager

from fastapi import FastAPI
from src.router import app as chats_app
from src.db import create_db


@asynccontextmanager
async def lifespan(app: FastAPI):
    await create_db()
    yield

app = FastAPI(lifespan=lifespan)
app.include_router(chats_app)

@app.get("/")
async def echo():
    return True

@app.get("/create/db")
async def create_db_action():
    await create_db()
    return True