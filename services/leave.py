from fastapi import HTTPException, Request
from sqlalchemy.orm import Session
from datetime import date

from models.Employee_Management.employee import Employee
from models.Employee_Management.employee_leave import EmployeeLeave

from schemas.employee_schema.employee_leave import EmployeeLeaveCreate

from dependencies.audit_log import create_audit_log


class LeaveService:

    def __init__(self, db: Session):
        self.db = db


    def apply_leave(self, request: Request, leave: EmployeeLeaveCreate):

        employee = self.db.query(Employee).filter(Employee.id == leave.employee_id).first()

        if not employee:
            raise HTTPException(status_code=404, detail="Employee not found")

        new_leave = EmployeeLeave(
            employee_id=leave.employee_id,
            leave_type=leave.leave_type,
            from_date=leave.from_date,
            to_date=leave.to_date,
            total_days=leave.total_days,
            reason=leave.reason,
            status="PENDING"
        )

        self.db.add(new_leave)
        self.db.commit()
        self.db.refresh(new_leave)

        create_audit_log(
            db=self.db,
            request=request,
            user_id=None,
            module="LEAVE",
            action="APPLY",
            table_name="employee_leaves",
            record_id=new_leave.id,
            old_values=None,
            new_values=str(new_leave.__dict__),
            status="SUCCESS"
        )

        return {
            "success": True,
            "message": "Leave applied successfully",
            "data": new_leave
        }


    def get_leaves(self, employee_id: int):

        leaves = self.db.query(EmployeeLeave).filter(
            EmployeeLeave.employee_id == employee_id
        ).all()

        return {
            "success": True,
            "count": len(leaves),
            "data": leaves
        }

    def approve_leave(self, request: Request, leave_id: int):

        leave = self.db.query(EmployeeLeave).filter(EmployeeLeave.id == leave_id).first()

        if not leave:
            raise HTTPException(status_code=404, detail="Leave not found")

        leave.status = "APPROVED"

        self.db.commit()

        create_audit_log(
            db=self.db,
            request=request,
            user_id=None,
            module="LEAVE",
            action="APPROVE",
            table_name="employee_leaves",
            record_id=leave.id,
            old_values=None,
            new_values="APPROVED",
            status="SUCCESS"
        )

        return {"success": True, "message": "Leave approved"}


    def reject_leave(self, request: Request, leave_id: int):

        leave = self.db.query(EmployeeLeave).filter(EmployeeLeave.id == leave_id).first()

        if not leave:
            raise HTTPException(status_code=404, detail="Leave not found")

        leave.status = "REJECTED"

        self.db.commit()

        create_audit_log(
            db=self.db,
            request=request,
            user_id=None,
            module="LEAVE",
            action="REJECT",
            table_name="employee_leaves",
            record_id=leave.id,
            old_values=None,
            new_values="REJECTED",
            status="SUCCESS"
        )

        return {"success": True, "message": "Leave rejected"}