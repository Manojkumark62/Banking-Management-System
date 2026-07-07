from types import SimpleNamespace

from fastapi.testclient import TestClient

import main
from dependencies.authentication import get_current_active_user
from services.customer_service import CustomerService

client = TestClient(main.app)


def test_get_customers_allows_active_authenticated_user(monkeypatch):
    def fake_current_user():
        return SimpleNamespace(id=1, is_active=True)

    def fake_get_customers(self, **kwargs):
        return {"success": True, "message": "Customers retrieved successfully.", "data": []}

    main.app.dependency_overrides[get_current_active_user] = fake_current_user
    monkeypatch.setattr(CustomerService, "get_customers", fake_get_customers)

    try:
        response = client.get("/customers/")
        assert response.status_code == 200
        assert response.json()["success"] is True
    finally:
        main.app.dependency_overrides.clear()
