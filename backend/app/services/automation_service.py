from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from app.models import (
    Contact, Conversation, Message, Booking, FormSubmission,
    InventoryItem, Alert, MessageChannel, AlertType, FormStatus
)
from app.services.email_service import email_service
from app.services.sms_service import sms_service


class AutomationService:
    """Handle automated workflows and triggers"""
    
    async def trigger_new_contact(self, db: Session, contact: Contact, workspace):
        """Automation: New contact created"""
        # Create conversation
        conversation = Conversation(
            contact_id=contact.id,
            subject="New Inquiry",
            is_active=True,
            automation_paused=False
        )
        db.add(conversation)
        db.commit()
        db.refresh(conversation)
        
        # Send welcome message
        welcome_sent = False
        
        # Try email first
        if contact.email:
            welcome_sent = await email_service.send_welcome_email(
                contact.email,
                contact.name
            )
            
            if welcome_sent:
                # Log message
                message = Message(
                    conversation_id=conversation.id,
                    channel=MessageChannel.EMAIL,
                    direction="outbound",
                    sender=workspace.contact_email,
                    recipient=contact.email,
                    subject="Welcome",
                    body=f"Welcome {contact.name}! Thank you for reaching out.",
                    is_automated=True,
                    is_read=True
                )
                db.add(message)
        
        # Try SMS if email failed or no email
        if not welcome_sent and contact.phone:
            sms_sent = await sms_service.send_welcome_sms(
                contact.phone,
                contact.name
            )
            
            if sms_sent:
                message = Message(
                    conversation_id=conversation.id,
                    channel=MessageChannel.SMS,
                    direction="outbound",
                    sender=workspace.contact_phone or "System",
                    recipient=contact.phone,
                    body=f"Welcome {contact.name}! Thank you for reaching out.",
                    is_automated=True,
                    is_read=True
                )
                db.add(message)
        
        db.commit()
        return conversation
    
    async def trigger_booking_created(self, db: Session, booking: Booking, workspace):
        """Automation: Booking created"""
        contact = booking.contact
        service = booking.service_type
        
        # Send confirmation
        confirmation_sent = False
        scheduled_str = booking.scheduled_at.strftime("%Y-%m-%d %H:%M")
        
        if contact.email:
            confirmation_sent = await email_service.send_booking_confirmation(
                contact.email,
                contact.name,
                service.name,
                scheduled_str,
                service.location
            )
        
        if not confirmation_sent and contact.phone:
            await sms_service.send_booking_confirmation_sms(
                contact.phone,
                contact.name,
                service.name,
                scheduled_str
            )
        
        booking.confirmation_sent = True
        
        # Create form submissions for linked forms
        from app.models import ServiceFormMapping
        form_mappings = db.query(ServiceFormMapping).filter(
            ServiceFormMapping.service_type_id == service.id
        ).all()
        
        for mapping in form_mappings:
            submission = FormSubmission(
                booking_id=booking.id,
                form_id=mapping.form_id,
                status=FormStatus.PENDING,
                due_date=booking.scheduled_at - timedelta(days=1)
            )
            db.add(submission)
            
            # Send form request
            if contact.email:
                form_link = f"http://your-domain.com/forms/{mapping.form_id}/submit/{submission.id}"
                await email_service.send_form_request(
                    contact.email,
                    contact.name,
                    mapping.form.name,
                    form_link
                )
        
        db.commit()
    
    async def trigger_inventory_low(self, db: Session, item: InventoryItem, workspace):
        """Automation: Low inventory detected"""
        # Create alert
        alert = Alert(
            workspace_id=workspace.id,
            alert_type=AlertType.LOW_INVENTORY,
            title=f"Low Stock: {item.name}",
            description=f"Current quantity: {item.quantity_available}, Threshold: {item.low_stock_threshold}",
            related_id=item.id,
            related_type="inventory_item",
            is_read=False,
            is_resolved=False
        )
        db.add(alert)
        
        # Send email alert to owner
        await email_service.send_inventory_alert(
            workspace.contact_email,
            item.name,
            item.quantity_available,
            item.low_stock_threshold
        )
        
        db.commit()
    
    async def check_overdue_forms(self, db: Session, workspace):
        """Check for overdue forms and create alerts"""
        from app.models import Booking
        
        now = datetime.utcnow()
        
        # Get all pending form submissions that are overdue
        overdue_submissions = db.query(FormSubmission).join(Booking).filter(
            FormSubmission.status == FormStatus.PENDING,
            FormSubmission.due_date < now,
            Booking.contact_id.isnot(None)
        ).all()
        
        for submission in overdue_submissions:
            submission.status = FormStatus.OVERDUE
            
            # Create alert
            alert = Alert(
                workspace_id=workspace.id,
                alert_type=AlertType.OVERDUE_FORM,
                title=f"Overdue Form: {submission.form.name}",
                description=f"Contact: {submission.booking.contact.name}",
                related_id=submission.id,
                related_type="form_submission",
                is_read=False,
                is_resolved=False
            )
            db.add(alert)
        
        db.commit()
    
    async def send_booking_reminders(self, db: Session, workspace):
        """Send reminders for upcoming bookings"""
        # Remind 24 hours before
        reminder_time = datetime.utcnow() + timedelta(hours=24)
        
        bookings = db.query(Booking).filter(
            Booking.scheduled_at <= reminder_time,
            Booking.scheduled_at > datetime.utcnow(),
            Booking.reminder_sent == False
        ).all()
        
        for booking in bookings:
            contact = booking.contact
            service = booking.service_type
            scheduled_str = booking.scheduled_at.strftime("%Y-%m-%d %H:%M")
            
            if contact.email:
                await email_service.send_booking_reminder(
                    contact.email,
                    contact.name,
                    service.name,
                    scheduled_str
                )
            elif contact.phone:
                await sms_service.send_booking_reminder_sms(
                    contact.phone,
                    contact.name,
                    service.name,
                    scheduled_str
                )
            
            booking.reminder_sent = True
        
        db.commit()


# Singleton instance
automation_service = AutomationService()
