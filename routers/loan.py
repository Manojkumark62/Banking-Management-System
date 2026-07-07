from fastapi import APIRouter, Depends, Request
from sqlalchemy.orm import Session

from database import get_db
from services.loan import LoanService

from dependencies.authentication import get_current_active_user
from dependencies.roles import require_permissions

from schemas.loan_schema.loan_type import LoanTypeCreate
from schemas.loan_schema.loan_application import LoanApplicationCreate

router = APIRouter(
    prefix="/loans",
    tags=["Loans"],
    dependencies=[Depends(get_current_active_user)]
)

@router.post("/types")
def create_loan_type(
    request: Request,
    loan_type: LoanTypeCreate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_active_user)
):
    return LoanService(db).create_loan_type(request, loan_type)


@router.post("/apply")
def apply_loan(
    request: Request,
    loan: LoanApplicationCreate,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_active_user)
):
    return LoanService(db).apply_loan(request, loan)

@router.post("/approve/{application_id}")
def approve_loan(
    application_id: int,
    request: Request,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_active_user)
):
    return LoanService(db).approve_loan(request, application_id)


@router.post("/reject/{application_id}")
def reject_loan(
    application_id: int,
    request: Request,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_active_user)
):
    return LoanService(db).reject_loan(request, application_id)


@router.get("/{loan_id}")
def get_loan_details(
    loan_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_active_user)
):
    return LoanService(db).get_loan_details(loan_id)

@router.get("/schedule/{loan_id}")
def repayment_schedule(
    loan_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_active_user)
):
    return LoanService(db).repayment_schedule(loan_id)


@router.post("/payment/{loan_id}")
def make_payment(
    loan_id: int,
    request: Request,
    amount: float,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_active_user)
):
    return LoanService(db).make_payment(request, loan_id, amount)