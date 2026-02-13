"""
Enhanced Form Routes with AI-Powered Form Generation
"""

from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Query
from sqlalchemy.orm import Session
from typing import List, Optional, Dict, Any
from datetime import datetime, timedelta
from app.database import get_db
from app.models import *
from app.schemas import *
from app.auth import get_current_user, get_current_owner
from app.services.ai_service import ai_service
from app.services.email_service import email_service
import json

enhanced_form_router = APIRouter(prefix="/forms", tags=["Forms Enhanced"])


# ============= AI-POWERED FORM GENERATION =============

@enhanced_form_router.post("/ai-generate", response_model=Dict[str, Any])
async def ai_generate_form(
    service_type_id: int,
    custom_requirements: Optional[str] = None,
    current_user: User = Depends(get_current_owner),
    db: Session = Depends(get_db)
):
    """Generate form fields using AI based on service type"""
    
    service = db.query(ServiceType).filter(
        ServiceType.id == service_type_id,
        ServiceType.workspace_id == current_user.workspace_id
    ).first()
    
    if not service:
        raise HTTPException(status_code=404, detail="Service type not found")
    
    # Get existing forms for this service to avoid duplicates
    existing_mappings = db.query(ServiceFormMapping).filter(
        ServiceFormMapping.service_type_id == service_type_id
    ).all()
    
    existing_field_names = []
    for mapping in existing_mappings:
        form = db.query(Form).filter(Form.id == mapping.form_id).first()
        if form:
            existing_field_names.extend([f.get('field_name') for f in form.fields])
    
    # Generate fields using AI
    generated_fields = await ai_service.generate_form_questions(
        service_type=service.name,
        service_description=service.description or "",
        existing_fields=existing_field_names
    )
    
    return {
        'service_name': service.name,
        'suggested_form_name': f"{service.name} Intake Form",
        'generated_fields': generated_fields,
        'total_fields': len(generated_fields),
        'instructions': 'Review and customize these fields before creating the form'
    }


@enhanced_form_router.post("/create-from-ai", response_model=FormResponse)
async def create_form_from_ai_generation(
    form_name: str,
    service_type_id: int,
    generated_fields: List[Dict[str, Any]],
    customize_fields: Optional[List[Dict[str, Any]]] = None,
    current_user: User = Depends(get_current_owner),
    db: Session = Depends(get_db)
):
    """Create a form from AI-generated fields with optional customization"""
    
    # Use customized fields if provided, otherwise use generated
    final_fields = customize_fields if customize_fields else generated_fields
    
    # Create form
    form = Form(
        workspace_id=current_user.workspace_id,
        name=form_name,
        description=f"Auto-generated form for better service delivery",
        fields=final_fields,
        is_active=True
    )
    
    db.add(form)
    db.commit()
    db.refresh(form)
    
    # Link to service type
    mapping = ServiceFormMapping(
        service_type_id=service_type_id,
        form_id=form.id,
        send_after_booking=True
    )
    db.add(mapping)
    db.commit()
    
    return FormResponse.from_orm(form)


# ============= FORM MANAGEMENT =============

@enhanced_form_router.get("/templates", response_model=List[Dict[str, Any]])
async def get_form_templates(
    category: Optional[str] = Query(None, description="healthcare|fitness|beauty|consulting"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get pre-built form templates"""
    
    templates = {
        'healthcare': {
            'name': 'Healthcare Intake Form',
            'fields': [
                {'field_name': 'medical_history', 'label': 'Medical History', 'type': 'textarea', 'required': True},
                {'field_name': 'allergies', 'label': 'Known Allergies', 'type': 'textarea', 'required': False},
                {'field_name': 'medications', 'label': 'Current Medications', 'type': 'textarea', 'required': False},
                {'field_name': 'emergency_contact', 'label': 'Emergency Contact', 'type': 'text', 'required': True},
                {'field_name': 'insurance', 'label': 'Insurance Provider', 'type': 'text', 'required': False}
            ]
        },
        'fitness': {
            'name': 'Fitness Assessment Form',
            'fields': [
                {'field_name': 'fitness_goals', 'label': 'Fitness Goals', 'type': 'textarea', 'required': True},
                {'field_name': 'experience_level', 'label': 'Experience Level', 'type': 'select', 'required': True, 'options': ['Beginner', 'Intermediate', 'Advanced']},
                {'field_name': 'injuries', 'label': 'Previous Injuries', 'type': 'textarea', 'required': False},
                {'field_name': 'availability', 'label': 'Preferred Training Times', 'type': 'text', 'required': True}
            ]
        },
        'beauty': {
            'name': 'Beauty Service Consultation',
            'fields': [
                {'field_name': 'skin_type', 'label': 'Skin Type', 'type': 'select', 'required': True, 'options': ['Dry', 'Oily', 'Combination', 'Sensitive']},
                {'field_name': 'allergies', 'label': 'Product Allergies', 'type': 'textarea', 'required': False},
                {'field_name': 'preferences', 'label': 'Service Preferences', 'type': 'textarea', 'required': False},
                {'field_name': 'previous_services', 'label': 'Previous Services', 'type': 'textarea', 'required': False}
            ]
        },
        'consulting': {
            'name': 'Consultation Intake Form',
            'fields': [
                {'field_name': 'company_name', 'label': 'Company Name', 'type': 'text', 'required': True},
                {'field_name': 'industry', 'label': 'Industry', 'type': 'text', 'required': True},
                {'field_name': 'challenges', 'label': 'Current Challenges', 'type': 'textarea', 'required': True},
                {'field_name': 'goals', 'label': 'Desired Outcomes', 'type': 'textarea', 'required': True},
                {'field_name': 'timeline', 'label': 'Project Timeline', 'type': 'text', 'required': False}
            ]
        }
    }
    
    if category and category in templates:
        return [templates[category]]
    
    return list(templates.values())


@enhanced_form_router.post("/create-from-template", response_model=FormResponse)
async def create_form_from_template(
    template_name: str,
    service_type_id: int,
    customize_name: Optional[str] = None,
    current_user: User = Depends(get_current_owner),
    db: Session = Depends(get_db)
):
    """Create form from template"""
    
    # Get template (this would come from templates list)
    templates = await get_form_templates(None, current_user, db)
    template = next((t for t in templates if t['name'] == template_name), None)
    
    if not template:
        raise HTTPException(status_code=404, detail="Template not found")
    
    form = Form(
        workspace_id=current_user.workspace_id,
        name=customize_name or template['name'],
        description=f"Form created from {template_name} template",
        fields=template['fields'],
        is_active=True
    )
    
    db.add(form)
    db.commit()
    db.refresh(form)
    
    # Link to service
    mapping = ServiceFormMapping(
        service_type_id=service_type_id,
        form_id=form.id,
        send_after_booking=True
    )
    db.add(mapping)
    db.commit()
    
    return FormResponse.from_orm(form)


# ============= FORM SUBMISSIONS & TRACKING =============

@enhanced_form_router.get("/submissions/analytics", response_model=Dict[str, Any])
async def get_form_submission_analytics(
    form_id: Optional[int] = None,
    days: int = Query(30, description="Days of history to analyze"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get analytics on form submissions"""
    
    query = db.query(FormSubmission).join(Booking).join(Contact).filter(
        Contact.workspace_id == current_user.workspace_id,
        FormSubmission.created_at >= datetime.utcnow() - timedelta(days=days)
    )
    
    if form_id:
        query = query.filter(FormSubmission.form_id == form_id)
    
    submissions = query.all()
    
    # Calculate stats
    total = len(submissions)
    completed = len([s for s in submissions if s.status == FormStatus.COMPLETED])
    pending = len([s for s in submissions if s.status == FormStatus.PENDING])
    overdue = len([s for s in submissions if s.status == FormStatus.OVERDUE])
    
    completion_rate = (completed / total * 100) if total > 0 else 0
    
    # Average time to complete
    completed_submissions = [s for s in submissions if s.status == FormStatus.COMPLETED and s.submitted_at]
    avg_completion_time = 0
    if completed_submissions:
        times = [(s.submitted_at - s.created_at).total_seconds() / 3600 for s in completed_submissions]
        avg_completion_time = sum(times) / len(times)
    
    return {
        'total_submissions': total,
        'completed': completed,
        'pending': pending,
        'overdue': overdue,
        'completion_rate': round(completion_rate, 2),
        'average_completion_hours': round(avg_completion_time, 2),
        'forms_sent_today': len([s for s in submissions if s.created_at.date() == datetime.utcnow().date()])
    }


@enhanced_form_router.post("/submissions/{submission_id}/remind")
async def send_form_reminder(
    submission_id: int,
    custom_message: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Send reminder for pending form"""
    
    submission = db.query(FormSubmission).filter(
        FormSubmission.id == submission_id
    ).first()
    
    if not submission:
        raise HTTPException(status_code=404, detail="Submission not found")
    
    if submission.status == FormStatus.COMPLETED:
        raise HTTPException(status_code=400, detail="Form already completed")
    
    booking = submission.booking
    contact = booking.contact
    form = db.query(Form).filter(Form.id == submission.form_id).first()
    
    # Send reminder
    if contact.email:
        message = custom_message or f"Reminder: Please complete the {form.name} form for your upcoming appointment."
        form_link = f"http://your-domain.com/forms/{form.id}/submit/{submission.id}"
        
        await email_service.send_form_request(
            contact.email,
            contact.name,
            form.name,
            form_link
        )
        
        submission.reminder_sent = True
        db.commit()
        
        return {'success': True, 'message': 'Reminder sent'}
    
    raise HTTPException(status_code=400, detail="No email address for contact")


@enhanced_form_router.put("/submissions/{submission_id}/submit", response_model=FormSubmissionResponse)
async def submit_form_data(
    submission_id: int,
    submission_data: FormSubmissionCreate,
    db: Session = Depends(get_db)
):
    """Submit form data (public endpoint - no auth required)"""
    
    submission = db.query(FormSubmission).filter(
        FormSubmission.id == submission_id
    ).first()
    
    if not submission:
        raise HTTPException(status_code=404, detail="Submission not found")
    
    if submission.status == FormStatus.COMPLETED:
        raise HTTPException(status_code=400, detail="Form already submitted")
    
    # Update submission
    submission.data = submission_data.data
    submission.status = FormStatus.COMPLETED
    submission.submitted_at = datetime.utcnow()
    
    db.commit()
    db.refresh(submission)
    
    return FormSubmissionResponse.from_orm(submission)


@enhanced_form_router.get("/submissions/overdue", response_model=List[FormSubmissionResponse])
async def get_overdue_submissions(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get all overdue form submissions"""
    
    submissions = db.query(FormSubmission).join(Booking).join(Contact).filter(
        Contact.workspace_id == current_user.workspace_id,
        FormSubmission.status == FormStatus.OVERDUE
    ).order_by(FormSubmission.due_date).all()
    
    return [FormSubmissionResponse.from_orm(s) for s in submissions]


@enhanced_form_router.post("/bulk-remind")
async def bulk_send_reminders(
    submission_ids: List[int],
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Send reminders to multiple pending submissions"""
    
    sent_count = 0
    failed_count = 0
    
    for submission_id in submission_ids:
        try:
            await send_form_reminder(submission_id, None, current_user, db)
            sent_count += 1
        except Exception as e:
            failed_count += 1
            print(f"Failed to send reminder for {submission_id}: {e}")
    
    return {
        'sent': sent_count,
        'failed': failed_count,
        'total': len(submission_ids)
    }


@enhanced_form_router.get("/{form_id}/export-responses")
async def export_form_responses(
    form_id: int,
    format: str = Query("json", description="json|csv"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Export form responses"""
    
    form = db.query(Form).filter(
        Form.id == form_id,
        Form.workspace_id == current_user.workspace_id
    ).first()
    
    if not form:
        raise HTTPException(status_code=404, detail="Form not found")
    
    submissions = db.query(FormSubmission).filter(
        FormSubmission.form_id == form_id,
        FormSubmission.status == FormStatus.COMPLETED
    ).all()
    
    if format == "json":
        export_data = [
            {
                'submission_id': s.id,
                'booking_id': s.booking_id,
                'submitted_at': s.submitted_at.isoformat() if s.submitted_at else None,
                'data': s.data
            }
            for s in submissions
        ]
        return {'form_name': form.name, 'responses': export_data}
    
    # CSV format would require more processing
    return {'message': 'CSV export coming soon'}
