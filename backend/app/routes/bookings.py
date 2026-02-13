from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import and_
from typing import List
from datetime import datetime, timedelta
from app.database import get_db
from app.models import User, Booking, Contact, ServiceType, Conversation, BookingStatus
from app.schemas import BookingCreate, BookingUpdate, BookingResponse, ResponseBase
from app.auth import get_current_user
from app.services.automation_service import automation_service

router = APIRouter(prefix="/bookings", tags=["Bookings"])


@router.post("", response_model=BookingResponse, status_code=status.HTTP_201_CREATED)
async def create_booking(
    booking_data: BookingCreate,
    db: Session = Depends(get_db)
):
    """Create a new booking (public endpoint)"""
    # Get or create contact
    contact = db.query(Contact).filter(
        and_(
            Contact.email == booking_data.contact_email if booking_data.contact_email else False,
            Contact.phone == booking_data.contact_phone if booking_data.contact_phone else False
        )
    ).first()
    
    service_type = db.query(ServiceType).filter(
        ServiceType.id == booking_data.service_type_id
    ).first()
    
    if not service_type:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Service type not found"
        )
    
    if not contact:
        contact = Contact(
            workspace_id=service_type.workspace_id,
            name=booking_data.contact_name,
            email=booking_data.contact_email,
            phone=booking_data.contact_phone
        )
        db.add(contact)
        db.commit()
        db.refresh(contact)
        
        # Trigger new contact automation
        workspace = service_type.workspace
        await automation_service.trigger_new_contact(db, contact, workspace)
    
    # Create booking
    booking = Booking(
        contact_id=contact.id,
        service_type_id=booking_data.service_type_id,
        scheduled_at=booking_data.scheduled_at,
        status=BookingStatus.PENDING,
        notes=booking_data.notes
    )
    
    db.add(booking)
    db.commit()
    db.refresh(booking)
    
    # Trigger booking automation
    await automation_service.trigger_booking_created(db, booking, service_type.workspace)
    
    return BookingResponse.from_orm(booking)


@router.get("", response_model=List[BookingResponse])
async def list_bookings(
    status: str = None,
    from_date: datetime = None,
    to_date: datetime = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """List bookings for workspace"""
    query = db.query(Booking).join(ServiceType).filter(
        ServiceType.workspace_id == current_user.workspace_id
    )
    
    if status:
        query = query.filter(Booking.status == status)
    if from_date:
        query = query.filter(Booking.scheduled_at >= from_date)
    if to_date:
        query = query.filter(Booking.scheduled_at <= to_date)
    
    bookings = query.order_by(Booking.scheduled_at.desc()).all()
    return [BookingResponse.from_orm(b) for b in bookings]


@router.get("/{booking_id}", response_model=BookingResponse)
async def get_booking(
    booking_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get booking details"""
    booking = db.query(Booking).filter(Booking.id == booking_id).first()
    if not booking:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Booking not found"
        )
    
    return BookingResponse.from_orm(booking)


@router.put("/{booking_id}", response_model=BookingResponse)
async def update_booking(
    booking_id: int,
    booking_data: BookingUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Update booking"""
    booking = db.query(Booking).filter(Booking.id == booking_id).first()
    if not booking:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Booking not found"
        )
    
    update_data = booking_data.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(booking, field, value)
    
    db.commit()
    db.refresh(booking)
    
    return BookingResponse.from_orm(booking)


@router.delete("/{booking_id}", response_model=ResponseBase)
async def cancel_booking(
    booking_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Cancel booking"""
    booking = db.query(Booking).filter(Booking.id == booking_id).first()
    if not booking:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Booking not found"
        )
    
    booking.status = BookingStatus.CANCELLED
    db.commit()
    
    return ResponseBase(
        success=True,
        message="Booking cancelled successfully"
    )
