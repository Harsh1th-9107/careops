"""
Enhanced Inventory Routes with AI Forecasting and Analytics
"""

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from sqlalchemy import desc, func
from typing import List, Optional, Dict, Any
from datetime import datetime, timedelta
from app.database import get_db
from app.models import *
from app.schemas import *
from app.auth import get_current_user, get_current_owner
from app.services.ai_service import ai_service
from app.services.automation_service import automation_service

enhanced_inventory_router = APIRouter(prefix="/inventory", tags=["Inventory Enhanced"])


# ============= INVENTORY OVERVIEW WITH AI =============

@enhanced_inventory_router.get("/overview", response_model=Dict[str, Any])
async def get_inventory_overview(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get comprehensive inventory overview with AI insights"""
    
    items = db.query(InventoryItem).filter(
        InventoryItem.workspace_id == current_user.workspace_id,
        InventoryItem.is_active == True
    ).all()
    
    # Basic stats
    total_items = len(items)
    low_stock_items = [item for item in items if item.quantity_available <= item.low_stock_threshold]
    critical_items = [item for item in items if item.quantity_available <= item.low_stock_threshold * 0.5]
    
    # Calculate total inventory value (would need pricing data)
    total_value = sum([item.quantity_available for item in items])
    
    # Active alerts
    active_alerts = db.query(InventoryAlert).join(InventoryItem).filter(
        InventoryItem.workspace_id == current_user.workspace_id,
        InventoryAlert.is_resolved == False
    ).count()
    
    return {
        'total_items': total_items,
        'total_quantity': total_value,
        'low_stock_count': len(low_stock_items),
        'critical_stock_count': len(critical_items),
        'active_alerts': active_alerts,
        'items_needing_attention': [
            {
                'id': item.id,
                'name': item.name,
                'quantity': item.quantity_available,
                'threshold': item.low_stock_threshold,
                'status': 'critical' if item.quantity_available <= item.low_stock_threshold * 0.5 else 'low'
            }
            for item in low_stock_items
        ]
    }


@enhanced_inventory_router.get("/items/{item_id}/analytics", response_model=Dict[str, Any])
async def get_item_analytics(
    item_id: int,
    days: int = Query(30, description="Days of history to analyze"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get detailed analytics for inventory item with AI forecasting"""
    
    item = db.query(InventoryItem).filter(
        InventoryItem.id == item_id,
        InventoryItem.workspace_id == current_user.workspace_id
    ).first()
    
    if not item:
        raise HTTPException(status_code=404, detail="Item not found")
    
    # Get usage history (from bookings)
    # This is simplified - in real app, you'd track actual inventory usage
    from_date = datetime.utcnow() - timedelta(days=days)
    
    bookings = db.query(Booking).join(ServiceType).filter(
        ServiceType.workspace_id == current_user.workspace_id,
        Booking.created_at >= from_date,
        Booking.status.in_([BookingStatus.COMPLETED, BookingStatus.CONFIRMED])
    ).all()
    
    # Simulate usage data
    usage_history = [
        {
            'date': booking.created_at.isoformat(),
            'quantity_used': item.quantity_per_booking,
            'booking_id': booking.id
        }
        for booking in bookings
    ]
    
    # AI analysis
    ai_forecast = await ai_service.analyze_inventory_usage(
        item_name=item.name,
        usage_history=usage_history,
        current_quantity=item.quantity_available
    )
    
    # Calculate actual usage stats
    total_used = len(bookings) * item.quantity_per_booking
    avg_daily_usage = total_used / days if days > 0 else 0
    
    return {
        'item': InventoryItemResponse.from_orm(item),
        'usage_stats': {
            'total_used_period': total_used,
            'average_daily_usage': round(avg_daily_usage, 2),
            'days_analyzed': days,
            'total_bookings': len(bookings)
        },
        'ai_forecast': ai_forecast,
        'current_status': {
            'quantity': item.quantity_available,
            'threshold': item.low_stock_threshold,
            'is_low': item.quantity_available <= item.low_stock_threshold,
            'is_critical': item.quantity_available <= item.low_stock_threshold * 0.5
        }
    }


@enhanced_inventory_router.post("/items/{item_id}/forecast")
async def forecast_inventory_needs(
    item_id: int,
    forecast_days: int = Query(30, description="Days to forecast"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Forecast future inventory needs using AI"""
    
    item = db.query(InventoryItem).filter(
        InventoryItem.id == item_id,
        InventoryItem.workspace_id == current_user.workspace_id
    ).first()
    
    if not item:
        raise HTTPException(status_code=404, detail="Item not found")
    
    # Get historical data
    historical_days = 60
    from_date = datetime.utcnow() - timedelta(days=historical_days)
    
    bookings = db.query(Booking).join(ServiceType).filter(
        ServiceType.workspace_id == current_user.workspace_id,
        Booking.created_at >= from_date
    ).all()
    
    usage_history = [
        {
            'date': booking.created_at.isoformat(),
            'quantity_used': item.quantity_per_booking,
            'day_of_week': booking.created_at.strftime('%A')
        }
        for booking in bookings
    ]
    
    # AI forecast
    forecast = await ai_service.analyze_inventory_usage(
        item_name=item.name,
        usage_history=usage_history,
        current_quantity=item.quantity_available
    )
    
    # Calculate projected needs
    upcoming_bookings = db.query(Booking).join(ServiceType).filter(
        ServiceType.workspace_id == current_user.workspace_id,
        Booking.scheduled_at >= datetime.utcnow(),
        Booking.scheduled_at <= datetime.utcnow() + timedelta(days=forecast_days),
        Booking.status.in_([BookingStatus.PENDING, BookingStatus.CONFIRMED])
    ).count()
    
    projected_usage = upcoming_bookings * item.quantity_per_booking
    projected_remaining = item.quantity_available - projected_usage
    
    return {
        'forecast_period_days': forecast_days,
        'current_quantity': item.quantity_available,
        'upcoming_bookings': upcoming_bookings,
        'projected_usage': projected_usage,
        'projected_remaining': projected_remaining,
        'will_run_out': projected_remaining < 0,
        'reorder_recommended': projected_remaining < item.low_stock_threshold,
        'ai_insights': forecast,
        'recommendation': {
            'action': 'reorder' if projected_remaining < item.low_stock_threshold else 'monitor',
            'suggested_quantity': forecast.get('recommended_reorder_quantity', item.quantity_per_booking * 10),
            'urgency': 'high' if projected_remaining < 0 else 'medium' if projected_remaining < item.low_stock_threshold else 'low'
        }
    }


# ============= INVENTORY TRACKING =============

@enhanced_inventory_router.post("/items/{item_id}/adjust")
async def adjust_inventory(
    item_id: int,
    quantity_change: int,
    reason: str,
    notes: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Manually adjust inventory quantity"""
    
    item = db.query(InventoryItem).filter(
        InventoryItem.id == item_id,
        InventoryItem.workspace_id == current_user.workspace_id
    ).first()
    
    if not item:
        raise HTTPException(status_code=404, detail="Item not found")
    
    old_quantity = item.quantity_available
    item.quantity_available += quantity_change
    
    # Ensure not negative
    if item.quantity_available < 0:
        raise HTTPException(status_code=400, detail="Cannot reduce quantity below zero")
    
    # Check if alert needed
    workspace = db.query(Workspace).filter(Workspace.id == current_user.workspace_id).first()
    if item.quantity_available <= item.low_stock_threshold:
        await automation_service.trigger_inventory_low(db, item, workspace)
    
    db.commit()
    
    return {
        'item_id': item.id,
        'old_quantity': old_quantity,
        'new_quantity': item.quantity_available,
        'change': quantity_change,
        'reason': reason,
        'notes': notes
    }


@enhanced_inventory_router.post("/items/{item_id}/restock")
async def restock_item(
    item_id: int,
    quantity: int,
    supplier: Optional[str] = None,
    cost: Optional[float] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Record restocking of inventory item"""
    
    item = db.query(InventoryItem).filter(
        InventoryItem.id == item_id,
        InventoryItem.workspace_id == current_user.workspace_id
    ).first()
    
    if not item:
        raise HTTPException(status_code=404, detail="Item not found")
    
    old_quantity = item.quantity_available
    item.quantity_available += quantity
    
    # Resolve any active alerts
    db.query(InventoryAlert).filter(
        InventoryAlert.item_id == item_id,
        InventoryAlert.is_resolved == False
    ).update({
        'is_resolved': True,
        'resolved_at': datetime.utcnow()
    })
    
    db.commit()
    
    return {
        'item_id': item.id,
        'item_name': item.name,
        'old_quantity': old_quantity,
        'restocked_quantity': quantity,
        'new_quantity': item.quantity_available,
        'supplier': supplier,
        'total_cost': cost,
        'alerts_resolved': True
    }


@enhanced_inventory_router.get("/items/low-stock", response_model=List[InventoryItemResponse])
async def get_low_stock_items(
    include_forecast: bool = Query(True),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get all low stock items with optional AI forecast"""
    
    items = db.query(InventoryItem).filter(
        InventoryItem.workspace_id == current_user.workspace_id,
        InventoryItem.is_active == True
    ).all()
    
    low_stock = [item for item in items if item.quantity_available <= item.low_stock_threshold]
    
    if not include_forecast:
        return [InventoryItemResponse.from_orm(item) for item in low_stock]
    
    # Add forecasts
    results = []
    for item in low_stock:
        item_data = InventoryItemResponse.from_orm(item).dict()
        
        # Quick forecast
        upcoming_bookings = db.query(Booking).join(ServiceType).filter(
            ServiceType.workspace_id == current_user.workspace_id,
            Booking.scheduled_at >= datetime.utcnow(),
            Booking.scheduled_at <= datetime.utcnow() + timedelta(days=14)
        ).count()
        
        projected_usage = upcoming_bookings * item.quantity_per_booking
        days_until_out = (item.quantity_available / (projected_usage / 14)) if projected_usage > 0 else 999
        
        item_data['forecast'] = {
            'days_until_stockout': int(days_until_out),
            'urgency': 'critical' if days_until_out < 7 else 'high'
        }
        
        results.append(item_data)
    
    return results


@enhanced_inventory_router.get("/reports/usage-report")
async def get_usage_report(
    days: int = Query(30),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Generate inventory usage report"""
    
    items = db.query(InventoryItem).filter(
        InventoryItem.workspace_id == current_user.workspace_id,
        InventoryItem.is_active == True
    ).all()
    
    from_date = datetime.utcnow() - timedelta(days=days)
    total_bookings = db.query(Booking).join(ServiceType).filter(
        ServiceType.workspace_id == current_user.workspace_id,
        Booking.created_at >= from_date,
        Booking.status == BookingStatus.COMPLETED
    ).count()
    
    report = []
    for item in items:
        estimated_usage = total_bookings * item.quantity_per_booking
        
        report.append({
            'item_id': item.id,
            'item_name': item.name,
            'current_quantity': item.quantity_available,
            'estimated_usage': estimated_usage,
            'usage_per_day': round(estimated_usage / days, 2),
            'status': 'low' if item.quantity_available <= item.low_stock_threshold else 'good'
        })
    
    return {
        'period_days': days,
        'total_bookings': total_bookings,
        'items': report,
        'generated_at': datetime.utcnow().isoformat()
    }


@enhanced_inventory_router.get("/alerts/active", response_model=List[Dict[str, Any]])
async def get_active_inventory_alerts(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get all active inventory alerts"""
    
    alerts = db.query(InventoryAlert).join(InventoryItem).filter(
        InventoryItem.workspace_id == current_user.workspace_id,
        InventoryAlert.is_resolved == False
    ).order_by(InventoryAlert.created_at).all()
    
    result = []
    for alert in alerts:
        item = alert.item
        result.append({
            'alert_id': alert.id,
            'item_id': item.id,
            'item_name': item.name,
            'quantity_at_alert': alert.quantity_at_alert,
            'current_quantity': item.quantity_available,
            'threshold': item.low_stock_threshold,
            'created_at': alert.created_at.isoformat(),
            'days_open': (datetime.utcnow() - alert.created_at).days
        })
    
    return result


@enhanced_inventory_router.post("/alerts/{alert_id}/resolve")
async def resolve_inventory_alert(
    alert_id: int,
    resolution_note: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Resolve an inventory alert"""
    
    alert = db.query(InventoryAlert).filter(
        InventoryAlert.id == alert_id
    ).first()
    
    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found")
    
    alert.is_resolved = True
    alert.resolved_at = datetime.utcnow()
    
    db.commit()
    
    return {
        'alert_id': alert_id,
        'resolved': True,
        'resolved_at': alert.resolved_at.isoformat(),
        'note': resolution_note
    }
