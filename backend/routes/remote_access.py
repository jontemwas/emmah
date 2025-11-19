from fastapi import APIRouter, HTTPException, status
from typing import List
from models import RemoteAccessRequest, RemoteAccessRequestCreate
from dependencies import get_database
from datetime import datetime

router = APIRouter(prefix="/remote-access", tags=["remote-access"])


@router.post("", response_model=RemoteAccessRequest, status_code=status.HTTP_201_CREATED)
async def create_remote_access_request(request: RemoteAccessRequestCreate):
    """Create a new remote access request"""
    db = await get_database()
    
    # Verify user exists
    user = await db.users.find_one({"id": request.user_id})
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    request_obj = RemoteAccessRequest(**request.model_dump())
    await db.remote_access_requests.insert_one(request_obj.model_dump())
    return request_obj


@router.get("", response_model=List[RemoteAccessRequest])
async def get_remote_access_requests(skip: int = 0, limit: int = 100):
    """Get all remote access requests"""
    db = await get_database()
    requests = await db.remote_access_requests.find().skip(skip).limit(limit).to_list(limit)
    return [RemoteAccessRequest(**req) for req in requests]


@router.get("/user/{user_id}", response_model=List[RemoteAccessRequest])
async def get_user_remote_access_requests(user_id: str):
    """Get all remote access requests for a specific user"""
    db = await get_database()
    requests = await db.remote_access_requests.find({"user_id": user_id}).to_list(100)
    return [RemoteAccessRequest(**req) for req in requests]


@router.get("/{request_id}", response_model=RemoteAccessRequest)
async def get_remote_access_request(request_id: str):
    """Get a specific remote access request"""
    db = await get_database()
    request = await db.remote_access_requests.find_one({"id": request_id})
    if not request:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Remote access request not found"
        )
    return RemoteAccessRequest(**request)


@router.patch("/{request_id}/status")
async def update_request_status(request_id: str, new_status: str):
    """Update the status of a remote access request"""
    db = await get_database()
    
    valid_statuses = ["pending", "active", "suspended", "cancelled"]
    if new_status not in valid_statuses:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid status. Must be one of: {', '.join(valid_statuses)}"
        )
    
    update_data = {"status": new_status}
    if new_status == "active":
        update_data["activated_at"] = datetime.utcnow()
    
    result = await db.remote_access_requests.update_one(
        {"id": request_id},
        {"$set": update_data}
    )
    
    if result.matched_count == 0:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Remote access request not found"
        )
    
    return {"message": "Status updated successfully"}


@router.delete("/{request_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_remote_access_request(request_id: str):
    """Delete a remote access request"""
    db = await get_database()
    result = await db.remote_access_requests.delete_one({"id": request_id})
    if result.deleted_count == 0:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Remote access request not found"
        )
    return None