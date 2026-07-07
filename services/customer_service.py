from fastapi import HTTPException, Request, status
from fastapi.encoders import jsonable_encoder
from sqlalchemy import func, or_
from sqlalchemy.orm import Session

from dependencies.audit_log import create_audit_log
from models.Authentication.user import User
from models.Customers_Management.customer import Customer
from models.Customers_Management.customer_address import CustomerAddress
from models.Customers_Management.customer_documents import CustomerDocument
from models.Customers_Management.customer_kyc import CustomerKyc
from models.Customers_Management.customer_nominee import CustomerNominee
from schemas.customers_schema.customer import CustomerCreate, CustomerUpdate
from schemas.customers_schema.customer_address import CustomerAddressCreate
from schemas.customers_schema.customer_document import CustomerDocumentCreate
from schemas.customers_schema.customer_kyc import CustomerKycCreate
from schemas.customers_schema.customer_nominee import CustomerNomineeCreate
from utils.common import generate_customer_number


class CustomerService:

    def __init__(self, db: Session):
        self.db = db

    def _serialize(self, obj):
        return jsonable_encoder(obj)

    def _validate_required_strings(self, values: dict):
        for field_name, value in values.items():
            if value is None:
                continue
            if isinstance(value, str) and not value.strip():
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"{field_name} cannot be empty")

    def create_customer(self, request: Request, customer: CustomerCreate, current_user=None):
        self._validate_required_strings({
            "first_name": customer.first_name,
            "last_name": customer.last_name,
            "email": str(customer.email),
            "mobile": customer.mobile,
        })

        user_id = customer.user_id or (current_user.id if current_user else None)
        if not user_id:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="User id is required")

        existing_user = self.db.query(User).filter(User.id == user_id).first()
        if not existing_user:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

        existing_customer = self.db.query(Customer).filter(Customer.user_id == user_id).first()
        if existing_customer:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Customer already exists for this user")

        email_key = str(customer.email).lower()
        existing_email = self.db.query(Customer).filter(func.lower(Customer.email) == email_key).first()
        if existing_email:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Email already exists")

        mobile_key = customer.mobile.strip().lower()
        existing_mobile = self.db.query(Customer).filter(func.lower(Customer.mobile) == mobile_key).first()
        if existing_mobile:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Mobile number already exists")

        customer_data = Customer(
            user_id=user_id,
            customer_number=generate_customer_number(),
            first_name=customer.first_name.strip(),
            middle_name=customer.middle_name.strip() if customer.middle_name else None,
            last_name=customer.last_name.strip(),
            gender=customer.gender.strip(),
            date_of_birth=customer.date_of_birth,
            marital_status=customer.marital_status.strip() if customer.marital_status else None,
            email=str(customer.email).strip(),
            mobile=customer.mobile.strip(),
            occupation=customer.occupation.strip() if customer.occupation else None,
            annual_income=customer.annual_income.strip() if customer.annual_income else None,
            nationality=customer.nationality.strip() if customer.nationality else None,
            kyc_status="PENDING",
            status="ACTIVE",
        )

        self.db.add(customer_data)
        self.db.commit()
        self.db.refresh(customer_data)

        create_audit_log(
            db=self.db,
            request=request,
            user_id=customer.user_id,
            module="CUSTOMER",
            action="CREATE",
            table_name="customers",
            record_id=customer_data.id,
            old_values=None,
            new_values=f"Customer {customer_data.customer_number} created",
            status="SUCCESS",
        )

        # Return a lightweight representation of the created customer
        customer_result = {
            "id": customer_data.id,
            "user_id": customer_data.user_id,
            "customer_number": customer_data.customer_number,
            "first_name": customer_data.first_name,
            "middle_name": customer_data.middle_name,
            "last_name": customer_data.last_name,
            "email": customer_data.email,
            "mobile": customer_data.mobile,
            "kyc_status": customer_data.kyc_status,
            "status": customer_data.status,
            "created_at": customer_data.created_at,
            "updated_at": customer_data.updated_at,
        }

        return {
            "success": True,
            "message": "Customer created successfully.",
            "data": customer_result,
        }

    def get_customers(self, search: str | None = None, status: str | None = None, kyc_status: str | None = None, page: int = 1, page_size: int = 10):
        page = max(1, page)
        page_size = max(1, min(100, page_size))

        query = self.db.query(Customer)

        if search:
            search_term = f"%{search.strip()}%"
            query = query.filter(
                or_(
                    Customer.customer_number.ilike(search_term),
                    Customer.first_name.ilike(search_term),
                    Customer.last_name.ilike(search_term),
                    Customer.email.ilike(search_term),
                    Customer.mobile.ilike(search_term),
                )
            )

        if status:
            query = query.filter(Customer.status == status.upper())

        if kyc_status:
            query = query.filter(Customer.kyc_status == kyc_status.upper())

        total_items = query.count()
        customers = query.order_by(Customer.created_at.desc()).offset((page - 1) * page_size).limit(page_size).all()

        return {
            "success": True,
            "message": "Customers retrieved successfully.",
            "count": len(customers),
            "data": [self._serialize(customer) for customer in customers],
            "pagination": {
                "page": page,
                "page_size": page_size,
                "total_items": total_items,
                "total_pages": (total_items + page_size - 1) // page_size,
            },
        }

    def get_customer_by_id(self, customer_id: int):
        customer = self.db.query(Customer).filter(Customer.id == customer_id).first()
        if not customer:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Customer not found")

        return {
            "success": True,
            "message": "Customer retrieved successfully.",
            "data": self._serialize(customer),
        }

    def update_customer(self, request: Request, customer_id: int, customer: CustomerUpdate):
        existing_customer = self.db.query(Customer).filter(Customer.id == customer_id).first()
        if not existing_customer:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Customer not found")

        payload = customer.model_dump(exclude_unset=True, exclude_none=True)
        if not payload:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="No update data provided")

        if "first_name" in payload and payload["first_name"] is not None:
            self._validate_required_strings({"first_name": payload["first_name"]})
            existing_customer.first_name = payload["first_name"].strip()
        if "last_name" in payload and payload["last_name"] is not None:
            self._validate_required_strings({"last_name": payload["last_name"]})
            existing_customer.last_name = payload["last_name"].strip()
        if "middle_name" in payload and payload["middle_name"] is not None:
            existing_customer.middle_name = payload["middle_name"].strip()
        if "gender" in payload and payload["gender"] is not None:
            existing_customer.gender = payload["gender"].strip()
        if "date_of_birth" in payload and payload["date_of_birth"] is not None:
            existing_customer.date_of_birth = payload["date_of_birth"]
        if "marital_status" in payload and payload["marital_status"] is not None:
            existing_customer.marital_status = payload["marital_status"].strip()
        if "email" in payload:
            email_value = str(payload["email"]).strip().lower()
            email_exists = self.db.query(Customer).filter(func.lower(Customer.email) == email_value, Customer.id != customer_id).first()
            if email_exists:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Email already exists")
            existing_customer.email = email_value
        if "mobile" in payload:
            mobile_value = str(payload["mobile"]).strip()
            mobile_exists = self.db.query(Customer).filter(func.lower(Customer.mobile) == mobile_value.lower(), Customer.id != customer_id).first()
            if mobile_exists:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Mobile number already exists")
            existing_customer.mobile = mobile_value
        if "occupation" in payload and payload["occupation"] is not None:
            existing_customer.occupation = payload["occupation"].strip()
        if "annual_income" in payload and payload["annual_income"] is not None:
            existing_customer.annual_income = payload["annual_income"].strip()
        if "nationality" in payload and payload["nationality"] is not None:
            existing_customer.nationality = payload["nationality"].strip()
        if "status" in payload and payload["status"] is not None:
            existing_customer.status = payload["status"].upper()
        if "kyc_status" in payload and payload["kyc_status"] is not None:
            existing_customer.kyc_status = payload["kyc_status"].upper()

        self.db.commit()
        self.db.refresh(existing_customer)

        create_audit_log(
            db=self.db,
            request=request,
            user_id=existing_customer.user_id,
            module="CUSTOMER",
            action="UPDATE",
            table_name="customers",
            record_id=existing_customer.id,
            old_values=str({k: getattr(existing_customer, k) for k in payload.keys()}),
            new_values=str(existing_customer.__dict__),
            status="SUCCESS",
        )

        return {
            "success": True,
            "message": "Customer updated successfully.",
            "data": self._serialize(existing_customer),
        }

    def delete_customer(self, request: Request, customer_id: int):
        customer = self.db.query(Customer).filter(Customer.id == customer_id).first()
        if not customer:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Customer not found")

        customer.status = "INACTIVE"
        self.db.commit()

        create_audit_log(
            db=self.db,
            request=request,
            user_id=customer.user_id,
            module="CUSTOMER",
            action="DELETE",
            table_name="customers",
            record_id=customer_id,
            old_values=str(customer.__dict__),
            new_values=None,
            status="SUCCESS",
        )

        return {
            "success": True,
            "message": "Customer deleted successfully.",
        }

    def customer_kyc(self, request: Request, customer_id: int, kyc: CustomerKycCreate):
        customer = self.db.query(Customer).filter(Customer.id == customer_id).first()
        if not customer:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Customer not found")

        existing_kyc = self.db.query(CustomerKyc).filter(CustomerKyc.customer_id == customer_id).first()
        if existing_kyc:
            existing_kyc.document_type = kyc.document_type.strip()
            existing_kyc.document_number = kyc.document_number.strip()
            existing_kyc.issue_date = kyc.issue_date
            existing_kyc.expiry_date = kyc.expiry_date
            existing_kyc.status = "PENDING"
            customer_kyc = existing_kyc
        else:
            customer_kyc = CustomerKyc(
                customer_id=customer_id,
                document_type=kyc.document_type.strip(),
                document_number=kyc.document_number.strip(),
                issue_date=kyc.issue_date,
                expiry_date=kyc.expiry_date,
                status="PENDING",
            )
            self.db.add(customer_kyc)

        customer.kyc_status = "PENDING"
        self.db.commit()
        self.db.refresh(customer_kyc)

        create_audit_log(
            db=self.db,
            request=request,
            user_id=customer.user_id,
            module="CUSTOMER",
            action="KYC",
            table_name="customer_kyc",
            record_id=customer_kyc.id,
            old_values=None,
            new_values=str(customer_kyc.__dict__),
            status="SUCCESS",
        )

        return {
            "success": True,
            "message": "Customer KYC submitted successfully.",
            "data": self._serialize(customer_kyc),
        }

    def upload_document(self, request: Request, customer_id: int, document: CustomerDocumentCreate, current_user: User | None = None):
        customer = self.db.query(Customer).filter(Customer.id == customer_id).first()
        if not customer:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Customer not found")

        uploaded_by_user_id = current_user.id if current_user else document.uploaded_by

        customer_document = CustomerDocument(
            customer_id=customer_id,
            document_type=document.document_type.strip(),
            file_name=document.file_name.strip(),
            file_path=document.file_path.strip(),
            file_size=document.file_size,
            mime_type=document.mime_type.strip() if document.mime_type else None,
            uploaded_by=uploaded_by_user_id,
            status="ACTIVE",
        )

        self.db.add(customer_document)
        self.db.commit()
        self.db.refresh(customer_document)

        create_audit_log(
            db=self.db,
            request=request,
            user_id=customer.user_id,
            module="CUSTOMER",
            action="UPLOAD_DOCUMENT",
            table_name="customer_documents",
            record_id=customer_document.id,
            old_values=None,
            new_values=str(customer_document.__dict__),
            status="SUCCESS",
        )

        return {
            "success": True,
            "message": "Document uploaded successfully.",
            "data": self._serialize(customer_document),
        }

    def add_address(self, request: Request, customer_id: int, address: CustomerAddressCreate):
        customer = self.db.query(Customer).filter(Customer.id == customer_id).first()
        if not customer:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Customer not found")

        customer_address = CustomerAddress(
            customer_id=customer_id,
            address_type=address.address_type.strip(),
            address_line1=address.address_line1.strip(),
            address_line2=address.address_line2.strip() if address.address_line2 else None,
            city=address.city.strip(),
            district=address.district.strip() if address.district else None,
            state=address.state.strip(),
            country=address.country.strip(),
            postal_code=address.postal_code.strip(),
            is_primary=address.is_primary,
        )

        self.db.add(customer_address)
        self.db.commit()
        self.db.refresh(customer_address)

        create_audit_log(
            db=self.db,
            request=request,
            user_id=customer.user_id,
            module="CUSTOMER",
            action="ADD_ADDRESS",
            table_name="customer_addresses",
            record_id=customer_address.id,
            old_values=None,
            new_values=str(customer_address.__dict__),
            status="SUCCESS",
        )

        return {
            "success": True,
            "message": "Customer address added successfully.",
            "data": self._serialize(customer_address),
        }

    def add_nominee(self, request: Request, customer_id: int, nominee: CustomerNomineeCreate):
        customer = self.db.query(Customer).filter(Customer.id == customer_id).first()
        if not customer:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Customer not found")

        customer_nominee = CustomerNominee(
            customer_id=customer_id,
            nominee_name=nominee.nominee_name.strip(),
            relationship_type=nominee.relationship_type.strip(),
            date_of_birth=nominee.date_of_birth,
            mobile=nominee.mobile.strip() if nominee.mobile else None,
            address=nominee.address.strip() if nominee.address else None,
            share_percentage=nominee.share_percentage,
            status="ACTIVE",
        )

        self.db.add(customer_nominee)
        self.db.commit()
        self.db.refresh(customer_nominee)

        create_audit_log(
            db=self.db,
            request=request,
            user_id=customer.user_id,
            module="CUSTOMER",
            action="ADD_NOMINEE",
            table_name="customer_nominees",
            record_id=customer_nominee.id,
            old_values=None,
            new_values=str(customer_nominee.__dict__),
            status="SUCCESS",
        )

        return {
            "success": True,
            "message": "Nominee added successfully.",
            "data": self._serialize(customer_nominee),
        }

    