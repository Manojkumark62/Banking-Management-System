from fastapi.testclient import TestClient
import main

client = TestClient(main.app)

def run_register():
    user = {
        "username": "test_register_user",
        "email": "test_register_user@example.com",
        "password": "Password123!",
        "mobile": "9997776661"
    }
    resp = client.post('/auth/register', json=user)
    print('STATUS', resp.status_code)
    print(resp.text)

if __name__ == '__main__':
    run_register()
