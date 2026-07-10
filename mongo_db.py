from pymongo import MongoClient
from config import MONGO_CONFIG

# A single shared client/connection, reused across requests.
_client = MongoClient(MONGO_CONFIG["uri"])
mongo_db = _client[MONGO_CONFIG["database"]]

# Collections are created automatically the first time a document is
# inserted into them -- no manual setup needed, unlike MySQL.
users_collection = mongo_db["users"]
blacklist_collection = mongo_db["blacklisted_tokens"]


def mongo_insert_user(mysql_id: int, username: str, email: str, hashed_password: str):
    """Stores a copy of the user in MongoDB, linked back to the MySQL row
    via mysql_id so both databases stay traceable to one another."""
    return users_collection.insert_one(
        {
            "mysql_id": mysql_id,
            "username": username,
            "email": email,
            "hashed_password": hashed_password,
        }
    )


def mongo_user_exists(username: str, email: str) -> bool:
    return users_collection.find_one(
        {"$or": [{"username": username}, {"email": email}]}
    ) is not None


def mongo_blacklist_token(token: str):
    if not blacklist_collection.find_one({"token": token}):
        blacklist_collection.insert_one({"token": token})


def mongo_is_token_blacklisted(token: str) -> bool:
    return blacklist_collection.find_one({"token": token}) is not None