"""
Enhanced Inbox Routes with AI Features
"""

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from sqlalchemy import desc, and_, or_
from typing import List, Optional
from datetime import datetime, timedelta
from app.database import get_db
from app.models import *
from app.schemas import *
from app.auth import get_current_user
from app.services.ai_service import ai_service
from app.services.email_service import email_service
from app.services.sms_service import sms_service

inbox_router = APIRouter(prefix="/inbox", tags=["Inbox"])


# ============= INBOX OVERVIEW =============

@inbox_router.get("/overview", response_model=Dict[str, Any])
async def get_inbox_overview(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get inbox overview with stats and AI insights"""
    
    # Get all conversations for workspace
    conversations = db.query(Conversation).join(Contact).filter(
        Contact.workspace_id == current_user.workspace_id,
        Conversation.is_active == True
    ).all()
    
    # Basic stats
    total_conversations = len(conversations)
    unread_count = db.query(Message).join(Conversation).join(Contact).filter(
        Contact.workspace_id == current_user.workspace_id,
        Message.direction == "inbound",
        Message.is_read == False
    ).count()
    
    # Get recent messages for AI categorization
    recent_messages = db.query(Message).join(Conversation).join(Contact).filter(
        Contact.workspace_id == current_user.workspace_id,
        Message.created_at >= datetime.utcnow() - timedelta(days=7)
    ).order_by(desc(Message.created_at)).limit(50).all()
    
    # AI categorization
    message_data = [
        {
            'id': msg.id,
            'body': msg.body,
            'sender': msg.sender,
            'created_at': msg.created_at.isoformat()
        }
        for msg in recent_messages
    ]
    
    categories = await ai_service.smart_inbox_categorization(message_data)
    
    # Conversations needing attention
    needs_attention = db.query(Conversation).join(Contact).join(Message).filter(
        Contact.workspace_id == current_user.workspace_id,
        Conversation.is_active == True,
        Message.direction == "inbound",
        Message.is_read == False
    ).distinct().all()
    
    # Automation paused conversations
    automation_paused = db.query(Conversation).join(Contact).filter(
        Contact.workspace_id == current_user.workspace_id,
        Conversation.automation_paused == True
    ).count()
    
    return {
        'total_conversations': total_conversations,
        'unread_count': unread_count,
        'needs_attention': len(needs_attention),
        'automation_paused': automation_paused,
        'ai_categories': categories,
        'recent_activity': {
            'today': db.query(Message).join(Conversation).join(Contact).filter(
                Contact.workspace_id == current_user.workspace_id,
                Message.created_at >= datetime.utcnow().date()
            ).count(),
            'this_week': len(recent_messages)
        }
    }


@inbox_router.get("/conversations", response_model=List[ConversationResponse])
async def list_inbox_conversations(
    filter_by: Optional[str] = Query(None, description="all|unread|urgent|paused"),
    search: Optional[str] = Query(None, description="Search in messages"),
    limit: int = Query(50, le=100),
    offset: int = Query(0),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """List conversations with filtering and search"""
    
    query = db.query(Conversation).join(Contact).filter(
        Contact.workspace_id == current_user.workspace_id
    )
    
    # Apply filters
    if filter_by == "unread":
        query = query.join(Message).filter(
            Message.direction == "inbound",
            Message.is_read == False
        ).distinct()
    elif filter_by == "urgent":
        # Messages from last 24h without reply
        query = query.filter(
            Conversation.last_message_at >= datetime.utcnow() - timedelta(hours=24)
        ).join(Message).filter(
            Message.direction == "inbound"
        ).distinct()
    elif filter_by == "paused":
        query = query.filter(Conversation.automation_paused == True)
    
    # Search
    if search:
        query = query.join(Message).filter(
            or_(
                Message.body.ilike(f"%{search}%"),
                Contact.name.ilike(f"%{search}%")
            )
        ).distinct()
    
    # Order and paginate
    conversations = query.order_by(
        desc(Conversation.last_message_at)
    ).offset(offset).limit(limit).all()
    
    return [ConversationResponse.from_orm(c) for c in conversations]


@inbox_router.get("/conversations/{conversation_id}", response_model=Dict[str, Any])
async def get_conversation_details(
    conversation_id: int,
    include_ai_summary: bool = Query(True),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get conversation with messages and AI insights"""
    
    conversation = db.query(Conversation).filter(
        Conversation.id == conversation_id
    ).first()
    
    if not conversation:
        raise HTTPException(status_code=404, detail="Conversation not found")
    
    # Get all messages
    messages = db.query(Message).filter(
        Message.conversation_id == conversation_id
    ).order_by(Message.sent_at).all()
    
    # Mark inbound messages as read
    db.query(Message).filter(
        Message.conversation_id == conversation_id,
        Message.direction == "inbound",
        Message.is_read == False
    ).update({"is_read": True, "read_at": datetime.utcnow()})
    db.commit()
    
    # AI summary
    summary = None
    if include_ai_summary and len(messages) > 3:
        message_history = [
            {'sender': m.sender, 'body': m.body, 'sent_at': m.sent_at.isoformat()}
            for m in messages
        ]
        summary = await ai_service.generate_summary(message_history)
    
    # Sentiment analysis of latest customer message
    latest_inbound = next(
        (m for m in reversed(messages) if m.direction == "inbound"),
        None
    )
    sentiment = None
    if latest_inbound:
        sentiment = await ai_service.analyze_customer_sentiment(latest_inbound.body)
    
    return {
        'conversation': ConversationResponse.from_orm(conversation),
        'messages': [MessageResponse.from_orm(m) for m in messages],
        'ai_summary': summary,
        'customer_sentiment': sentiment,
        'metadata': {
            'total_messages': len(messages),
            'unread_count': 0,  # All marked read now
            'automation_paused': conversation.automation_paused
        }
    }


@inbox_router.post("/conversations/{conversation_id}/messages", response_model=MessageResponse)
async def send_inbox_message(
    conversation_id: int,
    message_data: MessageCreate,
    use_ai_enhancement: bool = Query(False, description="Use AI to enhance message"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Send message in conversation with optional AI enhancement"""
    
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
    
    contact = conversation.contact
    
    # AI enhancement
    message_body = message_data.body
    if use_ai_enhancement:
        # Get conversation context
        recent_messages = db.query(Message).filter(
            Message.conversation_id == conversation_id
        ).order_by(desc(Message.sent_at)).limit(5).all()
        
        context = "\n".join([
            f"{m.sender}: {m.body}" for m in reversed(recent_messages)
        ])
        
        message_body = await ai_service.generate_message_draft(
            context=context,
            message_type="follow_up",
            customer_name=contact.name,
            additional_info={'original_message': message_data.body}
        )
    
    # Send via appropriate channel
    sent = False
    if message_data.channel == MessageChannel.EMAIL:
        sent = await email_service.send_email(
            message_data.recipient,
            message_data.subject or "Message from CareOps",
            message_body
        )
    elif message_data.channel == MessageChannel.SMS:
        sent = await sms_service.send_sms(
            message_data.recipient,
            message_body
        )
    
    # Create message record
    message = Message(
        conversation_id=conversation_id,
        channel=message_data.channel,
        direction="outbound",
        sender=workspace.contact_email if message_data.channel == MessageChannel.EMAIL else workspace.contact_phone,
        recipient=message_data.recipient,
        subject=message_data.subject,
        body=message_body,
        is_automated=False,
        is_read=True
    )
    
    db.add(message)
    db.commit()
    db.refresh(message)
    
    return MessageResponse.from_orm(message)


@inbox_router.post("/conversations/{conversation_id}/toggle-automation")
async def toggle_automation(
    conversation_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Toggle automation for a conversation"""
    
    conversation = db.query(Conversation).filter(
        Conversation.id == conversation_id
    ).first()
    
    if not conversation:
        raise HTTPException(status_code=404, detail="Conversation not found")
    
    conversation.automation_paused = not conversation.automation_paused
    db.commit()
    
    return {
        'conversation_id': conversation_id,
        'automation_paused': conversation.automation_paused
    }


@inbox_router.post("/conversations/{conversation_id}/archive")
async def archive_conversation(
    conversation_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Archive a conversation"""
    
    conversation = db.query(Conversation).filter(
        Conversation.id == conversation_id
    ).first()
    
    if not conversation:
        raise HTTPException(status_code=404, detail="Conversation not found")
    
    conversation.is_active = False
    db.commit()
    
    return {'success': True, 'message': 'Conversation archived'}


@inbox_router.post("/conversations/{conversation_id}/ai-suggest-reply")
async def ai_suggest_reply(
    conversation_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get AI-suggested reply for conversation"""
    
    conversation = db.query(Conversation).filter(
        Conversation.id == conversation_id
    ).first()
    
    if not conversation:
        raise HTTPException(status_code=404, detail="Conversation not found")
    
    # Get recent messages
    messages = db.query(Message).filter(
        Message.conversation_id == conversation_id
    ).order_by(desc(Message.sent_at)).limit(10).all()
    
    context = "\n".join([
        f"{m.sender}: {m.body}" for m in reversed(messages)
    ])
    
    # Get latest customer message
    latest_customer_msg = next(
        (m for m in messages if m.direction == "inbound"),
        None
    )
    
    if not latest_customer_msg:
        raise HTTPException(status_code=400, detail="No customer message to reply to")
    
    # Analyze sentiment first
    sentiment = await ai_service.analyze_customer_sentiment(latest_customer_msg.body)
    
    # Generate suggested reply
    suggested_reply = await ai_service.generate_message_draft(
        context=context,
        message_type="follow_up",
        customer_name=conversation.contact.name,
        additional_info={
            'sentiment': sentiment.get('sentiment'),
            'concerns': sentiment.get('concerns', [])
        }
    )
    
    return {
        'suggested_reply': suggested_reply,
        'sentiment_analysis': sentiment,
        'confidence': 'high' if sentiment.get('score', 0.5) > 0.7 else 'medium'
    }


@inbox_router.get("/stats/response-time")
async def get_response_time_stats(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get average response time statistics"""
    
    # This would require more complex SQL queries
    # For now, return sample structure
    return {
        'average_response_time_minutes': 45,
        'median_response_time_minutes': 30,
        'fastest_response_minutes': 5,
        'slowest_response_minutes': 240,
        'within_1_hour': 75,  # percentage
        'within_24_hours': 95
    }
