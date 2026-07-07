from fastapi import HTTPException, Request, status
from sqlalchemy.orm import Session
from datetime import date, timedelta

from models.Loan_Management.loan import Loan
from models.Loan_Management.loan_type import LoanType
from models.Loan_Management.loan_application import LoanApplication
from models.Customers_Management.customer import Customer
from models.Loan_Management.loan_repayment_schedules import LoanRepaymentSchedule
from models.Loan_Management.loan_payment import LoanPayment
from utils.common import generate_reference, generate_loan_number

from schemas.loan_schema.loan_type import LoanTypeCreate
from schemas.loan_schema.loan_application import LoanApplicationCreate

from dependencies.audit_log import create_audit_log


class LoanService:

    def __init__(self, db: Session):
        self.db = db


    def create_loan_type(self, request: Request, loan_type: LoanTypeCreate):

        existing = self.db.query(LoanType).filter(LoanType.loan_name == loan_type.loan_name).first()

        if existing:
            raise HTTPException(status_code=400, detail="Loan type already exists")

        new_type = LoanType(
            loan_name=loan_type.loan_name,
            description=loan_type.description,
            interest_rate=loan_type.interest_rate,
            minimum_amount=loan_type.minimum_amount,
            maximum_amount=loan_type.maximum_amount,
            minimum_tenure=loan_type.minimum_tenure,
            maximum_tenure=loan_type.maximum_tenure,
            processing_fee=loan_type.processing_fee,
            status="ACTIVE"
        )

        self.db.add(new_type)
        self.db.commit()
        self.db.refresh(new_type)

        create_audit_log(
            db=self.db,
            request=request,
            user_id=None,
            module="LOAN",
            action="CREATE_LOAN_TYPE",
            table_name="loan_types",
            record_id=new_type.id,
            old_values=None,
            new_values=str(new_type.__dict__),
            status="SUCCESS"
        )

        return {
            "success": True,
            "message": "Loan type created successfully",
            "data": new_type
        }


    def apply_loan(self, request: Request, loan: LoanApplicationCreate):

        customer = self.db.query(Customer).filter(Customer.id == loan.customer_id).first()

        if not customer:
            raise HTTPException(status_code=404, detail="Customer not found")

        loan_type = self.db.query(LoanType).filter(LoanType.id == loan.loan_type_id).first()

        if not loan_type:
            raise HTTPException(status_code=404, detail="Loan type not found")

        new_loan = LoanApplication(
            application_number=generate_reference("LOANAPP"),
            customer_id=loan.customer_id,
            loan_type_id=loan.loan_type_id,
            requested_amount=loan.requested_amount,
            requested_tenure=loan.requested_tenure,
            annual_income=loan.annual_income,
            purpose=loan.purpose,
            status="PENDING",
            applied_date=date.today()
        )

        self.db.add(new_loan)
        self.db.commit()
        self.db.refresh(new_loan)

        create_audit_log(
            db=self.db,
            request=request,
            user_id=customer.user_id,
            module="LOAN",
            action="APPLY",
            table_name="loan_applications",
            record_id=new_loan.id,
            old_values=None,
            new_values=str(new_loan.__dict__),
            status="SUCCESS"
        )

        return {
            "success": True,
            "message": "Loan application submitted",
            "data": new_loan
        }



    def approve_loan(self, request: Request, application_id: int):

        application = self.db.query(LoanApplication).filter(LoanApplication.id == application_id).first()

        if not application:
            raise HTTPException(status_code=404, detail="Loan application not found")

        if application.status != "PENDING":
            raise HTTPException(status_code=400, detail="Loan application is not pending approval")

        application.status = "APPROVED"
        application.approved_date = date.today()

        loan_type = self.db.query(LoanType).filter(LoanType.id == application.loan_type_id).first()
        interest_rate = loan_type.interest_rate if loan_type else 0.0
        sanctioned_amount = application.requested_amount
        tenure_months = application.requested_tenure
        total_interest = sanctioned_amount * interest_rate / 100 * tenure_months / 12
        emi_amount = (sanctioned_amount + total_interest) / tenure_months if tenure_months > 0 else sanctioned_amount
        disbursement_date = date.today()
        maturity_date = disbursement_date + timedelta(days=tenure_months * 30)

        loan = Loan(
            loan_number=generate_loan_number(),
            application_id=application.id,
            sanctioned_amount=sanctioned_amount,
            interest_rate=interest_rate,
            tenure_months=tenure_months,
            emi_amount=emi_amount,
            outstanding_amount=sanctioned_amount,
            disbursement_date=disbursement_date,
            maturity_date=maturity_date,
            status="ACTIVE"
        )

        self.db.add(loan)
        self.db.commit()
        self.db.refresh(loan)

        create_audit_log(
            db=self.db,
            request=request,
            user_id=None,
            module="LOAN",
            action="APPROVE",
            table_name="loans",
            record_id=loan.id,
            old_values=None,
            new_values=str(loan.__dict__),
            status="SUCCESS"
        )

        return {
            "success": True,
            "message": "Loan approved",
            "data": loan
        }


    def reject_loan(self, request: Request, application_id: int):

        application = self.db.query(LoanApplication).filter(LoanApplication.id == application_id).first()

        if not application:
            raise HTTPException(status_code=404, detail="Loan application not found")

        application.status = "REJECTED"
        self.db.commit()

        create_audit_log(
            db=self.db,
            request=request,
            user_id=None,
            module="LOAN",
            action="REJECT",
            table_name="loan_applications",
            record_id=application.id,
            old_values=None,
            new_values="REJECTED",
            status="SUCCESS"
        )

        return {
            "success": True,
            "message": "Loan rejected"
        }


    def get_loan_details(self, loan_id: int):

        loan = self.db.query(Loan).filter(Loan.id == loan_id).first()

        if not loan:
            raise HTTPException(status_code=404, detail="Loan not found")

        return {
            "success": True,
            "data": loan
        }


    def repayment_schedule(self, loan_id: int):

        schedule = self.db.query(LoanRepaymentSchedule).filter(
            LoanRepaymentSchedule.loan_id == loan_id
        ).all()

        return {
            "success": True,
            "count": len(schedule),
            "data": schedule
        }


    def make_payment(self, request: Request, loan_id: int, amount: float):

        loan = self.db.query(Loan).filter(Loan.id == loan_id).first()

        if not loan:
            raise HTTPException(status_code=404, detail="Loan not found")

        installment_number = self.db.query(LoanPayment).filter(LoanPayment.loan_id == loan_id).count() + 1

        payment = LoanPayment(
            loan_id=loan_id,
            payment_reference=generate_reference("PAY"),
            installment_number=installment_number,
            amount=amount,
            payment_mode="ONLINE",
            remarks="Loan payment received"
        )

        self.db.add(payment)
        self.db.commit()
        self.db.refresh(payment)

        create_audit_log(
            db=self.db,
            request=request,
            user_id=None,
            module="LOAN",
            action="PAYMENT",
            table_name="loan_payments",
            record_id=payment.id,
            old_values=None,
            new_values=str(payment.__dict__),
            status="SUCCESS"
        )

        return {
            "success": True,
            "message": "Payment successful",
            "data": payment
        }