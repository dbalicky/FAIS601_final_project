from uuid import uuid4
from playwright.sync_api import expect


def create_user_data():
    unique_id = uuid4().hex[:8]

    return {
        "username": f"test_{unique_id}",
        "email": f"test_{unique_id}@example.com",
        "first_name": "Test",
        "last_name": "User",
        "password": "SecurePass123!"
    }


def register_user(page, fastapi_server, user):
    page.goto(f"{fastapi_server.rstrip('/')}/register")

    page.fill("#username", user["username"])
    page.fill("#email", user["email"])
    page.fill("#first_name", user["first_name"])
    page.fill("#last_name", user["last_name"])
    page.fill("#password", user["password"])
    page.fill("#confirm_password", user["password"])

    page.click("button[type='submit']")


# Positive registration test
def test_valid_registration(page, fastapi_server):
    user = create_user_data()

    register_user(page, fastapi_server, user)

    expect(page.locator("#successMessage")).to_contain_text(
        "Registration successful"
    )

    page.wait_for_url("**/login")


# Positive login test
def test_valid_login(page, fastapi_server):
    user = create_user_data()

    register_user(page, fastapi_server, user)
    page.wait_for_url("**/login")

    page.fill("#username", user["username"])
    page.fill("#password", user["password"])
    page.click("button[type='submit']")

    page.wait_for_url("**/dashboard")

    token = page.evaluate(
        "localStorage.getItem('access_token')"
    )

    assert token
    assert token.count(".") == 2


# Negative registration test
def test_invalid_registration(page, fastapi_server):
    user = create_user_data()
    user["password"] = "abc"

    register_user(page, fastapi_server, user)

    expect(page.locator("#errorMessage")).to_contain_text(
        "Password must be at least 8 characters"
    )


# Negative login test
def test_invalid_login(page, fastapi_server):
    user = create_user_data()

    register_user(page, fastapi_server, user)
    page.wait_for_url("**/login")

    page.fill("#username", user["username"])
    page.fill("#password", "WrongPassword123!")

    with page.expect_response(
        lambda response: response.url.endswith("/auth/login")
        and response.request.method == "POST"
    ) as response_info:
        page.click("button[type='submit']")

    assert response_info.value.status == 401

    expect(page.locator("#errorMessage")).to_contain_text(
        "Invalid username or password"
    )