from fastapi import APIRouter, Depends, Request
from sqlalchemy.orm import Session

from database import get_db
from services.leave import LeaveService
from dependencies.authentication import get_current_active_user
from dependencies.roles import require_permissions
from schemas.employee_schema.employee_leave import EmployeeLeaveCreate


router = APIRouter(
    prefix="/leaves",
    tags=["Leaves"],
    dependencies=[Depends(get_current_active_user)]
)

@router.post("/apply")
def apply_leave(
    request: Request,
    leave: EmployeeLeaveCreate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_active_user)
):
    return LeaveService(db).apply_leave(request, leave)


@router.get("/{employee_id}")
def get_leaves(
    employee_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_active_user)
):
    return LeaveService(db).get_leaves(employee_id)

@router.post("/approve/{leave_id}")
def approve_leave(
    leave_id: int,
    request: Request,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_active_user)
):
    return LeaveService(db).approve_leave(request, leave_id)


@router.post("/reject/{leave_id}")
def reject_leave(
    leave_id: int,
    request: Request,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_active_user)
):
    return LeaveService(db).reject_leave(request, leave_id)