from fastapi import HTTPException
from sqlalchemy.orm import Session
from datetime import datetime

from models.Account_Management.account_type import AccountType
from schemas.Accounts_schema.account_type import AccountTypeCreate, AccountTypeUpdate


class AccountTypeService:
    def __init__(self, db: Session):
        self.db = db

    def create(self, payload: AccountTypeCreate):
        existing = self.db.query(AccountType).filter(AccountType.account_name == payload.account_name).first()
        if existing:
            raise HTTPException(status_code=400, detail="Account type already exists")

        at = AccountType(
            account_name=payload.account_name,
            minimum_balance=payload.minimum_balance,
            interest_rate=payload.interest_rate,
            withdrawal_limit=payload.withdrawal_limit,
            status="ACTIVE",
        )
        self.db.add(at)
        self.db.commit()
        self.db.refresh(at)
        return at

    def list(self):
        return self.db.query(AccountType).all()

    def get(self, id: int):
        at = self.db.query(AccountType).filter(AccountType.id == id).first()
        if not at:
            raise HTTPException(status_code=404, detail="Account type not found")
        return at

    def update(self, id: int, payload: AccountTypeUpdate):
        at = self.db.query(AccountType).filter(AccountType.id == id).first()
        if not at:
            raise HTTPException(status_code=404, detail="Account type not found")

        if payload.account_name is not None:
            at.account_name = payload.account_name
        if payload.minimum_balance is not None:
            at.minimum_balance = payload.minimum_balance
        if payload.interest_rate is not None:
            at.interest_rate = payload.interest_rate
        if payload.withdrawal_limit is not None:
            at.withdrawal_limit = payload.withdrawal_limit
        if payload.status is not None:
            at.status = payload.status

        at.updated_at = datetime.utcnow()
        self.db.commit()
        self.db.refresh(at)
        return at

    def delete(self, id: int):
        at = self.db.query(AccountType).filter(AccountType.id == id).first()
        if not at:
            raise HTTPException(status_code=404, detail="Account type not found")
        # soft delete
        at.status = "INACTIVE"
        self.db.commit()
        return True
