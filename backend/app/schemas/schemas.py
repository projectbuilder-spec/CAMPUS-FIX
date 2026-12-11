from typing import Optional, List, Any
from datetime import datetime
from pydantic import BaseModel, EmailStr, Field


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class UserRegister(BaseModel):
    email: EmailStr
    password: str = Field(min_length=6)
    full_name: str = Field(min_length=2)
    role: str = "student"  # student, faculty, maintenance, admin
    usn: Optional[str] = None
    department_id: Optional[int] = None
    semester: Optional[int] = None
    section: Optional[str] = None


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class UserOut(BaseModel):
    id: int
    email: str
    full_name: str
    role_name: str
    is_active: bool
    is_verified: bool
    points: int
    avatar_url: Optional[str] = None

    class Config:
        from_attributes = True


class ComplaintCreate(BaseModel):
    category: str
    subcategory: str
    title: str = Field(min_length=4, max_length=200)
    description: str = Field(min_length=10)
    building_name: Optional[str] = None
    floor: Optional[str] = None
    room_number: Optional[str] = None
    department_id: Optional[int] = None
    priority: str = "MEDIUM"
    is_anonymous: bool = False


class ComplaintStatusUpdate(BaseModel):
    status: str
    remarks: Optional[str] = None


class ComplaintAssign(BaseModel):
    staff_id: int
    notes: Optional[str] = None
    resolution_deadline_hours: int = 48


class ComplaintCommentCreate(BaseModel):
    content: str = Field(min_length=1)
    is_internal: bool = False


class ComplaintFeedbackCreate(BaseModel):
    rating: int = Field(ge=1, le=5)
    comment: Optional[str] = None


class AnnouncementCreate(BaseModel):
    title: str
    content: str
    category: str = "COLLEGE"
    priority: str = "NORMAL"
    department_id: Optional[int] = None


class LostFoundCreate(BaseModel):
    item_type: str  # LOST or FOUND
    title: str
    category: str
    description: str
    location: str
    date_str: str


class ClaimCreate(BaseModel):
    found_item_id: int
    verification_details: str


class FacilityBookingCreate(BaseModel):
    facility_id: int
    booking_date: str
    start_time: str
    end_time: str
    purpose: str


class FeedbackCreate(BaseModel):
    category: str
    subject: str
    message: str
    is_anonymous: bool = False


class AIChatRequest(BaseModel):
    prompt: str = Field(min_length=2)


class MarketplaceCreate(BaseModel):
    title: str
    category: str
    condition: str
    price: float = Field(ge=0)
    description: str
