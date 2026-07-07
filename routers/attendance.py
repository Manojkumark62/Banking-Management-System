from fastapi import APIRouter, Depends, Request
from sqlalchemy.orm import Session
from datetime import date

from database import get_db
from services.attendance import AttendanceService

from dependencies.authentication import get_current_active_user
from dependencies.roles import require_permissions

router = APIRouter(
    prefix="/attendance",
    tags=["Attendance"],
    dependencies=[Depends(get_current_active_user)]
)

@router.post("/check-in/{employee_id}")
def check_in(
    employee_id: int,
    request: Request,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_active_user)
):
    return AttendanceService(db).check_in(request, employee_id)


@router.post("/check-out/{employee_id}")
def check_out(
    employee_id: int,
    request: Request,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_active_user)
):
    return AttendanceService(db).check_out(request, employee_id)

@router.get("/daily/{employee_id}")
def daily_attendance(
    employee_id: int,
    target_date: date,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_active_user)
):
    return AttendanceService(db).get_daily_attendance(employee_id, target_date)


@router.get("/monthly/{employee_id}")
def monthly_attendance(
    employee_id: int,
    month: int,
    year: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_active_user)
):
    return AttendanceService(db).get_monthly_attendance(employee_id, month, year)