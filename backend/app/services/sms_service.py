from twilio.rest import Client
from typing import Optional
from app.config import settings


class SMSService:
    """Handle SMS communications via Twilio"""
    
    def __init__(self):
        self.account_sid = settings.TWILIO_ACCOUNT_SID
        self.auth_token = settings.TWILIO_AUTH_TOKEN
        self.from_number = settings.TWILIO_PHONE_NUMBER
        
        if self.account_sid and self.auth_token:
            self.client = Client(self.account_sid, self.auth_token)
        else:
            self.client = None
    
    async def send_sms(self, to_number: str, message: str) -> bool:
        """Send an SMS message"""
        if not self.client:
            print("SMS service not configured")
            return False
        
        try:
            message = self.client.messages.create(
                body=message,
                from_=self.from_number,
                to=to_number
            )
            return True
        except Exception as e:
            print(f"SMS sending failed: {str(e)}")
            return False
    
    async def send_welcome_sms(self, to_number: str, name: str) -> bool:
        """Send welcome SMS to new contact"""
        message = f"Hello {name}! Thank you for contacting {settings.APP_NAME}. We'll be in touch soon."
        return await self.send_sms(to_number, message)
    
    async def send_booking_confirmation_sms(
        self,
        to_number: str,
        name: str,
        service_name: str,
        scheduled_at: str
    ) -> bool:
        """Send booking confirmation SMS"""
        message = f"Hi {name}, your {service_name} appointment is confirmed for {scheduled_at}. See you then! - {settings.APP_NAME}"
        return await self.send_sms(to_number, message)
    
    async def send_booking_reminder_sms(
        self,
        to_number: str,
        name: str,
        service_name: str,
        scheduled_at: str
    ) -> bool:
        """Send booking reminder SMS"""
        message = f"Reminder: Your {service_name} appointment is scheduled for {scheduled_at}. - {settings.APP_NAME}"
        return await self.send_sms(to_number, message)
    
    async def send_form_request_sms(
        self,
        to_number: str,
        name: str,
        form_link: str
    ) -> bool:
        """Send form completion request SMS"""
        message = f"Hi {name}, please complete your form: {form_link} - {settings.APP_NAME}"
        return await self.send_sms(to_number, message)


# Singleton instance
sms_service = SMSService()
