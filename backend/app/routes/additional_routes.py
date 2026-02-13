"""
Additional API Routes for CareOps Platform
This file contains routes for: Services, Contacts, Messages, Forms, and Inventory
"""

from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime
from app.database import get_db
from app.models import *
from app.schemas import *
from app.auth import get_current_user, get_current_owner

# ============= SERVICE TYPES ROUTES =============
service_router = APIRouter(prefix="/services", tags=["Services"])


@service_router.post("", response_model=ServiceTypeResponse, status_code=status.HTTP_201_CREATED)
async def create_service_type(
    service_data: ServiceTypeCreate,
    current_user: User = Depends(get_current_owner),
    db: Session = Depends(get_db)
):
    """Create new service type"""
    service = ServiceType(
        workspace_id=current_user.workspace_id,
        name=service_data.name,
        description=service_data.description,
        duration_minutes=service_data.duration_minutes,
        location=service_data.location,
        is_active=True
    )
    db.add(service)
    db.commit()
    db.refresh(service)
    
    # Add availability slots
    for slot_data in service_data.availability_slots:
        slot = AvailabilitySlot(
            service_type_id=service.id,
            day_of_week=slot_data.day_of_week,
            start_time=slot_data.start_time,
            end_time=slot_data.end_time
        )
        db.add(slot)
    
    db.commit()
    db.refresh(service)
    
    return ServiceTypeResponse.from_orm(service)


@service_router.get("", response_model=List[ServiceTypeResponse])
async def list_services(
    db: Session = Depends(get_db),
    workspace_id: Optional[int] = None
):
    """List all services (public if workspace_id provided)"""
    if workspace_id:
        services = db.query(ServiceType).filter(
            ServiceType.workspace_id == workspace_id,
            ServiceType.is_active == True
        ).all()
    else:
        services = db.query(ServiceType).filter(ServiceType.is_active == True).all()
    
    return [ServiceTypeResponse.from_orm(s) for s in services]


@service_router.get("/{service_id}", response_model=ServiceTypeResponse)
async def get_service(
    service_id: int,
    db: Session = Depends(get_db)
):
    """Get service details"""
    service = db.query(ServiceType).filter(ServiceType.id == service_id).first()
    if not service:
        raise HTTPException(status_code=404, detail="Service not found")
    return ServiceTypeResponse.from_orm(service)


# ============= CONTACTS ROUTES =============
contact_router = APIRouter(prefix="/contacts", tags=["Contacts"])


@contact_router.post("", response_model=ContactResponse, status_code=status.HTTP_201_CREATED)
async def create_contact(
    contact_data: ContactCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create new contact"""
    from app.services.automation_service import automation_service
    
    contact = Contact(
        workspace_id=current_user.workspace_id,
        name=contact_data.name,
        email=contact_data.email,
        phone=contact_data.phone,
        additional_data=contact_data.additional_data
    )
    db.add(contact)
    db.commit()
    db.refresh(contact)
    
    # Trigger automation
    workspace = db.query(Workspace).filter(Workspace.id == current_user.workspace_id).first()
    await automation_service.trigger_new_contact(db, contact, workspace)
    
    return ContactResponse.from_orm(contact)


@contact_router.get("", response_model=List[ContactResponse])
async def list_contacts(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """List all contacts"""
    contacts = db.query(Contact).filter(
        Contact.workspace_id == current_user.workspace_id
    ).order_by(Contact.created_at.desc()).all()
    
    return [ContactResponse.from_orm(c) for c in contacts]


# ============= CONVERSATIONS & MESSAGES ROUTES =============
message_router = APIRouter(prefix="/conversations", tags=["Messages"])


@message_router.get("", response_model=List[ConversationResponse])
async def list_conversations(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """List all conversations"""
    conversations = db.query(Conversation).join(Contact).filter(
        Contact.workspace_id == current_user.workspace_id
    ).order_by(Conversation.last_message_at.desc()).all()
    
    return [ConversationResponse.from_orm(c) for c in conversations]


@message_router.get("/{conversation_id}", response_model=ConversationResponse)
async def get_conversation(
    conversation_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get conversation with messages"""
    conversation = db.query(Conversation).filter(
        Conversation.id == conversation_id
    ).first()
    
    if not conversation:
        raise HTTPException(status_code=404, detail="Conversation not found")
    
    return ConversationResponse.from_orm(conversation)


@message_router.post("/{conversation_id}/messages", response_model=MessageResponse)
async def send_message(
    conversation_id: int,
    message_data: MessageCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Send message in conversation"""
    from app.services.email_service import email_service
    from app.services.sms_service import sms_service
    
    conversation = db.query(Conversation).filter(
        Conversation.id == conversation_id
    ).first()
    
    if not conversation:
        raise HTTPException(status_code=404, detail="Conversation not found")
    
    # Pause automation when staff replies
    conversation.automation_paused = True
    conversation.last_message_at = datetime.utcnow()
    
    workspace = db.query(Workspace).filter(
        Workspace.id == current_user.workspace_id
    ).first()
    
    # Send via appropriate channel
    sent = False
    if message_data.channel == MessageChannel.EMAIL:
        sent = await email_service.send_email(
            message_data.recipient,
            message_data.subject or "Message from CareOps",
            message_data.body
        )
    elif message_data.channel == MessageChannel.SMS:
        sent = await sms_service.send_sms(
            message_data.recipient,
            message_data.body
        )
    
    # Create message record
    message = Message(
        conversation_id=conversation_id,
        channel=message_data.channel,
        direction="outbound",
        sender=workspace.contact_email if message_data.channel == MessageChannel.EMAIL else workspace.contact_phone,
        recipient=message_data.recipient,
        subject=message_data.subject,
        body=message_data.body,
        is_automated=False,
        is_read=True
    )
    
    db.add(message)
    db.commit()
    db.refresh(message)
    
    return MessageResponse.from_orm(message)


# ============= FORMS ROUTES =============
form_router = APIRouter(prefix="/forms", tags=["Forms"])


@form_router.post("", response_model=FormResponse, status_code=status.HTTP_201_CREATED)
async def create_form(
    form_data: FormCreate,
    current_user: User = Depends(get_current_owner),
    db: Session = Depends(get_db)
):
    """Create new form"""
    form = Form(
        workspace_id=current_user.workspace_id,
        name=form_data.name,
        description=form_data.description,
        fields=form_data.fields,
        file_url=form_data.file_url,
        is_active=True
    )
    db.add(form)
    db.commit()
    db.refresh(form)
    
    return FormResponse.from_orm(form)


@form_router.get("", response_model=List[FormResponse])
async def list_forms(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """List all forms"""
    forms = db.query(Form).filter(
        Form.workspace_id == current_user.workspace_id
    ).all()
    
    return [FormResponse.from_orm(f) for f in forms]


@form_router.post("/{form_id}/link-service/{service_id}")
async def link_form_to_service(
    form_id: int,
    service_id: int,
    current_user: User = Depends(get_current_owner),
    db: Session = Depends(get_db)
):
    """Link form to service type"""
    mapping = ServiceFormMapping(
        service_type_id=service_id,
        form_id=form_id,
        send_after_booking=True
    )
    db.add(mapping)
    db.commit()
    
    return {"success": True, "message": "Form linked to service"}


@form_router.get("/submissions", response_model=List[FormSubmissionResponse])
async def list_form_submissions(
    status: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """List form submissions"""
    query = db.query(FormSubmission).join(Booking).join(Contact).filter(
        Contact.workspace_id == current_user.workspace_id
    )
    
    if status:
        query = query.filter(FormSubmission.status == status)
    
    submissions = query.order_by(FormSubmission.created_at.desc()).all()
    return [FormSubmissionResponse.from_orm(s) for s in submissions]


# ============= INVENTORY ROUTES =============
inventory_router = APIRouter(prefix="/inventory", tags=["Inventory"])


@inventory_router.post("", response_model=InventoryItemResponse, status_code=status.HTTP_201_CREATED)
async def create_inventory_item(
    item_data: InventoryItemCreate,
    current_user: User = Depends(get_current_owner),
    db: Session = Depends(get_db)
):
    """Create inventory item"""
    item = InventoryItem(
        workspace_id=current_user.workspace_id,
        name=item_data.name,
        description=item_data.description,
        quantity_available=item_data.quantity_available,
        quantity_per_booking=item_data.quantity_per_booking,
        low_stock_threshold=item_data.low_stock_threshold,
        is_active=True
    )
    db.add(item)
    db.commit()
    db.refresh(item)
    
    return InventoryItemResponse.from_orm(item)


@inventory_router.get("", response_model=List[InventoryItemResponse])
async def list_inventory(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """List inventory items"""
    items = db.query(InventoryItem).filter(
        InventoryItem.workspace_id == current_user.workspace_id
    ).all()
    
    return [InventoryItemResponse.from_orm(i) for i in items]


@inventory_router.put("/{item_id}", response_model=InventoryItemResponse)
async def update_inventory(
    item_id: int,
    item_data: InventoryItemUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Update inventory item"""
    from app.services.automation_service import automation_service
    
    item = db.query(InventoryItem).filter(InventoryItem.id == item_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Item not found")
    
    update_data = item_data.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(item, field, value)
    
    # Check if low stock alert needed
    if item.quantity_available <= item.low_stock_threshold:
        workspace = db.query(Workspace).filter(Workspace.id == current_user.workspace_id).first()
        await automation_service.trigger_inventory_low(db, item, workspace)
    
    db.commit()
    db.refresh(item)
    
    return InventoryItemResponse.from_orm(item)
