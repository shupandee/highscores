from motor.motor_asyncio import AsyncIOMotorClient
import mongomock
from app.config import settings

client = None
_mongo_client = None


def get_database():
    return _mongo_client[settings.database_name]


async def connect_db():
    global client, _mongo_client
    _mongo_client = mongomock.MongoClient()
    print("✅ Connected to in-memory MongoDB (mongomock)")


async def close_db():
    global _mongo_client
    _mongo_client = None
    print("MongoDB connection closed")