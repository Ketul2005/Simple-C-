from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from pymongo import MongoClient
from datetime import datetime, timezone
import os
import uuid
from typing import List, Optional

# MongoDB connection
MONGO_URL = os.environ.get('MONGO_URL', 'mongodb://localhost:27017')
client = MongoClient(MONGO_URL)
db = client.gratitude_journal

app = FastAPI()

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Curated affirmations
AFFIRMATIONS = [
    {
        "id": "1",
        "text": "I am worthy of love, happiness, and success in all areas of my life.",
        "category": "self-worth"
    },
    {
        "id": "2", 
        "text": "Every challenge I face is an opportunity to grow stronger and wiser.",
        "category": "growth"
    },
    {
        "id": "3",
        "text": "I choose to focus on what I can control and release what I cannot.",
        "category": "peace"
    },
    {
        "id": "4",
        "text": "My mind is clear, my heart is open, and my spirit is strong.",
        "category": "clarity"
    },
    {
        "id": "5",
        "text": "I attract positive energy and surround myself with loving people.",
        "category": "relationships"
    },
    {
        "id": "6",
        "text": "I trust in my ability to make wise decisions and create positive change.",
        "category": "confidence"
    },
    {
        "id": "7",
        "text": "Today I choose joy, gratitude, and compassion for myself and others.",
        "category": "joy"
    },
    {
        "id": "8",
        "text": "I am exactly where I need to be on my unique journey of growth.",
        "category": "acceptance"
    },
    {
        "id": "9",
        "text": "My potential is limitless, and I embrace new opportunities with courage.",
        "category": "potential"
    },
    {
        "id": "10",
        "text": "I forgive myself for past mistakes and embrace this moment with love.",
        "category": "forgiveness"
    }
]

# Pydantic models
class GratitudeEntry(BaseModel):
    id: Optional[str] = None
    text: str
    date: Optional[datetime] = None
    created_at: Optional[datetime] = None

class GratitudeResponse(BaseModel):
    id: str
    text: str
    date: datetime
    created_at: datetime

# API Routes
@app.get("/")
async def root():
    return {"message": "Daily Affirmation & Gratitude Journal API"}

@app.get("/api/affirmations")
async def get_affirmations():
    """Get all curated affirmations"""
    return {"affirmations": AFFIRMATIONS}

@app.get("/api/affirmations/{affirmation_id}")
async def get_affirmation(affirmation_id: str):
    """Get a specific affirmation by ID"""
    affirmation = next((a for a in AFFIRMATIONS if a["id"] == affirmation_id), None)
    if not affirmation:
        raise HTTPException(status_code=404, detail="Affirmation not found")
    return affirmation

@app.get("/api/gratitude", response_model=List[GratitudeResponse])
async def get_gratitude_entries():
    """Get all gratitude entries"""
    try:
        entries = list(db.gratitude_entries.find().sort("created_at", -1))
        return [
            GratitudeResponse(
                id=entry["id"],
                text=entry["text"],
                date=entry["date"],
                created_at=entry["created_at"]
            )
            for entry in entries
        ]
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching entries: {str(e)}")

@app.post("/api/gratitude", response_model=GratitudeResponse)
async def create_gratitude_entry(entry: GratitudeEntry):
    """Create a new gratitude entry"""
    try:
        now = datetime.now(timezone.utc)
        entry_dict = {
            "id": str(uuid.uuid4()),
            "text": entry.text,
            "date": entry.date or now,
            "created_at": now
        }
        
        db.gratitude_entries.insert_one(entry_dict)
        
        return GratitudeResponse(
            id=entry_dict["id"],
            text=entry_dict["text"],
            date=entry_dict["date"],
            created_at=entry_dict["created_at"]
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error creating entry: {str(e)}")

@app.put("/api/gratitude/{entry_id}", response_model=GratitudeResponse)
async def update_gratitude_entry(entry_id: str, entry: GratitudeEntry):
    """Update an existing gratitude entry"""
    try:
        result = db.gratitude_entries.find_one({"id": entry_id})
        if not result:
            raise HTTPException(status_code=404, detail="Entry not found")
        
        update_data = {
            "text": entry.text,
            "date": entry.date or result["date"]
        }
        
        db.gratitude_entries.update_one(
            {"id": entry_id},
            {"$set": update_data}
        )
        
        updated_entry = db.gratitude_entries.find_one({"id": entry_id})
        return GratitudeResponse(
            id=updated_entry["id"],
            text=updated_entry["text"],
            date=updated_entry["date"],
            created_at=updated_entry["created_at"]
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error updating entry: {str(e)}")

@app.delete("/api/gratitude/{entry_id}")
async def delete_gratitude_entry(entry_id: str):
    """Delete a gratitude entry"""
    try:
        result = db.gratitude_entries.delete_one({"id": entry_id})
        if result.deleted_count == 0:
            raise HTTPException(status_code=404, detail="Entry not found")
        return {"message": "Entry deleted successfully"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error deleting entry: {str(e)}")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)