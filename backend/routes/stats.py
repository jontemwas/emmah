from fastapi import APIRouter, HTTPException, status
from models import Stats, StatsUpdate
from dependencies import get_database
from datetime import datetime

router = APIRouter(prefix="/stats", tags=["stats"])


@router.get("", response_model=Stats)
async def get_stats():
    """Get current statistics"""
    db = await get_database()
    
    # Get the most recent stats
    stats = await db.stats.find_one(sort=[("updated_at", -1)])
    
    if not stats:
        # If no stats exist, create default ones
        default_stats = Stats()
        await db.stats.insert_one(default_stats.model_dump())
        return default_stats
    
    return Stats(**stats)


@router.put("", response_model=Stats)
async def update_stats(stats_update: StatsUpdate):
    """Update statistics"""
    db = await get_database()
    
    # Get current stats
    current_stats = await db.stats.find_one(sort=[("updated_at", -1)])
    
    if not current_stats:
        # Create new stats if none exist
        new_stats = Stats(**stats_update.dict(exclude_none=True))
        await db.stats.insert_one(new_stats.model_dump())
        return new_stats
    
    # Update only provided fields
    update_data = stats_update.dict(exclude_none=True)
    update_data["updated_at"] = datetime.utcnow()
    
    await db.stats.update_one(
        {"id": current_stats["id"]},
        {"$set": update_data}
    )
    
    updated_stats = await db.stats.find_one({"id": current_stats["id"]})
    return Stats(**updated_stats)


@router.post("/increment")
async def increment_stats(field: str, amount: int = 1):
    """Increment a specific stat field"""
    db = await get_database()
    
    valid_fields = ["isps", "vpns", "user_pro", "user_free"]
    if field not in valid_fields:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid field. Must be one of: {', '.join(valid_fields)}"
        )
    
    # Get current stats
    current_stats = await db.stats.find_one(sort=[("updated_at", -1)])
    
    if not current_stats:
        current_stats = Stats()
        await db.stats.insert_one(current_stats.model_dump())
    
    # Increment the field
    await db.stats.update_one(
        {"id": current_stats.get("id", current_stats.id)},
        {
            "$inc": {field: amount},
            "$set": {"updated_at": datetime.utcnow()}
        }
    )
    
    updated_stats = await db.stats.find_one({"id": current_stats.get("id", current_stats.id)})
    return Stats(**updated_stats)