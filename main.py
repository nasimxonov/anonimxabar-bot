import logging

from fastapi import FastAPI, Request
from contextlib import asynccontextmanager

from bot.database import init_db
from bot.bot import feed_update


logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s")


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(lifespan=lifespan)


@app.get("/")
async def root():
    return {"message": "Admin Contact Bot is running"}


@app.get("/health")
async def health():
    return {"status": "ok"}


@app.post("/webhook/bot")
async def bot_webhook(request: Request):
    data = await request.json()

    await feed_update(data)

    return {"ok": True}


