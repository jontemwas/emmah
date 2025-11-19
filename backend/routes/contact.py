from fastapi import APIRouter, HTTPException, status
from typing import List
from models import ContactInquiry, ContactInquiryCreate
from dependencies import get_database

router = APIRouter(prefix="/contact", tags=["contact"])


@router.post("", response_model=ContactInquiry, status_code=status.HTTP_201_CREATED)
async def create_contact_inquiry(inquiry: ContactInquiryCreate):
    """Submit a contact inquiry"""
    db = await get_database()
    
    inquiry_obj = ContactInquiry(**inquiry.model_dump())
    await db.contact_inquiries.insert_one(inquiry_obj.model_dump())
    return inquiry_obj


@router.get("", response_model=List[ContactInquiry])
async def get_contact_inquiries(skip: int = 0, limit: int = 100):
    """Get all contact inquiries"""
    db = await get_database()
    inquiries = await db.contact_inquiries.find().skip(skip).limit(limit).to_list(limit)
    return [ContactInquiry(**inquiry) for inquiry in inquiries]


@router.get("/{inquiry_id}", response_model=ContactInquiry)
async def get_contact_inquiry(inquiry_id: str):
    """Get a specific contact inquiry"""
    db = await get_database()
    inquiry = await db.contact_inquiries.find_one({"id": inquiry_id})
    if not inquiry:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Contact inquiry not found"
        )
    return ContactInquiry(**inquiry)


@router.patch("/{inquiry_id}/status")
async def update_inquiry_status(inquiry_id: str, status: str):
    """Update the status of a contact inquiry"""
    db = await get_database()
    
    if status not in ["new", "in_progress", "resolved"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid status"
        )
    
    result = await db.contact_inquiries.update_one(
        {"id": inquiry_id},
        {"$set": {"status": status}}
    )
    
    if result.matched_count == 0:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Contact inquiry not found"
        )
    
    return {"message": "Status updated successfully"}