from fastapi import HTTPException, Request
from sqlalchemy.orm import Session
from datetime import datetime, date

from models.Employee_Management.employee import Employee
from models.Employee_Management.employee_attendance import EmployeeAttendance

from dependencies.audit_log import create_audit_log


class AttendanceService:

    def __init__(self, db: Session):
        self.db = db


    def check_in(self, request: Request, employee_id: int):

        employee = self.db.query(Employee).filter(Employee.id == employee_id).first()

        if not employee:
            raise HTTPException(status_code=404, detail="Employee not found")

        today = date.today()

        existing = self.db.query(EmployeeAttendance).filter(
            EmployeeAttendance.employee_id == employee_id,
            EmployeeAttendance.attendance_date == today
        ).first()

        if existing:
            raise HTTPException(status_code=400, detail="Already checked in today")

        attendance = EmployeeAttendance(
            employee_id=employee_id,
            attendance_date=today,
            check_in=datetime.now(),
            status="PRESENT"
        )

        self.db.add(attendance)
        self.db.commit()
        self.db.refresh(attendance)

        create_audit_log(
            db=self.db,
            request=request,
            user_id=None,
            module="ATTENDANCE",
            action="CHECK_IN",
            table_name="employee_attendance",
            record_id=attendance.id,
            old_values=None,
            new_values=str(attendance.__dict__),
            status="SUCCESS"
        )

        return {
            "success": True,
            "message": "Check-in successful",
            "data": attendance
        }


    def check_out(self, request: Request, employee_id: int):

        today = date.today()

        attendance = self.db.query(EmployeeAttendance).filter(
            EmployeeAttendance.employee_id == employee_id,
            EmployeeAttendance.attendance_date == today
        ).first()

        if not attendance:
            raise HTTPException(status_code=404, detail="Check-in not found")

        if attendance.check_out:
            raise HTTPException(status_code=400, detail="Already checked out")

        attendance.check_out = datetime.now()

        self.db.commit()
        self.db.refresh(attendance)

        create_audit_log(
            db=self.db,
            request=request,
            user_id=None,
            module="ATTENDANCE",
            action="CHECK_OUT",
            table_name="employee_attendance",
            record_id=attendance.id,
            old_values=None,
            new_values=str(attendance.__dict__),
            status="SUCCESS"
        )

        return {
            "success": True,
            "message": "Check-out successful",
            "data": attendance
        }

    def get_daily_attendance(self, employee_id: int, target_date: date):

        attendance = self.db.query(EmployeeAttendance).filter(
            EmployeeAttendance.employee_id == employee_id,
            EmployeeAttendance.attendance_date == target_date
        ).first()

        if not attendance:
            return {
                "success": True,
                "message": "No attendance found",
                "data": None
            }

        return {
            "success": True,
            "data": attendance
        }


    def get_monthly_attendance(self, employee_id: int, month: int, year: int):

        records = self.db.query(EmployeeAttendance).filter(
            EmployeeAttendance.employee_id == employee_id
        ).all()

        filtered = [
            r for r in records
            if r.attendance_date.month == month and r.attendance_date.year == year
        ]

        return {
            "success": True,
            "count": len(filtered),
            "data": filtered
        }