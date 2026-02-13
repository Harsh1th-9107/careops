from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app.models import User, Workspace, UserRole
from app.schemas import (
    WorkspaceCreate,
    WorkspaceUpdate,
    WorkspaceResponse,
    ResponseBase
)
from app.auth import get_current_user, get_current_owner

router = APIRouter(prefix="/workspaces", tags=["Workspaces"])


@router.post("", response_model=WorkspaceResponse, status_code=status.HTTP_201_CREATED)
async def create_workspace(
    workspace_data: WorkspaceCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create a new workspace (user becomes owner)"""
    # Update user role to owner if not already
    if current_user.role != UserRole.OWNER:
        current_user.role = UserRole.OWNER
    
    # Create workspace
    workspace = Workspace(
        name=workspace_data.name,
        address=workspace_data.address,
        timezone=workspace_data.timezone,
        contact_email=workspace_data.contact_email,
        contact_phone=workspace_data.contact_phone,
        owner_id=current_user.id,
        is_active=False  # Not active until setup is complete
    )
    
    db.add(workspace)
    db.commit()
    db.refresh(workspace)
    
    # Link user to workspace
    current_user.workspace_id = workspace.id
    db.commit()
    
    return WorkspaceResponse.from_orm(workspace)


@router.get("/{workspace_id}", response_model=WorkspaceResponse)
async def get_workspace(
    workspace_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get workspace details"""
    workspace = db.query(Workspace).filter(Workspace.id == workspace_id).first()
    if not workspace:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Workspace not found"
        )
    
    # Check access
    if current_user.workspace_id != workspace_id and workspace.owner_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied"
        )
    
    return WorkspaceResponse.from_orm(workspace)


@router.get("", response_model=List[WorkspaceResponse])
async def list_workspaces(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """List user's workspaces"""
    if current_user.role == UserRole.OWNER:
        workspaces = db.query(Workspace).filter(
            Workspace.owner_id == current_user.id
        ).all()
    else:
        workspaces = db.query(Workspace).filter(
            Workspace.id == current_user.workspace_id
        ).all()
    
    return [WorkspaceResponse.from_orm(w) for w in workspaces]


@router.put("/{workspace_id}", response_model=WorkspaceResponse)
async def update_workspace(
    workspace_id: int,
    workspace_data: WorkspaceUpdate,
    current_user: User = Depends(get_current_owner),
    db: Session = Depends(get_db)
):
    """Update workspace (owner only)"""
    workspace = db.query(Workspace).filter(Workspace.id == workspace_id).first()
    if not workspace:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Workspace not found"
        )
    
    if workspace.owner_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only workspace owner can update"
        )
    
    # Update fields
    update_data = workspace_data.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(workspace, field, value)
    
    db.commit()
    db.refresh(workspace)
    
    return WorkspaceResponse.from_orm(workspace)


@router.post("/{workspace_id}/activate", response_model=ResponseBase)
async def activate_workspace(
    workspace_id: int,
    current_user: User = Depends(get_current_owner),
    db: Session = Depends(get_db)
):
    """Activate workspace after setup is complete"""
    from app.models import Integration, ServiceType
    
    workspace = db.query(Workspace).filter(Workspace.id == workspace_id).first()
    if not workspace:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Workspace not found"
        )
    
    if workspace.owner_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only workspace owner can activate"
        )
    
    # Verify requirements
    # 1. At least one communication channel
    integrations = db.query(Integration).filter(
        Integration.workspace_id == workspace_id,
        Integration.is_active == True
    ).all()
    
    has_communication = any(
        i.integration_type in ["email", "sms"] for i in integrations
    )
    
    if not has_communication:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="At least one communication channel (email or SMS) must be configured"
        )
    
    # 2. At least one service type with availability
    service_types = db.query(ServiceType).filter(
        ServiceType.workspace_id == workspace_id,
        ServiceType.is_active == True
    ).all()
    
    if not service_types:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="At least one service type must be configured"
        )
    
    # Activate workspace
    workspace.is_active = True
    db.commit()
    
    return ResponseBase(
        success=True,
        message="Workspace activated successfully"
    )


@router.delete("/{workspace_id}", response_model=ResponseBase)
async def delete_workspace(
    workspace_id: int,
    current_user: User = Depends(get_current_owner),
    db: Session = Depends(get_db)
):
    """Delete workspace (owner only)"""
    workspace = db.query(Workspace).filter(Workspace.id == workspace_id).first()
    if not workspace:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Workspace not found"
        )
    
    if workspace.owner_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only workspace owner can delete"
        )
    
    db.delete(workspace)
    db.commit()
    
    return ResponseBase(
        success=True,
        message="Workspace deleted successfully"
    )
