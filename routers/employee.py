from fastapi import APIRouter, Depends, Request
from sqlalchemy.orm import Session

from database import get_db
from services.employee import EmployeeService
from dependencies.authentication import get_current_active_user
from dependencies.roles import require_permissions

from schemas.employee_schema.employee import EmployeeCreate, EmployeeUpdate


router = APIRouter(
    prefix="/employees",
    tags=["Employees"],
    dependencies=[Depends(get_current_active_user)]
)

@router.post("/")
def create_employee(
    request: Request,
    employee: EmployeeCreate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_active_user)
):
    return EmployeeService(db).create_employee(request, employee)


@router.get("/")
def get_employees(
    db: Session = Depends(get_db),
    current_user=Depends(get_current_active_user)
):
    return EmployeeService(db).get_employees()


@router.get("/{employee_id}")
def get_employee(
    employee_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_active_user)
):
    return EmployeeService(db).get_employee(employee_id)

@router.put("/{employee_id}")
def update_employee(
    employee_id: int,
    request: Request,
    employee: EmployeeUpdate,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_active_user)
):
    return EmployeeService(db).update_employee(request, employee_id, employee)


@router.delete("/{employee_id}")
def delete_employee(
    employee_id: int,
    request: Request,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_active_user)
):
    return EmployeeService(db).delete_employee(request, employee_id)