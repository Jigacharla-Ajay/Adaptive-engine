"""
database.py - MongoDB connection using Motor (async)
"""

import os
from motor.motor_asyncio import AsyncIOMotorClient
from dotenv import load_dotenv

load_dotenv()

MONGO_URI = os.getenv("MONGO_URI")

client = AsyncIOMotorClient(MONGO_URI)
db = client["adaptive_engine"]

# Collections
questions_col  = db["questions"]
sessions_col   = db["user_sessions"]
