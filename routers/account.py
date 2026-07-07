from fastapi import APIRouter, Depends, Request
from sqlalchemy.orm import Session

from database import get_db
from services.account import AccountService

from dependencies.authentication import get_current_active_user
from dependencies.roles import require_permissions
from schemas.Accounts_schema.account import AccountCreate, AccountUpdate

router = APIRouter(
    prefix="/accounts",
    tags=["Account"],
    dependencies=[Depends(get_current_active_user)]
)


@router.post("/")
def create_account(
    request: Request,
    account: AccountCreate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_active_user)
):
    return AccountService(db).create_account(request, account)


@router.get("/")
def get_accounts(
    db: Session = Depends(get_db),
    current_user=Depends(get_current_active_user)
):
    return AccountService(db).get_accounts()


@router.get("/{account_id}")
def get_account(
    account_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_active_user)
):
    return AccountService(db).get_account(account_id)


@router.put("/{account_id}")
def update_account(
    account_id: int,
    request: Request,
    account: AccountUpdate,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_active_user)
):
    return AccountService(db).update_account(request, account_id, account)


@router.delete("/{account_id}/close")
def close_account(
    account_id: int,
    request: Request,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_active_user)
):
    return AccountService(db).close_account(request, account_id)


@router.post("/{account_id}/fd")
def create_fd(
    account_id: int,
    request: Request,
    amount: float,
    tenure_months: int,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_active_user)
):
    return AccountService(db).create_fd(request, account_id, amount, tenure_months)


@router.post("/{account_id}/rd")
def create_rd(
    account_id: int,
    request: Request,
    amount: float,
    tenure_months: int,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_active_user)
):
    return AccountService(db).create_rd(request, account_id, amount, tenure_months)


@router.post("/{account_id}/joint-holder/{customer_id}")
def add_joint_holder(
    account_id: int,
    customer_id: int,
    request: Request,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_active_user)
):
    return AccountService(db).add_joint_holder(request, account_id, customer_id)
