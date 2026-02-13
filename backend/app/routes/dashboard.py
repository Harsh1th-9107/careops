from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import and_, func
from datetime import datetime, timedelta
from app.database import get_db
from app.models import (
    User, Booking, Contact, Conversation, Message,
    FormSubmission, Alert, InventoryItem,
    BookingStatus, FormStatus
)
from app.schemas import DashboardResponse, DashboardStats, BookingResponse, ConversationResponse, AlertResponse
from app.auth import get_current_user

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])


@router.get("", response_model=DashboardResponse)
async def get_dashboard(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get dashboard overview"""
    workspace_id = current_user.workspace_id
    today = datetime.utcnow().date()
    tomorrow = today + timedelta(days=1)
    
    # Booking stats
    today_bookings = db.query(func.count(Booking.id)).join(
        Contact
    ).filter(
        Contact.workspace_id == workspace_id,
        func.date(Booking.scheduled_at) == today
    ).scalar()
    
    upcoming_bookings = db.query(func.count(Booking.id)).join(
        Contact
    ).filter(
        Contact.workspace_id == workspace_id,
        Booking.scheduled_at > datetime.utcnow(),
        Booking.status.in_([BookingStatus.PENDING, BookingStatus.CONFIRMED])
    ).scalar()
    
    completed_bookings = db.query(func.count(Booking.id)).join(
        Contact
    ).filter(
        Contact.workspace_id == workspace_id,
        Booking.status == BookingStatus.COMPLETED
    ).scalar()
    
    no_show_count = db.query(func.count(Booking.id)).join(
        Contact
    ).filter(
        Contact.workspace_id == workspace_id,
        Booking.status == BookingStatus.NO_SHOW
    ).scalar()
    
    # Contact & conversation stats
    new_inquiries = db.query(func.count(Contact.id)).filter(
        Contact.workspace_id == workspace_id,
        func.date(Contact.created_at) == today
    ).scalar()
    
    ongoing_conversations = db.query(func.count(Conversation.id)).join(
        Contact
    ).filter(
        Contact.workspace_id == workspace_id,
        Conversation.is_active == True
    ).scalar()
    
    unanswered_messages = db.query(func.count(Message.id)).join(
        Conversation
    ).join(Contact).filter(
        Contact.workspace_id == workspace_id,
        Message.direction == "inbound",
        Message.is_read == False
    ).scalar()
    
    # Form stats
    pending_forms = db.query(func.count(FormSubmission.id)).join(
        Booking
    ).join(Contact).filter(
        Contact.workspace_id == workspace_id,
        FormSubmission.status == FormStatus.PENDING
    ).scalar()
    
    overdue_forms = db.query(func.count(FormSubmission.id)).join(
        Booking
    ).join(Contact).filter(
        Contact.workspace_id == workspace_id,
        FormSubmission.status == FormStatus.OVERDUE
    ).scalar()
    
    completed_forms = db.query(func.count(FormSubmission.id)).join(
        Booking
    ).join(Contact).filter(
        Contact.workspace_id == workspace_id,
        FormSubmission.status == FormStatus.COMPLETED
    ).scalar()
    
    # Inventory stats
    low_stock_items = db.query(func.count(InventoryItem.id)).filter(
        InventoryItem.workspace_id == workspace_id,
        InventoryItem.quantity_available <= InventoryItem.low_stock_threshold
    ).scalar()
    
    # Alert stats
    total_alerts = db.query(func.count(Alert.id)).filter(
        Alert.workspace_id == workspace_id,
        Alert.is_resolved == False
    ).scalar()
    
    # Recent bookings
    recent_bookings_query = db.query(Booking).join(Contact).filter(
        Contact.workspace_id == workspace_id
    ).order_by(Booking.created_at.desc()).limit(5).all()
    
    # Recent conversations
    recent_conversations_query = db.query(Conversation).join(Contact).filter(
        Contact.workspace_id == workspace_id,
        Conversation.is_active == True
    ).order_by(Conversation.last_message_at.desc()).limit(5).all()
    
    # Recent alerts
    recent_alerts_query = db.query(Alert).filter(
        Alert.workspace_id == workspace_id,
        Alert.is_resolved == False
    ).order_by(Alert.created_at.desc()).limit(5).all()
    
    stats = DashboardStats(
        today_bookings=today_bookings or 0,
        upcoming_bookings=upcoming_bookings or 0,
        completed_bookings=completed_bookings or 0,
        no_show_count=no_show_count or 0,
        new_inquiries=new_inquiries or 0,
        ongoing_conversations=ongoing_conversations or 0,
        unanswered_messages=unanswered_messages or 0,
        pending_forms=pending_forms or 0,
        overdue_forms=overdue_forms or 0,
        completed_forms=completed_forms or 0,
        low_stock_items=low_stock_items or 0,
        total_alerts=total_alerts or 0
    )
    
    return DashboardResponse(
        stats=stats,
        recent_bookings=[BookingResponse.from_orm(b) for b in recent_bookings_query],
        recent_conversations=[ConversationResponse.from_orm(c) for c in recent_conversations_query],
        recent_alerts=[AlertResponse.from_orm(a) for a in recent_alerts_query]
    )
