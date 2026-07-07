from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from database import Base, engine
import os

# Import all models so SQLAlchemy registers them
import models

# Routers
from routers.authentication import router as auth_router
from routers.customer import router as customer_router
from routers.branch import router as branch_router
from routers.account import router as account_router
from routers.transaction import router as transaction_router
from routers.loan import router as loan_router
from routers.card import router as card_router
from routers.employee import router as employee_router
from routers.attendance import router as attendance_router
from routers.leave import router as leave_router
from routers.payroll import router as payroll_router
from routers.notification import router as notification_router
from routers.dashboard import router as dashboard_router
from core.config import settings

# Create all database tables in development or when explicitly requested
if os.environ.get("AUTO_INIT_DB") in ("1", "true", "True") or settings.APP_ENV == "development":
    try:
        Base.metadata.create_all(bind=engine)
    except Exception:
        # don't raise on import; let endpoints return DB errors instead
        pass

app = FastAPI(
    title="Bank Management System API",
    description="Enterprise Banking Management System",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

# CORS Configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],      # Change this in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Root API
@app.get("/", tags=["Home"])
def root():
    return {
        "success": True,
        "message": "Welcome to Bank Management System API",
        "version": "1.0.0",
    }


# Health Check
@app.get("/health", tags=["Health"])
def health_check():
    return {
        "success": True,
        "status": "Healthy",
    }


@app.get("/health/db", tags=["Health"])
def health_db_check():
    try:
        with engine.connect() as conn:
            # quick lightweight query
            conn.execute("SELECT 1")
        return {"success": True, "status": "DB OK"}
    except Exception as exc:
        from fastapi import HTTPException, status
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail=f"Database unavailable: {exc}")


# Register Routers
app.include_router(auth_router)
app.include_router(customer_router)
app.include_router(branch_router)
app.include_router(account_router)
app.include_router(transaction_router)
app.include_router(loan_router)
app.include_router(card_router)
app.include_router(employee_router)
app.include_router(attendance_router)
app.include_router(leave_router)
app.include_router(payroll_router)
app.include_router(notification_router)
app.include_router(dashboard_router)

# Include development-only routes only in development mode
if settings.APP_ENV == "development":
    try:
        from routers.dev import router as dev_router

        app.include_router(dev_router)
    except Exception:
        pass