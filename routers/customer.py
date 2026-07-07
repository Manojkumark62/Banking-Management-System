from fastapi import APIRouter, Depends, Query, Request
from sqlalchemy.orm import Session

from database import get_db

from services.customer_service import CustomerService
from schemas.customers_schema.customer import CustomerCreate, CustomerUpdate
from schemas.customers_schema.customer_kyc import CustomerKycCreate
from schemas.customers_schema.customer_document import CustomerDocumentCreate
from schemas.customers_schema.customer_address import CustomerAddressCreate
from schemas.customers_schema.customer_nominee import CustomerNomineeCreate

from dependencies.authentication import get_current_active_user
from dependencies.roles import require_permissions

router = APIRouter(
    prefix="/customers",
    tags=["Customer"],
    dependencies=[Depends(get_current_active_user)]
)


@router.post("/", status_code=201)
def create_customer(
    request: Request,
    customer: CustomerCreate,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_active_user)
):
    return CustomerService(db).create_customer(request, customer, current_user=current_user)


@router.get("/")
def get_customers(
    db: Session = Depends(get_db),
    current_user=Depends(get_current_active_user),
    search: str | None = Query(default=None),
    status: str | None = Query(default=None),
    kyc_status: str | None = Query(default=None),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=10, ge=1, le=100),
):
    return CustomerService(db).get_customers(search=search, status=status, kyc_status=kyc_status, page=page, page_size=page_size)


@router.get("/{customer_id}")
def get_customer_by_id(
    customer_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_active_user)
):
    return CustomerService(db).get_customer_by_id(customer_id)

@router.put("/{customer_id}")
def update_customer(
    customer_id: int,
    request: Request,
    customer: CustomerUpdate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_active_user)
):
    return CustomerService(db).update_customer(request, customer_id, customer)


@router.delete("/{customer_id}")
def delete_customer(
    customer_id: int,
    request: Request,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_active_user)
):
    return CustomerService(db).delete_customer(request, customer_id)


@router.post("/{customer_id}/kyc")
def customer_kyc(
    customer_id: int,
    request: Request,
    kyc: CustomerKycCreate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_active_user)
):
    return CustomerService(db).customer_kyc(request, customer_id, kyc)


@router.post("/{customer_id}/documents")
def upload_document(
    customer_id: int,
    request: Request,
    document: CustomerDocumentCreate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_active_user)
):
    return CustomerService(db).upload_document(request, customer_id, document, current_user=current_user)


@router.post("/{customer_id}/addresses")
def add_address(
    customer_id: int,
    request: Request,
    address: CustomerAddressCreate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_active_user)
):
    return CustomerService(db).add_address(request, customer_id, address)


@router.post("/{customer_id}/nominees")
def add_nominee(
    customer_id: int,
    request: Request,
    nominee: CustomerNomineeCreate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_active_user)
):
    return CustomerService(db).add_nominee(request, customer_id, nominee)