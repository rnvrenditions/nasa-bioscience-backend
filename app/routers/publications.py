from fastapi import APIRouter, Depends, HTTPException, Query
from typing import List
from app.db.mongo_db import get_mongo_db
from app.models.publication import Publication
from motor.motor_asyncio import AsyncIOMotorDatabase
from bson import ObjectId

router = APIRouter(prefix="/publications", tags=["Publications"])

@router.get("/", response_model=List[Publication])
async def get_all_publications(
    db: AsyncIOMotorDatabase = Depends(get_mongo_db),
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100)
):
    publications = await db["publications"].find({}).skip(skip).limit(limit).to_list(length=limit)
    return publications

@router.get("/{id}", response_model=Publication)
async def get_publication_by_id(
    id: str, 
    db: AsyncIOMotorDatabase = Depends(get_mongo_db)
):
    if not ObjectId.is_valid(id):
        raise HTTPException(status_code=400, detail="Invalid MongoDB ID format")

    publication = await db["publications"].find_one({"_id": ObjectId(id)})
    if publication:
        return publication
    raise HTTPException(status_code=404, detail="Publication not found")