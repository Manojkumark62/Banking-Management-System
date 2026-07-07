from fastapi import APIRouter, Depends, Request
from sqlalchemy.orm import Session

from database import get_db
from services.transaction import TransactionService

from dependencies.authentication import get_current_active_user
from dependencies.roles import require_permissions

router = APIRouter(
    prefix="/transactions",
    tags=["Transactions"],
    dependencies=[Depends(get_current_active_user)]
)

@router.post("/deposit")
def deposit(
    request: Request,
    account_id: str,
    amount: float,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_active_user)
):
    return TransactionService(db).deposit(request, account_id, amount)


@router.post("/withdraw")
def withdraw(
    request: Request,
    account_id: str,
    amount: float,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_active_user)
):
    return TransactionService(db).withdraw(request, account_id, amount)


@router.post("/transfer")
def transfer(
    request: Request,
    from_account_id: str,
    to_account_id: str,
    amount: float,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_active_user)
):
    return TransactionService(db).transfer(
        request,
        from_account_id,
        to_account_id,
        amount
    )


@router.get("/history/{account_id}")
def transaction_history(
    account_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_active_user)
):
    return TransactionService(db).transaction_history(account_id)