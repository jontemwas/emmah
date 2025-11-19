from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List
from datetime import datetime
import uuid


class User(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    email: EmailStr
    full_name: str
    company: Optional[str] = None
    phone: Optional[str] = None
    plan_type: str = "free"  # free or pro
    created_at: datetime = Field(default_factory=datetime.utcnow)
    is_active: bool = True


class UserCreate(BaseModel):
    email: EmailStr
    full_name: str
    company: Optional[str] = None
    phone: Optional[str] = None


class ContactInquiry(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    email: EmailStr
    subject: str
    message: str
    created_at: datetime = Field(default_factory=datetime.utcnow)
    status: str = "new"  # new, in_progress, resolved


class ContactInquiryCreate(BaseModel):
    name: str
    email: EmailStr
    subject: str
    message: str


class Newsletter(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    email: EmailStr
    subscribed_at: datetime = Field(default_factory=datetime.utcnow)
    is_active: bool = True


class NewsletterCreate(BaseModel):
    email: EmailStr


class FAQ(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    question: str
    answer: str
    order: int = 0
    is_active: bool = True
    created_at: datetime = Field(default_factory=datetime.utcnow)


class FAQCreate(BaseModel):
    question: str
    answer: str
    order: int = 0


class RemoteAccessRequest(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    user_id: str
    device_type: str  # mikrotik model
    device_name: str
    ip_address: Optional[str] = None
    vpn_type: str = "free"  # free or pro
    status: str = "pending"  # pending, active, suspended, cancelled
    created_at: datetime = Field(default_factory=datetime.utcnow)
    activated_at: Optional[datetime] = None


class RemoteAccessRequestCreate(BaseModel):
    user_id: str
    device_type: str
    device_name: str
    ip_address: Optional[str] = None
    vpn_type: str = "free"


class Stats(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    isps: int = 500
    vpns: int = 2000
    user_pro: int = 40000
    user_free: int = 5000
    updated_at: datetime = Field(default_factory=datetime.utcnow)


class StatsUpdate(BaseModel):
    isps: Optional[int] = None
    vpns: Optional[int] = None
    user_pro: Optional[int] = None
    user_free: Optional[int] = None