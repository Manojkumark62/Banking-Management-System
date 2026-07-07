from fastapi import HTTPException, Request, status
from sqlalchemy.orm import Session

from models.Account_Management.account import Account
from models.Transactions_Management.transactions import Transaction

from schemas.transactions_schema.transaction import TransactionCreate

from dependencies.audit_log import create_audit_log
from utils.common import generate_transaction_reference


class TransactionService:

    def __init__(self, db: Session):
        self.db = db

    def _resolve_account(self, account_identifier):
        if account_identifier is None:
            return None

        account = self.db.query(Account).filter(Account.id == account_identifier).first()
        if account:
            return account

        # fallback to account_number when numeric account ids are not found
        account_number = str(account_identifier)
        return self.db.query(Account).filter(Account.account_number == account_number).first()

    def deposit(self, request: Request, account_id: str, amount: float):

        account = self._resolve_account(account_id)

        if not account:
            raise HTTPException(status_code=404, detail="Account not found")

        if amount <= 0:
            raise HTTPException(status_code=400, detail="Invalid deposit amount")

        opening_balance = account.balance
        account.balance += amount
        closing_balance = account.balance

        txn = Transaction(
            transaction_reference=generate_transaction_reference(),
            account_id=account.id,
            transaction_type="DEPOSIT",
            transaction_mode="CASH",
            amount=amount,
            charges=0,
            opening_balance=opening_balance,
            closing_balance=closing_balance,
            status="SUCCESS"
        )

        self.db.add(txn)
        self.db.commit()
        self.db.refresh(txn)

        create_audit_log(
            db=self.db,
            request=request,
            user_id=None,
            module="TRANSACTION",
            action="DEPOSIT",
            table_name="transactions",
            record_id=txn.id,
            old_values=None,
            new_values=str(txn.__dict__),
            status="SUCCESS"
        )

        return {
            "success": True,
            "message": "Deposit successful",
            "data": txn
        }


    def withdraw(self, request: Request, account_id: str, amount: float):

        account = self._resolve_account(account_id)

        if not account:
            raise HTTPException(status_code=404, detail="Account not found")

        if amount <= 0:
            raise HTTPException(status_code=400, detail="Invalid withdrawal amount")

        if account.balance < amount:
            raise HTTPException(status_code=400, detail="Insufficient balance")

        opening_balance = account.balance
        account.balance -= amount
        closing_balance = account.balance

        txn = Transaction(
            transaction_reference=generate_transaction_reference(),
            account_id=account.id,
            transaction_type="WITHDRAW",
            transaction_mode="CASH",
            amount=amount,
            charges=0,
            opening_balance=opening_balance,
            closing_balance=closing_balance,
            status="SUCCESS"
        )

        self.db.add(txn)
        self.db.commit()
        self.db.refresh(txn)

        create_audit_log(
            db=self.db,
            request=request,
            user_id=None,
            module="TRANSACTION",
            action="WITHDRAW",
            table_name="transactions",
            record_id=txn.id,
            old_values=None,
            new_values=str(txn.__dict__),
            status="SUCCESS"
        )

        return {
            "success": True,
            "message": "Withdrawal successful",
            "data": txn
        }

    def transfer(self, request: Request, from_account_id: str, to_account_id: str, amount: float):

        from_acc = self._resolve_account(from_account_id)
        to_acc = self._resolve_account(to_account_id)

        if not from_acc or not to_acc:
            raise HTTPException(status_code=404, detail="Account not found")

        if amount <= 0:
            raise HTTPException(status_code=400, detail="Invalid transfer amount")

        if from_acc.balance < amount:
            raise HTTPException(status_code=400, detail="Insufficient balance")

        opening_balance = from_acc.balance
        from_acc.balance -= amount
        closing_balance = from_acc.balance
        to_acc.balance += amount

        txn = Transaction(
            transaction_reference=generate_transaction_reference(),
            account_id=from_acc.id,
            from_account_id=from_acc.id,
            to_account_id=to_acc.id,
            transaction_type="TRANSFER",
            transaction_mode="ONLINE",
            amount=amount,
            charges=0,
            opening_balance=opening_balance,
            closing_balance=closing_balance,
            remarks=f"Transfer to {to_acc.account_number}",
            status="SUCCESS"
        )

        self.db.add(txn)
        self.db.commit()
        self.db.refresh(txn)

        create_audit_log(
            db=self.db,
            request=request,
            user_id=None,
            module="TRANSACTION",
            action="TRANSFER",
            table_name="transactions",
            record_id=txn.id,
            old_values=None,
            new_values=str(txn.__dict__),
            status="SUCCESS"
        )

        return {
            "success": True,
            "message": "Transfer successful",
            "data": txn
        }


    def transaction_history(self, account_id: int):

        account = self._resolve_account(account_id)
        if not account:
            raise HTTPException(status_code=404, detail="Account not found")
        txns = self.db.query(Transaction).filter(Transaction.account_id == account.id).all()

        return {
            "success": True,
            "count": len(txns),
            "data": txns
        }

    