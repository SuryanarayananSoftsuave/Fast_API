from routers.user import router as user_router
from core.auth_route import router as auth_router
from fastapi import FastAPI
from contextlib import asynccontextmanager
from pymongo import MongoClient
from motor.motor_asyncio import AsyncIOMotorClient
import os
from dotenv import load_dotenv

load_dotenv()

@asynccontextmanager
async def lifespan(app: FastAPI):
    print("Application startup")
    app.mongo_client = AsyncIOMotorClient("mongodb://localhost:27017")
    app.mongo_sync_client = MongoClient("mongodb://localhost:27017")
    app.mongodb = app.mongo_client[os.getenv("DATABASE_NAME")]
    app.mongosync = app.mongo_sync_client[os.getenv("DATABASE_NAME")]

    yield

    app.mongo_client.close()
    app.mongo_sync_client.close()
    print("Application shutdown")


app = FastAPI(lifespan=lifespan)

app.include_router(auth_router)
app.include_router(user_router)

@app.get("/")
async def root():
    return {"message": "Welcome to the RAG Technique API"}