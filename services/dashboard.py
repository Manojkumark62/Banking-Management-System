from sqlalchemy import func
from sqlalchemy.orm import Session

from models.Customers_Management.customer import Customer
from models.Account_Management.account import Account
from models.Transactions_Management.transactions import Transaction
from models.Loan_Management.loan import Loan
from models.Employee_Management.employee import Employee


class DashboardService:

    def __init__(self, db: Session):
        self.db = db


    def admin_dashboard(self):

        total_customers = self.db.query(Customer).count()

        total_accounts = self.db.query(Account).count()

        active_accounts = self.db.query(Account).filter(
            Account.status == "ACTIVE"
        ).count()

        total_transactions = self.db.query(Transaction).count()

        total_loans = self.db.query(Loan).count()

        active_loans = self.db.query(Loan).filter(
            Loan.status == "ACTIVE"
        ).count()

        total_employees = self.db.query(Employee).count()

        return {
            "success": True,
            "data": {
                "customers": total_customers,
                "accounts": total_accounts,
                "active_accounts": active_accounts,
                "transactions": total_transactions,
                "loans": total_loans,
                "active_loans": active_loans,
                "employees": total_employees
            }
        }

    def customer_dashboard(self, customer_id: int):
            customers = self.db.query(Customer).filter(Customer.id == customer_id).first()

            if not customers:
                return {"success": False,"message": "Customer not found"}

            accounts = self.db.query(Account).filter(Account.customer_id == customer_id).all()

            total_balance = sum(account.balance for account in accounts)

            transaction_count = (
            self.db.query(Transaction).join(Account, Transaction.account_id == Account.id)
            .filter(Account.customer_id == customer_id).count())

            loan_count = (self.db.query(Loan).join(Loan.loan_application,).filter_by(customer_id=customer_id).count())

            return {"success": True,
            "data": {
            "customer": customers,
            "accounts": len(accounts),
            "total_balance": total_balance,
            "transactions": transaction_count,
            "loans": loan_count
        }}

    def revenue_report(self):

        total_loan_amount = self.db.query(
            func.coalesce(func.sum(Loan.sanctioned_amount), 0)
        ).scalar()

        total_transactions = self.db.query(
            func.coalesce(func.sum(Transaction.amount), 0)
        ).scalar()

        return {
            "success": True,
            "data": {
                "loan_amount": float(total_loan_amount),
                "transaction_amount": float(total_transactions)
            }
        }

    def transaction_report(self):

        total_transactions = self.db.query(Transaction).count()

        deposit_count = self.db.query(Transaction).filter(
            Transaction.transaction_type == "DEPOSIT"
        ).count()

        withdrawal_count = self.db.query(Transaction).filter(
            Transaction.transaction_type == "WITHDRAW"
        ).count()

        transfer_count = self.db.query(Transaction).filter(
            Transaction.transaction_type == "TRANSFER"
        ).count()

        return {
            "success": True,
            "data": {
                "total_transactions": total_transactions,
                "deposits": deposit_count,
                "withdrawals": withdrawal_count,
                "transfers": transfer_count
            }
        }

    def loan_report(self):

        total_loans = self.db.query(Loan).count()

        active_loans = self.db.query(Loan).filter(
            Loan.status == "ACTIVE"
        ).count()

        closed_loans = self.db.query(Loan).filter(
            Loan.status == "CLOSED"
        ).count()

        pending_loans = self.db.query(Loan).filter(
            Loan.status == "PENDING"
        ).count()

        return {
            "success": True,
            "data": {
                "total_loans": total_loans,
                "active_loans": active_loans,
                "closed_loans": closed_loans,
                "pending_loans": pending_loans
            }
        }