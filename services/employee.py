from fastapi import HTTPException, Request, status
from sqlalchemy.orm import Session

from  models.Employee_Management.employee import Employee

from schemas.employee_schema.employee import EmployeeCreate, EmployeeUpdate

from dependencies.audit_log import create_audit_log
from utils.common import generate_reference


class EmployeeService:

    def __init__(self, db: Session):
        self.db = db


    def create_employee(self, request: Request, employee: EmployeeCreate):

        existing = self.db.query(Employee).filter(Employee.email == employee.email).first()

        if existing:
            raise HTTPException(status_code=400, detail="Employee already exists")

        new_emp = Employee(
            user_id=employee.user_id,
            branch_id=employee.branch_id,
            employee_code=generate_reference("EMP"),
            first_name=employee.first_name,
            last_name=employee.last_name,
            email=employee.email,
            mobile=employee.mobile,
            designation=employee.designation,
            department=employee.department,
            joining_date=employee.joining_date,
            salary=employee.salary,
            status="ACTIVE"
        )

        self.db.add(new_emp)
        self.db.commit()
        self.db.refresh(new_emp)

        create_audit_log(
            db=self.db,
            request=request,
            user_id=None,
            module="EMPLOYEE",
            action="CREATE",
            table_name="employees",
            record_id=new_emp.id,
            old_values=None,
            new_values=str(new_emp.__dict__),
            status="SUCCESS"
        )

        return {
            "success": True,
            "message": "Employee created successfully",
            "data": new_emp
        }


    def get_employees(self):

        employees = self.db.query(Employee).all()

        return {
            "success": True,
            "count": len(employees),
            "data": employees
        }

    def get_employee(self, employee_id: int):

        emp = self.db.query(Employee).filter(Employee.id == employee_id).first()

        if not emp:
            raise HTTPException(status_code=404, detail="Employee not found")

        return {
            "success": True,
            "data": emp
        }


    def update_employee(self, request: Request, employee_id: int, employee: EmployeeUpdate):

        emp = self.db.query(Employee).filter(Employee.id == employee_id).first()

        if not emp:
            raise HTTPException(status_code=404, detail="Employee not found")

        old_values = str(emp.__dict__)

        if employee.first_name is not None:
            emp.first_name = employee.first_name

        if employee.last_name is not None:
            emp.last_name = employee.last_name

        if employee.mobile is not None:
            emp.mobile = employee.mobile

        if employee.designation is not None:
            emp.designation = employee.designation

        if employee.department is not None:
            emp.department = employee.department

        if employee.salary is not None:
            emp.salary = employee.salary

        if employee.status is not None:
            emp.status = employee.status

        self.db.commit()
        self.db.refresh(emp)

        create_audit_log(
            db=self.db,
            request=request,
            user_id=None,
            module="EMPLOYEE",
            action="UPDATE",
            table_name="employees",
            record_id=emp.id,
            old_values=old_values,
            new_values=str(emp.__dict__),
            status="SUCCESS"
        )

        return {
            "success": True,
            "message": "Employee updated successfully",
            "data": emp
        }


    def delete_employee(self, request: Request, employee_id: int):

        emp = self.db.query(Employee).filter(Employee.id == employee_id).first()

        if not emp:
            raise HTTPException(status_code=404, detail="Employee not found")

        old_values = str(emp.__dict__)

        self.db.delete(emp)
        self.db.commit()

        create_audit_log(
            db=self.db,
            request=request,
            user_id=None,
            module="EMPLOYEE",
            action="DELETE",
            table_name="employees",
            record_id=employee_id,
            old_values=old_values,
            new_values=None,
            status="SUCCESS"
        )

        return {
            "success": True,
            "message": "Employee deleted successfully"
        }