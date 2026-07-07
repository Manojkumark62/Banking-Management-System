from fastapi import Request
from sqlalchemy.orm import Session
from models.audit_logs import AuditLog


def create_audit_log(
    db: Session,
    request: Request,
    user_id: int | None,
    module: str,
    action: str,
    table_name: str,
    record_id: int,
    old_values: str | None = None,
    new_values: str | None = None,
    status: str = "SUCCESS"
) -> None:
    audit_log = AuditLog(
        user_id=user_id,
        module=module,
        action=action,
        table_name=table_name,
        record_id=record_id,
        old_values=old_values,
        new_values=new_values,
        ip_address=request.client.host if request.client else None,
        request_method=request.method,
        endpoint=request.url.path,
        status=status
    )
    db.add(audit_log)
    db.commit()