"""
AI Service for CareOps Platform
Integrates Google Gemini for intelligent features
"""

import google.generativeai as genai
from typing import Optional, List, Dict, Any
from app.config import settings


class AIService:
    """Handle AI-powered features using Google Gemini"""
    
    def __init__(self):
        # Configure Gemini API
        if hasattr(settings, 'GEMINI_API_KEY') and settings.GEMINI_API_KEY:
            genai.configure(api_key=settings.GEMINI_API_KEY)
            self.model = genai.GenerativeModel('gemini-pro')
            self.enabled = True
        else:
            self.enabled = False
            self.model = None
    
    async def generate_message_draft(
        self,
        context: str,
        message_type: str,
        customer_name: str,
        additional_info: Optional[Dict[str, Any]] = None
    ) -> str:
        """
        Generate a professional message draft using AI
        
        Args:
            context: The context or previous conversation
            message_type: Type of message (welcome, follow_up, reminder, etc.)
            customer_name: Customer's name
            additional_info: Additional context information
        """
        if not self.enabled:
            return self._get_fallback_message(message_type, customer_name)
        
        try:
            prompt = self._build_message_prompt(context, message_type, customer_name, additional_info)
            response = self.model.generate_content(prompt)
            return response.text.strip()
        except Exception as e:
            print(f"AI message generation failed: {e}")
            return self._get_fallback_message(message_type, customer_name)
    
    async def analyze_customer_sentiment(self, message_text: str) -> Dict[str, Any]:
        """
        Analyze customer sentiment from message
        
        Returns:
            {
                'sentiment': 'positive' | 'neutral' | 'negative',
                'score': float (0-1),
                'concerns': List[str],
                'suggested_response': str
            }
        """
        if not self.enabled:
            return {'sentiment': 'neutral', 'score': 0.5, 'concerns': [], 'suggested_response': ''}
        
        try:
            prompt = f"""
            Analyze the sentiment of this customer message and provide insights:
            
            Message: "{message_text}"
            
            Provide analysis in this exact JSON format:
            {{
                "sentiment": "positive/neutral/negative",
                "score": 0.0-1.0,
                "concerns": ["concern1", "concern2"],
                "urgent": true/false,
                "suggested_response_tone": "empathetic/professional/friendly"
            }}
            """
            
            response = self.model.generate_content(prompt)
            # Parse JSON response
            import json
            result = json.loads(response.text.strip())
            return result
        except Exception as e:
            print(f"Sentiment analysis failed: {e}")
            return {'sentiment': 'neutral', 'score': 0.5, 'concerns': [], 'urgent': False}
    
    async def suggest_booking_times(
        self,
        service_duration: int,
        availability_slots: List[Dict],
        preferred_time: Optional[str] = None
    ) -> List[str]:
        """
        Suggest optimal booking times based on availability and preferences
        
        Args:
            service_duration: Duration in minutes
            availability_slots: List of available slots
            preferred_time: Customer's preferred time if any
        """
        if not self.enabled:
            return []
        
        try:
            prompt = f"""
            Given these availability slots: {availability_slots}
            Service duration: {service_duration} minutes
            Customer preference: {preferred_time or 'None'}
            
            Suggest the top 3 most suitable booking times, considering:
            - Customer preference
            - Common business hours popularity
            - Spacing between appointments
            
            Return only a JSON array of datetime strings.
            """
            
            response = self.model.generate_content(prompt)
            import json
            suggestions = json.loads(response.text.strip())
            return suggestions
        except Exception as e:
            print(f"Booking suggestions failed: {e}")
            return []
    
    async def generate_form_questions(
        self,
        service_type: str,
        service_description: str,
        existing_fields: Optional[List[str]] = None
    ) -> List[Dict[str, Any]]:
        """
        Generate intelligent form questions based on service type
        
        Returns:
            List of field definitions with type, label, validation, etc.
        """
        if not self.enabled:
            return self._get_default_form_fields()
        
        try:
            prompt = f"""
            Generate a comprehensive intake form for this service:
            
            Service: {service_type}
            Description: {service_description}
            Existing fields: {existing_fields or []}
            
            Create 5-8 relevant form fields in JSON format:
            [
                {{
                    "field_name": "field_id",
                    "label": "Question text",
                    "type": "text/email/phone/select/textarea/checkbox",
                    "required": true/false,
                    "options": ["option1", "option2"] (if select),
                    "placeholder": "Helper text"
                }}
            ]
            
            Make questions specific to the service and useful for the business.
            """
            
            response = self.model.generate_content(prompt)
            import json
            fields = json.loads(response.text.strip())
            return fields
        except Exception as e:
            print(f"Form generation failed: {e}")
            return self._get_default_form_fields()
    
    async def analyze_inventory_usage(
        self,
        item_name: str,
        usage_history: List[Dict[str, Any]],
        current_quantity: int
    ) -> Dict[str, Any]:
        """
        Analyze inventory usage patterns and provide forecasting
        
        Returns:
            {
                'days_until_stockout': int,
                'recommended_reorder_quantity': int,
                'usage_trend': 'increasing' | 'stable' | 'decreasing',
                'insights': str
            }
        """
        if not self.enabled:
            return {
                'days_until_stockout': 30,
                'recommended_reorder_quantity': current_quantity,
                'usage_trend': 'stable',
                'insights': 'Enable AI for detailed analysis'
            }
        
        try:
            prompt = f"""
            Analyze inventory usage for: {item_name}
            Current quantity: {current_quantity}
            Recent usage: {usage_history}
            
            Provide forecasting in JSON format:
            {{
                "days_until_stockout": estimated_days,
                "recommended_reorder_quantity": quantity,
                "usage_trend": "increasing/stable/decreasing",
                "peak_usage_times": ["Monday", "Friday"],
                "insights": "Brief analysis text"
            }}
            """
            
            response = self.model.generate_content(prompt)
            import json
            analysis = json.loads(response.text.strip())
            return analysis
        except Exception as e:
            print(f"Inventory analysis failed: {e}")
            return {
                'days_until_stockout': 30,
                'recommended_reorder_quantity': current_quantity,
                'usage_trend': 'stable',
                'insights': 'Analysis unavailable'
            }
    
    async def smart_inbox_categorization(
        self,
        messages: List[Dict[str, Any]]
    ) -> Dict[str, List[int]]:
        """
        Categorize inbox messages intelligently
        
        Returns:
            {
                'urgent': [message_ids],
                'follow_up_needed': [message_ids],
                'informational': [message_ids],
                'complaint': [message_ids]
            }
        """
        if not self.enabled:
            return {'urgent': [], 'follow_up_needed': [], 'informational': [], 'complaint': []}
        
        try:
            prompt = f"""
            Categorize these messages by urgency and type:
            {messages}
            
            Return JSON:
            {{
                "urgent": [ids of urgent messages],
                "follow_up_needed": [ids needing response],
                "informational": [ids that are just info],
                "complaint": [ids expressing dissatisfaction]
            }}
            """
            
            response = self.model.generate_content(prompt)
            import json
            categories = json.loads(response.text.strip())
            return categories
        except Exception as e:
            print(f"Inbox categorization failed: {e}")
            return {'urgent': [], 'follow_up_needed': [], 'informational': [], 'complaint': []}
    
    async def generate_summary(self, conversation_history: List[Dict[str, str]]) -> str:
        """Generate a concise summary of a conversation"""
        if not self.enabled:
            return "AI summary not available"
        
        try:
            messages_text = "\n".join([
                f"{msg.get('sender', 'Unknown')}: {msg.get('body', '')}"
                for msg in conversation_history
            ])
            
            prompt = f"""
            Summarize this conversation in 2-3 sentences, highlighting key points and action items:
            
            {messages_text}
            
            Format: Brief, professional summary with any important dates, decisions, or next steps.
            """
            
            response = self.model.generate_content(prompt)
            return response.text.strip()
        except Exception as e:
            print(f"Summary generation failed: {e}")
            return "Summary unavailable"
    
    def _build_message_prompt(
        self,
        context: str,
        message_type: str,
        customer_name: str,
        additional_info: Optional[Dict] = None
    ) -> str:
        """Build prompt for message generation"""
        base_prompt = f"""
        Generate a professional {message_type} message for {customer_name}.
        
        Context: {context}
        Additional information: {additional_info or 'None'}
        
        Requirements:
        - Professional and friendly tone
        - Clear and concise
        - Include specific details from context
        - 2-4 sentences maximum
        - No subject line, just message body
        
        Message:
        """
        return base_prompt
    
    def _get_fallback_message(self, message_type: str, customer_name: str) -> str:
        """Fallback messages when AI is not available"""
        templates = {
            'welcome': f"Hello {customer_name}! Thank you for reaching out to us. We've received your message and will get back to you shortly.",
            'follow_up': f"Hi {customer_name}, we wanted to follow up on your recent inquiry. Is there anything else we can help you with?",
            'reminder': f"Hi {customer_name}, this is a friendly reminder about your upcoming appointment. We look forward to seeing you!",
            'confirmation': f"Hello {customer_name}, your booking has been confirmed. We've sent you all the details via email.",
        }
        return templates.get(message_type, f"Hello {customer_name}, thank you for your message.")
    
    def _get_default_form_fields(self) -> List[Dict[str, Any]]:
        """Default form fields when AI is not available"""
        return [
            {
                "field_name": "full_name",
                "label": "Full Name",
                "type": "text",
                "required": True,
                "placeholder": "Enter your full name"
            },
            {
                "field_name": "email",
                "label": "Email Address",
                "type": "email",
                "required": True,
                "placeholder": "your.email@example.com"
            },
            {
                "field_name": "phone",
                "label": "Phone Number",
                "type": "phone",
                "required": True,
                "placeholder": "+1 (555) 000-0000"
            }
        ]


# Singleton instance
ai_service = AIService()
