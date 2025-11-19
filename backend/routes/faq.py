from fastapi import APIRouter, HTTPException, status
from typing import List
from models import FAQ, FAQCreate
from dependencies import get_database

router = APIRouter(prefix="/faq", tags=["faq"])


@router.post("", response_model=FAQ, status_code=status.HTTP_201_CREATED)
async def create_faq(faq: FAQCreate):
    """Create a new FAQ"""
    db = await get_database()
    
    faq_obj = FAQ(**faq.model_dump())
    await db.faqs.insert_one(faq_obj.model_dump())
    return faq_obj


@router.get("", response_model=List[FAQ])
async def get_faqs(active_only: bool = True):
    """Get all FAQs"""
    db = await get_database()
    
    query = {"is_active": True} if active_only else {}
    faqs = await db.faqs.find(query).sort("order", 1).to_list(100)
    return [FAQ(**faq) for faq in faqs]


@router.get("/{faq_id}", response_model=FAQ)
async def get_faq(faq_id: str):
    """Get a specific FAQ"""
    db = await get_database()
    faq = await db.faqs.find_one({"id": faq_id})
    if not faq:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="FAQ not found"
        )
    return FAQ(**faq)


@router.put("/{faq_id}", response_model=FAQ)
async def update_faq(faq_id: str, faq_update: FAQCreate):
    """Update a FAQ"""
    db = await get_database()
    
    result = await db.faqs.update_one(
        {"id": faq_id},
        {"$set": faq_update.model_dump()}
    )
    
    if result.matched_count == 0:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="FAQ not found"
        )
    
    updated_faq = await db.faqs.find_one({"id": faq_id})
    return FAQ(**updated_faq)


@router.delete("/{faq_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_faq(faq_id: str):
    """Delete a FAQ"""
    db = await get_database()
    result = await db.faqs.delete_one({"id": faq_id})
    if result.deleted_count == 0:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="FAQ not found"
        )
    return None