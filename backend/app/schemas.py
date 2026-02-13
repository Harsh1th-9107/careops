from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List, Dict, Any
from datetime import datetime
from app.models import UserRole, BookingStatus, FormStatus, MessageChannel, AlertType


# ============= Base Schemas =============

class ResponseBase(BaseModel):
    success: bool
    message: str
    data: Optional[Any] = None


# ============= User Schemas =============

class UserCreate(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=8)
    full_name: str = Field(..., min_length=1)
    role: UserRole = UserRole.STAFF


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class UserResponse(BaseModel):
    id: int
    email: str
    full_name: str
    role: UserRole
    is_active: bool
    workspace_id: Optional[int] = None
    created_at: datetime
    
    class Config:
        from_attributes = True


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    user: UserResponse


# ============= Workspace Schemas =============

class WorkspaceCreate(BaseModel):
    name: str = Field(..., min_length=1)
    address: Optional[str] = None
    timezone: str = "UTC"
    contact_email: EmailStr
    contact_phone: Optional[str] = None


class WorkspaceUpdate(BaseModel):
    name: Optional[str] = None
    address: Optional[str] = None
    timezone: Optional[str] = None
    contact_email: Optional[EmailStr] = None
    contact_phone: Optional[str] = None


class WorkspaceResponse(BaseModel):
    id: int
    name: str
    address: Optional[str]
    timezone: str
    contact_email: str
    contact_phone: Optional[str]
    owner_id: int
    is_active: bool
    created_at: datetime
    
    class Config:
        from_attributes = True


# ============= Integration Schemas =============

class IntegrationCreate(BaseModel):
    integration_type: str
    provider: str
    config: Dict[str, Any]


class IntegrationUpdate(BaseModel):
    config: Optional[Dict[str, Any]] = None
    is_active: Optional[bool] = None


class IntegrationResponse(BaseModel):
    id: int
    workspace_id: int
    integration_type: str
    provider: str
    config: Dict[str, Any]
    is_active: bool
    created_at: datetime
    
    class Config:
        from_attributes = True


# ============= Contact Form Schemas =============

class ContactFormCreate(BaseModel):
    name: str
    fields: List[Dict[str, Any]]
    welcome_message: Optional[str] = None


class ContactFormResponse(BaseModel):
    id: int
    workspace_id: int
    name: str
    fields: List[Dict[str, Any]]
    welcome_message: Optional[str]
    is_active: bool
    created_at: datetime
    
    class Config:
        from_attributes = True


class ContactFormSubmission(BaseModel):
    form_id: int
    data: Dict[str, Any]


# ============= Contact Schemas =============

class ContactCreate(BaseModel):
    name: str
    email: Optional[EmailStr] = None
    phone: Optional[str] = None
    additional_data: Optional[Dict[str, Any]] = None


class ContactResponse(BaseModel):
    id: int
    workspace_id: int
    name: str
    email: Optional[str]
    phone: Optional[str]
    additional_data: Optional[Dict[str, Any]]
    created_at: datetime
    
    class Config:
        from_attributes = True


# ============= Conversation & Message Schemas =============

class MessageCreate(BaseModel):
    conversation_id: int
    channel: MessageChannel
    recipient: str
    subject: Optional[str] = None
    body: str


class MessageResponse(BaseModel):
    id: int
    conversation_id: int
    channel: MessageChannel
    direction: str
    sender: str
    recipient: str
    subject: Optional[str]
    body: str
    is_automated: bool
    is_read: bool
    sent_at: datetime
    
    class Config:
        from_attributes = True


class ConversationResponse(BaseModel):
    id: int
    contact_id: int
    subject: Optional[str]
    is_active: bool
    automation_paused: bool
    last_message_at: datetime
    created_at: datetime
    contact: ContactResponse
    messages: List[MessageResponse] = []
    
    class Config:
        from_attributes = True


# ============= Service Type Schemas =============

class AvailabilitySlotCreate(BaseModel):
    day_of_week: int = Field(..., ge=0, le=6)
    start_time: str
    end_time: str


class AvailabilitySlotResponse(BaseModel):
    id: int
    day_of_week: int
    start_time: str
    end_time: str
    
    class Config:
        from_attributes = True


class ServiceTypeCreate(BaseModel):
    name: str
    description: Optional[str] = None
    duration_minutes: int
    location: Optional[str] = None
    availability_slots: List[AvailabilitySlotCreate] = []


class ServiceTypeUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    duration_minutes: Optional[int] = None
    location: Optional[str] = None
    is_active: Optional[bool] = None


class ServiceTypeResponse(BaseModel):
    id: int
    workspace_id: int
    name: str
    description: Optional[str]
    duration_minutes: int
    location: Optional[str]
    is_active: bool
    created_at: datetime
    availability_slots: List[AvailabilitySlotResponse] = []
    
    class Config:
        from_attributes = True


# ============= Booking Schemas =============

class BookingCreate(BaseModel):
    service_type_id: int
    scheduled_at: datetime
    contact_name: str
    contact_email: Optional[EmailStr] = None
    contact_phone: Optional[str] = None
    notes: Optional[str] = None


class BookingUpdate(BaseModel):
    status: Optional[BookingStatus] = None
    notes: Optional[str] = None


class BookingResponse(BaseModel):
    id: int
    contact_id: int
    service_type_id: int
    scheduled_at: datetime
    status: BookingStatus
    notes: Optional[str]
    confirmation_sent: bool
    reminder_sent: bool
    created_at: datetime
    contact: ContactResponse
    service_type: ServiceTypeResponse
    
    class Config:
        from_attributes = True


# ============= Form Schemas =============

class FormCreate(BaseModel):
    name: str
    description: Optional[str] = None
    fields: List[Dict[str, Any]]
    file_url: Optional[str] = None


class FormResponse(BaseModel):
    id: int
    workspace_id: int
    name: str
    description: Optional[str]
    fields: List[Dict[str, Any]]
    file_url: Optional[str]
    is_active: bool
    created_at: datetime
    
    class Config:
        from_attributes = True


class FormSubmissionCreate(BaseModel):
    data: Dict[str, Any]


class FormSubmissionResponse(BaseModel):
    id: int
    booking_id: int
    form_id: int
    status: FormStatus
    data: Optional[Dict[str, Any]]
    submitted_at: Optional[datetime]
    due_date: Optional[datetime]
    created_at: datetime
    form: FormResponse
    
    class Config:
        from_attributes = True


# ============= Inventory Schemas =============

class InventoryItemCreate(BaseModel):
    name: str
    description: Optional[str] = None
    quantity_available: int
    quantity_per_booking: int = 1
    low_stock_threshold: int = 10


class InventoryItemUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    quantity_available: Optional[int] = None
    quantity_per_booking: Optional[int] = None
    low_stock_threshold: Optional[int] = None


class InventoryItemResponse(BaseModel):
    id: int
    workspace_id: int
    name: str
    description: Optional[str]
    quantity_available: int
    quantity_per_booking: int
    low_stock_threshold: int
    is_active: bool
    created_at: datetime
    
    class Config:
        from_attributes = True


# ============= Alert Schemas =============

class AlertResponse(BaseModel):
    id: int
    workspace_id: int
    alert_type: AlertType
    title: str
    description: Optional[str]
    related_id: Optional[int]
    related_type: Optional[str]
    is_read: bool
    is_resolved: bool
    created_at: datetime
    
    class Config:
        from_attributes = True


# ============= Dashboard Schemas =============

class DashboardStats(BaseModel):
    today_bookings: int
    upcoming_bookings: int
    completed_bookings: int
    no_show_count: int
    new_inquiries: int
    ongoing_conversations: int
    unanswered_messages: int
    pending_forms: int
    overdue_forms: int
    completed_forms: int
    low_stock_items: int
    total_alerts: int


class DashboardResponse(BaseModel):
    stats: DashboardStats
    recent_bookings: List[BookingResponse]
    recent_conversations: List[ConversationResponse]
    recent_alerts: List[AlertResponse]
