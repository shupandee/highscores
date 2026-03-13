from motor.motor_asyncio import AsyncIOMotorClient
from app.config import settings

client: AsyncIOMotorClient = None


def get_database():
    return client[settings.database_name]


async def connect_db():
    global client
    client = AsyncIOMotorClient(settings.mongodb_uri)
    # Ping to verify connection
    await client.admin.command("ping")
    print("✅ Connected to MongoDB")


async def close_db():
    global client
    if client:
        client.close()
        print("MongoDB connection closed")
