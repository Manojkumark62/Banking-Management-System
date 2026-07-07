from fastapi import HTTPException, Request
from sqlalchemy.orm import Session
from datetime import date

from models.Employee_Management.employee import Employee
from models.Employee_Management.payroll import Payroll

from schemas.employee_schema.payroll import PayrollCreate

from dependencies.audit_log import create_audit_log


class PayrollService:

    def __init__(self, db: Session):
        self.db = db


    def generate_payroll(self, request: Request, payroll: PayrollCreate):

        employee = self.db.query(Employee).filter(Employee.id == payroll.employee_id).first()

        if not employee:
            raise HTTPException(status_code=404, detail="Employee not found")

        net_salary = payroll.basic_salary + payroll.allowances - payroll.deductions

        new_payroll = Payroll(
            employee_id=payroll.employee_id,
            payroll_month=payroll.payroll_month,
            payroll_year=payroll.payroll_year,
            basic_salary=payroll.basic_salary,
            allowances=payroll.allowances,
            deductions=payroll.deductions,
            net_salary=net_salary,
            status="PROCESSED"
        )

        self.db.add(new_payroll)
        self.db.commit()
        self.db.refresh(new_payroll)

        create_audit_log(
            db=self.db,
            request=request,
            user_id=None,
            module="PAYROLL",
            action="GENERATE",
            table_name="payrolls",
            record_id=new_payroll.id,
            old_values=None,
            new_values=str(new_payroll.__dict__),
            status="SUCCESS"
        )

        return {
            "success": True,
            "message": "Payroll generated successfully",
            "data": new_payroll
        }


    def get_payrolls(self, employee_id: int):

        payrolls = self.db.query(Payroll).filter(
            Payroll.employee_id == employee_id
        ).all()

        return {
            "success": True,
            "count": len(payrolls),
            "data": payrolls
        }

    def get_payroll(self, payroll_id: int):

        payroll = self.db.query(Payroll).filter(Payroll.id == payroll_id).first()

        if not payroll:
            raise HTTPException(status_code=404, detail="Payroll not found")

        return {
            "success": True,
            "data": payroll
        }


    def mark_paid(self, request: Request, payroll_id: int):

        payroll = self.db.query(Payroll).filter(Payroll.id == payroll_id).first()

        if not payroll:
            raise HTTPException(status_code=404, detail="Payroll not found")

        payroll.status = "PAID"

        self.db.commit()

        create_audit_log(
            db=self.db,
            request=request,
            user_id=None,
            module="PAYROLL",
            action="MARK_PAID",
            table_name="payrolls",
            record_id=payroll.id,
            old_values=None,
            new_values="PAID",
            status="SUCCESS"
        )

        return {
            "success": True,
            "message": "Payroll marked as paid"
        }