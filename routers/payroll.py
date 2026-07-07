from fastapi import APIRouter, Depends, Request
from sqlalchemy.orm import Session

from database import get_db
from services.payroll import PayrollService

from dependencies.authentication import get_current_active_user
from dependencies.roles import require_permissions

from schemas.employee_schema.payroll import PayrollCreate


router = APIRouter(
    prefix="/payrolls",
    tags=["Payroll"],
    dependencies=[Depends(get_current_active_user)]
)

@router.post("/generate")
def generate_payroll(
    request: Request,
    payroll: PayrollCreate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_active_user)
):
    return PayrollService(db).generate_payroll(request, payroll)


@router.get("/{employee_id}")
def get_payrolls(
    employee_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_active_user)
):
    return PayrollService(db).get_payrolls(employee_id)

@router.get("/detail/{payroll_id}")
def get_payroll(
    payroll_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_active_user)
):
    return PayrollService(db).get_payroll(payroll_id)


@router.post("/mark-paid/{payroll_id}")
def mark_paid(
    payroll_id: int,
    request: Request,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_active_user)
):
    return PayrollService(db).mark_paid(request, payroll_id)

