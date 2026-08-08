import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

from fastapi.testclient import TestClient
from app.main import app
from app.utils.user_store import load_users, save_users

client = TestClient(app)

def run_tests():
    print("--- 1. Testing Root Endpoint ---")
    res = client.get("/")
    assert res.status_code == 200
    print("Root response:", res.json())

    # Reset users for test
    save_users([])

    print("\n--- 2. Testing Signup ---")
    signup_payload = {
        "firstName": "John",
        "lastName": "Doe",
        "email": "john.doe@example.com",
        "phone": "9876543210",
        "password": "Password123!"
    }
    res = client.post("/auth/signup", json=signup_payload)
    print("Signup Status:", res.status_code)
    print("Signup Response:", res.json())
    assert res.status_code == 201
    assert res.json()["email"] == "john.doe@example.com"
    assert "password" not in res.json()  # Password must not be returned

    # Verify user saved in json has hashed password
    users = load_users()
    assert len(users) == 1
    stored_user = users[0]
    assert stored_user.email == "john.doe@example.com"
    assert stored_user.password.startswith("$2b$") or stored_user.password.startswith("$2a$") or len(stored_user.password) > 30
    assert stored_user.password != "Password123!"  # Password is hashed
    print("Hashed password in DB:", stored_user.password[:25] + "...")

    print("\n--- 3. Testing Duplicate Signup (Error Handling) ---")
    res = client.post("/auth/signup", json=signup_payload)
    print("Duplicate Signup Status:", res.status_code)
    print("Duplicate Signup Response:", res.json())
    assert res.status_code == 409
    assert "already registered" in res.json()["error"]

    print("\n--- 4. Testing Login with Invalid Password ---")
    invalid_login = {"email": "john.doe@example.com", "password": "WrongPassword!"}
    res = client.post("/auth/login", json=invalid_login)
    print("Invalid Login Status:", res.status_code)
    print("Invalid Login Response:", res.json())
    assert res.status_code == 401

    print("\n--- 5. Testing Login with Valid Password ---")
    valid_login = {"email": "john.doe@example.com", "password": "Password123!"}
    res = client.post("/auth/login", json=valid_login)
    print("Valid Login Status:", res.status_code)
    print("Valid Login Response:", res.json())
    assert res.status_code == 200
    token = res.json()["access_token"]
    assert token is not None

    print("\n--- 6. Testing Protected Route /auth/me without Token ---")
    res = client.get("/auth/me")
    print("Unauthenticated /auth/me Status:", res.status_code)
    assert res.status_code == 403 or res.status_code == 401

    print("\n--- 7. Testing Protected Route /auth/me with Bearer Token ---")
    headers = {"Authorization": f"Bearer {token}"}
    res = client.get("/auth/me", headers=headers)
    print("Authenticated /auth/me Status:", res.status_code)
    print("Authenticated /auth/me Response:", res.json())
    assert res.status_code == 200
    assert res.json()["email"] == "john.doe@example.com"
    assert res.json()["firstName"] == "John"

    print("\nALL BACKEND TESTS PASSED SUCCESSFULLY!")

if __name__ == "__main__":
    run_tests()
