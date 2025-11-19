from fastapi import APIRouter, HTTPException, status
from typing import List
from models import Newsletter, NewsletterCreate
from dependencies import get_database

router = APIRouter(prefix="/newsletter", tags=["newsletter"])


@router.post("", response_model=Newsletter, status_code=status.HTTP_201_CREATED)
async def subscribe_newsletter(subscription: NewsletterCreate):
    """Subscribe to newsletter"""
    db = await get_database()
    
    # Check if already subscribed
    existing = await db.newsletter.find_one({"email": subscription.email})
    if existing:
        # If previously unsubscribed, reactivate
        if not existing.get("is_active"):
            await db.newsletter.update_one(
                {"email": subscription.email},
                {"$set": {"is_active": True}}
            )
            existing["is_active"] = True
            return Newsletter(**existing)
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already subscribed"
        )
    
    newsletter_obj = Newsletter(**subscription.model_dump())
    await db.newsletter.insert_one(newsletter_obj.model_dump())
    return newsletter_obj


@router.delete("/{email}")
async def unsubscribe_newsletter(email: str):
    """Unsubscribe from newsletter"""
    db = await get_database()
    
    result = await db.newsletter.update_one(
        {"email": email},
        {"$set": {"is_active": False}}
    )
    
    if result.matched_count == 0:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Email not found"
        )
    
    return {"message": "Unsubscribed successfully"}


@router.get("", response_model=List[Newsletter])
async def get_subscribers(active_only: bool = True, skip: int = 0, limit: int = 100):
    """Get all newsletter subscribers"""
    db = await get_database()
    
    query = {"is_active": True} if active_only else {}
    subscribers = await db.newsletter.find(query).skip(skip).limit(limit).to_list(limit)
    return [Newsletter(**subscriber) for subscriber in subscribers]