from fastapi import HTTPException, Request, status
from sqlalchemy.orm import Session

from models.Account_Management.branch import Branch
from schemas.Accounts_schema.branch import BranchCreate, BranchUpdate
from dependencies.audit_log import create_audit_log


class BranchService:

    def __init__(self, db: Session):
        self.db = db

    def create_branch(self, request: Request, branch: BranchCreate):

        existing_branch_code = self.db.query(Branch).filter(Branch.branch_code == branch.branch_code).first()

        if existing_branch_code:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Branch code already exists")

        existing_ifsc = self.db.query(Branch).filter(Branch.ifsc_code == branch.ifsc_code).first()

        if existing_ifsc:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="IFSC code already exists")

        if branch.email:
            existing_email = self.db.query(Branch).filter(Branch.email == branch.email).first()

            if existing_email:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Email already exists")

        branch_data = Branch(
            branch_code=branch.branch_code,
            branch_name=branch.branch_name,
            ifsc_code=branch.ifsc_code,
            address=branch.address,
            city=branch.city,
            state=branch.state,
            country=branch.country,
            postal_code=branch.postal_code,
            phone=branch.phone,
            email=branch.email,
            status="ACTIVE"
        )

        self.db.add(branch_data)
        self.db.commit()
        self.db.refresh(branch_data)

        create_audit_log(
            db=self.db,
            request=request,
            user_id=None,
            module="BRANCH",
            action="CREATE",
            table_name="branches",
            record_id=branch_data.id,
            old_values=None,
            new_values=str(branch_data.__dict__),
            status="SUCCESS"
        )

        return {
            "success": True,
            "message": "Branch created successfully",
            "data": branch_data
        }

    def get_branches(self):

        branches = self.db.query(Branch).order_by(Branch.branch_name.asc()).all()

        return {
            "success": True,
            "count": len(branches),
            "data": branches
        }


    def get_branch(self, branch_id: int):

        branch = self.db.query(Branch).filter(Branch.id == branch_id).first()

        if not branch:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Branch not found")

        return {
            "success": True,
            "data": branch
        }

    def update_branch(self, request: Request, branch_id: int, branch: BranchUpdate):

        existing_branch = self.db.query(Branch).filter(Branch.id == branch_id).first()

        if not existing_branch:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Branch not found")

        old_values = str(existing_branch.__dict__)

        if branch.branch_code is not None:
            existing_branch.branch_code = branch.branch_code

        if branch.branch_name is not None:
            existing_branch.branch_name = branch.branch_name

        if branch.ifsc_code is not None:
            existing_branch.ifsc_code = branch.ifsc_code

        if branch.address is not None:
            existing_branch.address = branch.address

        if branch.city is not None:
            existing_branch.city = branch.city

        if branch.state is not None:
            existing_branch.state = branch.state

        if branch.country is not None:
            existing_branch.country = branch.country

        if branch.postal_code is not None:
            existing_branch.postal_code = branch.postal_code

        if branch.phone is not None:
            existing_branch.phone = branch.phone

        if branch.email is not None:
            existing_branch.email = branch.email

        if branch.status is not None:
            existing_branch.status = branch.status

        self.db.commit()
        self.db.refresh(existing_branch)

        create_audit_log(
            db=self.db,
            request=request,
            user_id=None,
            module="BRANCH",
            action="UPDATE",
            table_name="branches",
            record_id=existing_branch.id,
            old_values=old_values,
            new_values=str(existing_branch.__dict__),
            status="SUCCESS"
        )

        return {
            "success": True,
            "message": "Branch updated successfully",
            "data": existing_branch
        }

    def delete_branch(self, request: Request, branch_id: int):

        existing_branch = self.db.query(Branch).filter(Branch.id == branch_id).first()

        if not existing_branch:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Branch not found")

        old_values = str(existing_branch.__dict__)

        self.db.delete(existing_branch)
        self.db.commit()

        create_audit_log(
            db=self.db,
            request=request,
            user_id=None,
            module="BRANCH",
            action="DELETE",
            table_name="branches",
            record_id=branch_id,
            old_values=old_values,
            new_values=None,
            status="SUCCESS"
        )

        return {
            "success": True,
            "message": "Branch deleted successfully"
        }