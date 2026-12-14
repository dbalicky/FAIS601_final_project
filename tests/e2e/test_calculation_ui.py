import pytest
from playwright.sync_api import expect
from tests.e2e.test_auth_ui import create_user_data, register_user

def login_user(page, fastapi_server, user):
    register_user(page, fastapi_server, user)
    page.wait_for_url("**/login")

    page.fill("#username", user["username"])
    page.fill("#password", user["password"])
    page.click("button[type='submit']")

    page.wait_for_url("**/dashboard")

    expect(page.locator("#calculationForm")).to_be_visible()

    expect(page.locator("#calculationsTable")).to_contain_text(
        "No calculations found"
    )

# Positive hypotenuse calculation tests
@pytest.mark.parametrize(
    "inputs, expected_result",
    [
        ("3, 4", 5),
        ("2, 6", 6.32),
        ("3.5, 5.2", 6.27),
        ("4, 6.7", 7.8),
    ],
    ids=[
        "integer_inputs",
        "rounded_result",
        "float_inputs",
        "mixed_inputs",
    ],
)
def test_valid_hypotenuse(
    page, fastapi_server, inputs, expected_result
):
    user = create_user_data()
    login_user(page, fastapi_server, user)

    # Select the hypotenuse operation
    page.select_option("#calcType", "hypotenuse")

    # Verify the input placeholder updates
    expect(page.locator("#calcInputs")).to_have_attribute(
        "placeholder", "e.g. 3, 4"
    )

    # Enter the side lengths
    page.fill("#calcInputs", inputs)

    # Submit calculation and capture the API response
    with page.expect_response(
        lambda response: response.url.endswith("/calculations")
        and response.request.method == "POST"
    ) as response_info:
        page.click("#calculationForm button[type='submit']")

    response = response_info.value
    assert response.status == 201

    # Verify the calculation response
    data = response.json()

    assert data["type"] == "hypotenuse"
    assert data["result"] == expected_result
    assert data["inputs"] == [
        float(value.strip()) for value in inputs.split(",")
    ]

    # Verify the success message
    expect(page.locator("#successAlert")).to_be_visible()

    expect(page.locator("#successMessage")).to_have_text(
        f"Calculation complete: {expected_result}"
    )

    # Verify calculation history
    row = page.locator("#calculationsTable tr").filter(
        has_text="hypotenuse"
    )

    expect(row).to_have_count(1)

    expect(row.locator("td").nth(0)).to_have_text(
        "hypotenuse"
    )

    expect(row.locator("td").nth(1)).to_have_text(inputs)

    expect(row.locator("td").nth(2)).to_have_text(
        str(expected_result)
    )

    # Verify the calculation form resets
    expect(page.locator("#calcInputs")).to_have_value("")
    expect(page.locator("#calcType")).to_have_value("addition")

    # Refresh and verify the calculation persists
    page.reload()

    expect(row).to_have_count(1)

    expect(row.locator("td").nth(2)).to_have_text(
        str(expected_result)
    )


# Negative hypotenuse calculation tests
@pytest.mark.parametrize(
    "inputs, expected_error",
    [
        (
            "3",
            "Please enter at least two valid numbers, separated by commas"
        ),
        (
            "2, 3, 4",
            "Exactly two numbers are required to calculate hypotenuse."
        ),
        (
            "0, 4",
            "Side lengths must be greater than zero."
        ),
        (
            "4, 0",
            "Side lengths must be greater than zero."
        ),
        (
            "-3, 4",
            "Side lengths must be greater than zero."
        ),
        (
            "3, -4",
            "Side lengths must be greater than zero."
        ),
    ],
    ids=[
        "too_few_inputs",
        "too_many_inputs",
        "zero_first_side",
        "zero_second_side",
        "negative_first_side",
        "negative_second_side",
    ],
)
def test_invalid_hypotenuse(
    page, fastapi_server, inputs, expected_error
):
    user = create_user_data()
    login_user(page, fastapi_server, user)

    # Select hypotenuse and enter invalid inputs
    page.select_option("#calcType", "hypotenuse")
    page.fill("#calcInputs", inputs)

    # Track calculation POST requests
    calculation_requests = []

    def track_request(request):
        if (
            request.url.endswith("/calculations")
            and request.method == "POST"
        ):
            calculation_requests.append(request)

    page.on("request", track_request)

    # Attempt to submit the calculation
    page.click("#calculationForm button[type='submit']")

    # Verify the error message
    expect(page.locator("#errorAlert")).to_be_visible()

    expect(page.locator("#errorMessage")).to_have_text(
        expected_error
    )

    # Verify no successful calculation occurred
    expect(page.locator("#successAlert")).to_be_hidden()

    expect(page.locator("#calculationsTable")).to_contain_text(
        "No calculations found"
    )

    # Refresh and verify nothing was saved
    page.reload()

    expect(page.locator("#calculationsTable")).to_contain_text(
        "No calculations found"
    )

    # Verify the frontend prevented the API request
    assert len(calculation_requests) == 0