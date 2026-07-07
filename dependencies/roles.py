from fastapi import Depends, HTTPException, status
from sqlalchemy.orm import Session

from database import get_db
from dependencies.authentication import get_current_active_user
from models.Authentication.user import User
from models.Authentication.user_role import UserRole
from models.Authentication.role_permission import RolePermission
from models.Authentication.role import Role
from models.Authentication.permission import Permission


def require_roles(*roles: str):
    def role_checker(current_user: User = Depends(get_current_active_user), db: Session = Depends(get_db)):
        role_names = {
            row[0]
            for row in (
                db.query(Role.role_name)
                .join(UserRole, Role.id == UserRole.role_id)
                .filter(UserRole.user_id == current_user.id)
                .all()
            )
        }
        # Admin role should bypass role checks
        if "ADMIN" in role_names:
            return current_user

        if not any(role in role_names for role in roles):
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied")
        return current_user

    return role_checker


def require_permissions(*permissions: str):
    def permission_checker(current_user: User = Depends(get_current_active_user), db: Session = Depends(get_db)):
        permission_names = {
            row[0]
            for row in (
                db.query(Permission.permission_name)
                .join(RolePermission, Permission.id == RolePermission.permission_id)
                .join(UserRole, UserRole.role_id == RolePermission.role_id)
                .filter(UserRole.user_id == current_user.id)
                .all()
            )
        }
        # If user has ADMIN permission or ADMIN role, allow access
        role_names = {
            row[0]
            for row in (
                db.query(Role.role_name)
                .join(UserRole, Role.id == UserRole.role_id)
                .filter(UserRole.user_id == current_user.id)
                .all()
            )
        }

        if "ADMIN" in role_names or "ADMIN" in permission_names:
            return current_user

        if not all(permission in permission_names for permission in permissions):
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Permission denied")
        return current_user

    return permission_checker