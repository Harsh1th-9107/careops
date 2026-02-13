import aiosmtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import List, Optional
from app.config import settings


class EmailService:
    """Handle email communications"""
    
    def __init__(self):
        self.host = settings.SMTP_HOST
        self.port = settings.SMTP_PORT
        self.user = settings.SMTP_USER
        self.password = settings.SMTP_PASSWORD
        self.from_email = settings.SMTP_FROM_EMAIL
        self.from_name = settings.SMTP_FROM_NAME
    
    async def send_email(
        self,
        to_email: str,
        subject: str,
        body: str,
        html: bool = False
    ) -> bool:
        """Send an email"""
        try:
            message = MIMEMultipart("alternative")
            message["Subject"] = subject
            message["From"] = f"{self.from_name} <{self.from_email}>"
            message["To"] = to_email
            
            if html:
                part = MIMEText(body, "html")
            else:
                part = MIMEText(body, "plain")
            
            message.attach(part)
            
            await aiosmtplib.send(
                message,
                hostname=self.host,
                port=self.port,
                username=self.user,
                password=self.password,
                start_tls=True
            )
            
            return True
        except Exception as e:
            print(f"Email sending failed: {str(e)}")
            return False
    
    async def send_welcome_email(self, to_email: str, name: str) -> bool:
        """Send welcome email to new contact"""
        subject = f"Welcome to {settings.APP_NAME}!"
        body = f"""
        Hello {name},
        
        Thank you for reaching out to us. We've received your inquiry and will get back to you soon.
        
        Best regards,
        {settings.APP_NAME} Team
        """
        return await self.send_email(to_email, subject, body)
    
    async def send_booking_confirmation(
        self,
        to_email: str,
        name: str,
        service_name: str,
        scheduled_at: str,
        location: Optional[str] = None
    ) -> bool:
        """Send booking confirmation email"""
        subject = f"Booking Confirmation - {service_name}"
        
        location_text = f"\nLocation: {location}" if location else ""
        
        body = f"""
        Hello {name},
        
        Your booking has been confirmed!
        
        Service: {service_name}
        Date & Time: {scheduled_at}{location_text}
        
        We look forward to seeing you!
        
        Best regards,
        {settings.APP_NAME} Team
        """
        return await self.send_email(to_email, subject, body)
    
    async def send_booking_reminder(
        self,
        to_email: str,
        name: str,
        service_name: str,
        scheduled_at: str
    ) -> bool:
        """Send booking reminder email"""
        subject = f"Reminder: Your {service_name} Appointment"
        body = f"""
        Hello {name},
        
        This is a friendly reminder about your upcoming appointment:
        
        Service: {service_name}
        Date & Time: {scheduled_at}
        
        We look forward to seeing you!
        
        Best regards,
        {settings.APP_NAME} Team
        """
        return await self.send_email(to_email, subject, body)
    
    async def send_form_request(
        self,
        to_email: str,
        name: str,
        form_name: str,
        form_link: str
    ) -> bool:
        """Send form completion request"""
        subject = f"Action Required: Complete {form_name}"
        body = f"""
        Hello {name},
        
        Please complete the following form for your upcoming appointment:
        
        Form: {form_name}
        Link: {form_link}
        
        Thank you for your cooperation!
        
        Best regards,
        {settings.APP_NAME} Team
        """
        return await self.send_email(to_email, subject, body)
    
    async def send_inventory_alert(
        self,
        to_email: str,
        item_name: str,
        quantity: int,
        threshold: int
    ) -> bool:
        """Send low inventory alert"""
        subject = f"Low Inventory Alert: {item_name}"
        body = f"""
        ALERT: Low Inventory
        
        Item: {item_name}
        Current Quantity: {quantity}
        Threshold: {threshold}
        
        Please restock as soon as possible.
        
        {settings.APP_NAME} System
        """
        return await self.send_email(to_email, subject, body)


# Singleton instance
email_service = EmailService()
