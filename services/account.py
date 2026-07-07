from fastapi import HTTPException, Request, status
from sqlalchemy.orm import Session
from datetime import date, timedelta

from models.Account_Management.account import Account
from models.Account_Management.account_type import AccountType
from models.Account_Management.fixed_deposit import FixedDeposit
from models.Account_Management.recurring_deposit import RecurringDeposit
from models.Account_Management.joint_account_holder import JointAccountHolder
from models.Customers_Management.customer import Customer

from schemas.Accounts_schema.account import AccountCreate, AccountUpdate

from dependencies.audit_log import create_audit_log
from utils.common import generate_account_number, generate_reference


class AccountService:

    def __init__(self, db: Session):
        self.db = db

    def create_account(self, request: Request, account: AccountCreate):

        customers = self.db.query(Customer).filter(Customer.id == account.customer_id).first()

        if not customers:
            raise HTTPException(status_code=404, detail="Customer not found")

        accounts_type = self.db.query(AccountType).filter(AccountType.id == account.account_type_id).first()

        if not accounts_type:
            raise HTTPException(status_code=404, detail="Account type not found")

        acct_number = generate_account_number()

        new_account = Account(
            customer_id=account.customer_id,
            account_type_id=account.account_type_id,
            branch_id=account.branch_id,
            account_number=acct_number,
            balance=account.opening_balance,
            available_balance=account.opening_balance,
            minimum_balance=account.minimum_balance,
            status="ACTIVE",
            opened_date=date.today(),
        )

        self.db.add(new_account)
        self.db.commit()
        self.db.refresh(new_account)

        create_audit_log(
            db=self.db,
            request=request,
            user_id=customers.user_id,
            module="ACCOUNT",
            action="CREATE",
            table_name="accounts",
            record_id=new_account.id,
            old_values=None,
            new_values=str(new_account.__dict__),
            status="SUCCESS"
        )

        return {
            "success": True,
            "message": "Account created successfully",
            "data": new_account
        }


    def get_accounts(self):

        accounts = self.db.query(Account).all()

        return {
            "success": True,
            "count": len(accounts),
            "data": accounts
        }

    def get_account(self, account_id: int):

        accounts = self.db.query(Account).filter(Account.id == account_id).first()

        if not accounts:
            raise HTTPException(status_code=404, detail="Account not found")

        return {
            "success": True,
            "data": accounts
        }


    def update_account(self, request: Request, account_id: int, account: AccountUpdate):

        existing = self.db.query(Account).filter(Account.id == account_id).first()

        if not existing:
            raise HTTPException(status_code=404, detail="Account not found")

        old_values = str(existing.__dict__)

        if account.balance is not None:
            existing.balance = account.balance

        if account.status is not None:
            existing.status = account.status

        self.db.commit()
        self.db.refresh(existing)

        create_audit_log(
            db=self.db,
            request=request,
            user_id=None,
            module="ACCOUNT",
            action="UPDATE",
            table_name="accounts",
            record_id=existing.id,
            old_values=old_values,
            new_values=str(existing.__dict__),
            status="SUCCESS"
        )

        return {
            "success": True,
            "message": "Account updated successfully",
            "data": existing
        }


    def close_account(self, request: Request, account_id: int):

        accounts = self.db.query(Account).filter(Account.id == account_id).first()

        if not accounts:
            raise HTTPException(status_code=404, detail="Account not found")

        accounts.status = "CLOSED"

        self.db.commit()

        create_audit_log(
            db=self.db,
            request=request,
            user_id=None,
            module="ACCOUNT",
            action="CLOSE",
            table_name="accounts",
            record_id=accounts.id,
            old_values=str(accounts.__dict__),
            new_values="CLOSED",
            status="SUCCESS"
        )

        return {
            "success": True,
            "message": "Account closed successfully"
        }

    def create_fd(self, request: Request, account_id: int, amount: float, tenure_months: int):

        accounts = self.db.query(Account).filter(Account.id == account_id).first()

        if not accounts:
            raise HTTPException(status_code=404, detail="Account not found")

        start_date = date.today()
        maturity_date = start_date + timedelta(days=tenure_months * 30)

        fd = FixedDeposit(
            account_id=account_id,
            fd_number=generate_reference("FD"),
            deposit_amount=amount,
            interest_rate=accounts.account_type.interest_rate if accounts.account_type else 0,
            tenure_months=tenure_months,
            maturity_amount=amount * (1 + (accounts.account_type.interest_rate or 0) / 100 * tenure_months / 12),
            start_date=start_date,
            maturity_date=maturity_date,
            status="ACTIVE"
        )

        self.db.add(fd)
        self.db.commit()
        self.db.refresh(fd)

        create_audit_log(
            db=self.db,
            request=request,
            user_id=None,
            module="ACCOUNT",
            action="CREATE_FD",
            table_name="fixed_deposits",
            record_id=fd.id,
            old_values=None,
            new_values=str(fd.__dict__),
            status="SUCCESS"
        )

        return {
            "success": True,
            "message": "Fixed Deposit created successfully",
            "data": fd
        }


    def create_rd(self, request: Request, account_id: int, amount: float, tenure_months: int):

        accounts = self.db.query(Account).filter(Account.id == account_id).first()

        if not accounts:
            raise HTTPException(status_code=404, detail="Account not found")

        start_date = date.today()
        maturity_date = start_date + timedelta(days=tenure_months * 30)
        monthly_amount = amount
        interest_rate = accounts.account_type.interest_rate if accounts.account_type else 0
        maturity_amount = monthly_amount * tenure_months * (1 + interest_rate / 100 * tenure_months / 12)

        rd = RecurringDeposit(
            account_id=account_id,
            rd_number=generate_reference("RD"),
            monthly_amount=monthly_amount,
            interest_rate=interest_rate,
            tenure_months=tenure_months,
            maturity_amount=maturity_amount,
            start_date=start_date,
            maturity_date=maturity_date,
            status="ACTIVE"
        )

        self.db.add(rd)
        self.db.commit()
        self.db.refresh(rd)

        create_audit_log(
            db=self.db,
            request=request,
            user_id=None,
            module="ACCOUNT",
            action="CREATE_RD",
            table_name="recurring_deposits",
            record_id=rd.id,
            old_values=None,
            new_values=str(rd.__dict__),
            status="SUCCESS"
        )

        return {
            "success": True,
            "message": "Recurring Deposit created successfully",
            "data": rd
        }


    def add_joint_holder(self, request: Request, account_id: int, customer_id: int):

        accounts = self.db.query(Account).filter(Account.id == account_id).first()

        if not accounts:
            raise HTTPException(status_code=404, detail="Account not found")

        joint = JointAccountHolder(
            account_id=account_id,
            customer_id=customer_id
        )

        self.db.add(joint)
        self.db.commit()
        self.db.refresh(joint)

        create_audit_log(
            db=self.db,
            request=request,
            user_id=None,
            module="ACCOUNT",
            action="ADD_JOINT_HOLDER",
            table_name="joint_account_holders",
            record_id=joint.id,
            old_values=None,
            new_values=str(joint.__dict__),
            status="SUCCESS"
        )

        return {
            "success": True,
            "message": "Joint account holder added successfully",
            "data": joint
        }