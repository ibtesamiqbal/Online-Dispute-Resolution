from pymongo import MongoClient
from gridfs import GridFS
from app.config import settings

_client = MongoClient(settings.MONGO_URI)
_db = _client[settings.MONGO_DB]
fs = GridFS(_db)

def db():  # raw db for collections
    return _db

def save_file(content: bytes, filename: str, content_type: str, metadata: dict) -> str:
    return str(fs.put(content, filename=filename, content_type=content_type, **{"metadata": metadata}))

def get_file(file_id: str):
    from bson import ObjectId
    return fs.get(ObjectId(file_id))

def save_document(collection: str, doc: dict) -> str:
    res = db()[collection].insert_one(doc)
    return str(res.inserted_id)

def find_one(collection: str, query: dict):
    return db()[collection].find_one(query)

def update_one(collection: str, query: dict, update: dict):
    return db()[collection].update_one(query, update)

def list_files_by_case(case_id: str):
    return db()["fs.files"].find({"metadata.case_id": case_id}).sort("uploadDate", 1)
