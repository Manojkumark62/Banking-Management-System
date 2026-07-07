from database import SessionLocal
from models.Authentication.user import User
from models.Authentication.role import Role
from models.Authentication.permission import Permission
from models.Authentication.user_role import UserRole
from models.Authentication.role_permission import RolePermission
from utils.hashing import hash_password


def seed_admin():
    db = SessionLocal()
    try:
        admin_user = db.query(User).filter(User.username == 'admin').first()
        if admin_user:
            print('Admin user already exists:', admin_user.id)
            return

        # create admin user
        admin_user = User(
            username='admin',
            email='admin@example.com',
            password_hash=hash_password('Admin123!'),
            mobile='9990000000',
            is_active=True,
            is_email_verified=True,
            is_mobile_verified=True,
            is_locked=False,
            failed_login_attempts=0,
        )
        db.add(admin_user)
        db.flush()

        # create ADMIN role
        admin_role = db.query(Role).filter(Role.role_name == 'ADMIN').first()
        if not admin_role:
            admin_role = Role(role_name='ADMIN', description='Administrator', status=True)
            db.add(admin_role)
            db.flush()

        # create ADMIN permission
        admin_perm = db.query(Permission).filter(Permission.permission_name == 'ADMIN').first()
        if not admin_perm:
            admin_perm = Permission(permission_name='ADMIN', description='Administrator access', status=True)
            db.add(admin_perm)
            db.flush()

        # assign role to user
        user_role = UserRole(user_id=admin_user.id, role_id=admin_role.id)
        db.add(user_role)

        # assign permission to role
        role_perm = RolePermission(role_id=admin_role.id, permission_id=admin_perm.id)
        db.add(role_perm)

        db.commit()
        print('Admin seeded: username=admin password=Admin123!')
    except Exception as e:
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == '__main__':
    seed_admin()
