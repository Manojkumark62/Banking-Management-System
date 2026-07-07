from fastapi import APIRouter, Depends, Request
from sqlalchemy.orm import Session

from database import get_db
from services.branch import BranchService

from schemas.Accounts_schema.branch import BranchCreate, BranchUpdate

from dependencies.authentication import get_current_active_user
from dependencies.roles import require_permissions

router = APIRouter(
    prefix="/branches",
    tags=["Branch"],
    dependencies=[Depends(get_current_active_user)]
)

@router.post("/")
def create_branch(
    request: Request,
    branch: BranchCreate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_active_user)
):
    return BranchService(db).create_branch(request, branch)


@router.get("/")
def get_branches(
    db: Session = Depends(get_db),
    current_user=Depends(get_current_active_user)
):
    return BranchService(db).get_branches()


@router.get("/{branch_id}")
def get_branch(
    branch_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_active_user)
):
    return BranchService(db).get_branch(branch_id)

@router.put("/{branch_id}")
def update_branch(
    branch_id: int,
    request: Request,
    branch: BranchUpdate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_active_user)
):
    return BranchService(db).update_branch(request, branch_id, branch)


@router.delete("/{branch_id}")
def delete_branch(
    branch_id: int,
    request: Request,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_active_user)
):
    return BranchService(db).delete_branch(request, branch_id)