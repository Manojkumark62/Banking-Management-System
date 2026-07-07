from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from database import get_db
from services.dashboard import DashboardService

from dependencies.authentication import get_current_active_user
from dependencies.roles import require_permissions


router = APIRouter(
    prefix="/dashboard",
    tags=["Dashboard"],
    dependencies=[Depends(get_current_active_user)]
)

@router.get("/admin")
def admin_dashboard(
    db: Session = Depends(get_db),
    current_user=Depends(get_current_active_user)
):
    return DashboardService(db).admin_dashboard()

@router.get("/customer/{customer_id}")
def customer_dashboard(
    customer_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_active_user)
):
    return DashboardService(db).customer_dashboard(customer_id)

@router.get("/reports/revenue")
def revenue_report(
    db: Session = Depends(get_db),
    current_user=Depends(get_current_active_user)
):
    return DashboardService(db).revenue_report()

@router.get("/reports/transactions")
def transaction_report(
    db: Session = Depends(get_db),
    current_user=Depends(get_current_active_user)
):
    return DashboardService(db).transaction_report()

@router.get("/reports/loans")
def loan_report(
    db: Session = Depends(get_db),
    current_user=Depends(get_current_active_user)
):
    return DashboardService(db).loan_report()