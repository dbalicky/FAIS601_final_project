# Dockerhub Repository

https://hub.docker.com/repository/docker/dbal7/fais601_final_project

# Project Setup

## Directory Setup

### Create directory for assignment 14

```bash
mkdir final_project

cd final_project/
```

### Clone module 14 assignment from github

```bash
git clone git@github.com:dbalicky/FAIS601_m14.git
```

## Initialization

### Delete current .git config file

```bash
rm -rf .git
```

### Open in vscode

```bash
code .
```

### Change python version to 3.11.15

```bash
pyenv local 3.11.15

#Check version
python3 --version
```   

### Create and activate virtual environment

```bash
python -m venv venv

source venv/bin/activate
```

### Initialize git repo and remote set to github

```bash
git init

git remote add origin git@github.com:dbalicky/FAIS601_final_project.git
# Check with git remote -v
```

### Initial commit and push

```bash
git add .

git commit -m 'Initial commit'

git push -u origin main
```

## Setup Docker

### Create docker repo

Create docker repo: dbal7/fais601_final_project

Generate and add docker access tokens to github secrets.

### Set docker tags in test.yml

```yml
tags: |
dbal7/fais601_final_project:latest
dbal7/fais601_final_project:${{ github.sha }}
...
cache-from: type=registry,ref=dbal7/fais601_final_project:cache
```

### Build docker images

```bash
docker compose up --build -d

# Check images
docker compose ps
```

### Tag image and push to Docker Hub

```bash
docker tag final_project-web:latest dbal7/fais601_final_project:latest

docker push dbal7/fais601_final_project:latest
```

### Install dependencies

```bash
pip install --upgrade pip

pip install -r requirements.txt
```

### Perform pytest

Test integration, e2e, and unit tests all pass after building docker container and installing dependencies.

```bash
pytest
```

**Output:**

```txt
103 passed, 1 skipped in 17.34s
```

### Commit and push changes

```bash
git add .

git commit -m 'set up docker repository and performed pytest with dependencies installed; updated documentation'

git push -u origin main
```

# Add Feature: Hypotenuse Calculation

## Add code to calculation.py in app/models

### Add math import for square root function as part of Hypotenuse operation

```py
import math
```

### Create a class for the Hypotenuse operation

```py
class Hypotenuse(Calculation):
    """
    Hypotenuse calculation subclass.
    
    Finds the hypotenuse of a right triangle with two positive 
    side lengths rounded to nearest hundredths.

    Examples:
        [3, 4] -> sqrt(3^2 + 4^2) = 5
        [2, 6] -> sqrt(2^2 + 6^2) = 6.32
    """
    __mapper_args__ = {"polymorphic_identity": "hypotenuse"}

    def get_result(self) -> float:
        """
        Calculate the hypotenuse of a right triangle
        
        Returns:
            float: The hypotenuse length
            
        Raises:
            ValueError: If inputs are not a list, if there are not exactly
                        two inputs, or if either input is zero or negative
        """
        if not isinstance(self.inputs, list):
            raise ValueError("Inputs must be a list of numbers.")
        
        if len(self.inputs) != 2:
            raise ValueError("Exactly two numbers are required to calculate hypotenuse.")

        if any(value <= 0 for value in self.inputs):
            raise ValueError("Side lengths must be greater than zero.")
        
        return round(math.sqrt(self.inputs[0] ** 2 + self.inputs[1] ** 2), 2)
```

### Add hypotenuse operation to existing calculation_classes in the create class method

```py
calculation_classes = {
    'addition': Addition,
    'subtraction': Subtraction,
    'multiplication': Multiplication,
    'division': Division,
    'hypotenuse': Hypotenuse,
}
```

## Add code for Hypotenuse operation to calculation.py in app/schemas

### Add hypotenuse operation to CalculationType class

```py
ADDITION = "addition"
SUBTRACTION = "subtraction"
MULTIPLICATION = "multiplication"
DIVISION = "division"
HYPOTENUSE = "hypotenuse"
```

### Add hypotenuse operation to CalculationType description in CalculationBase class**

```py
description="Type of calculation (addition, subtraction, multiplication, division, hypotenuse)",
```

### Implement validation for Hypotenuse operation in validate_inputs function for CalculationBase

**Insert between Division input validation and return statement:**

```py
    if self.type == CalculationType.HYPOTENUSE:
        if len(self.inputs) != 2:
            raise ValueError(
                "Exactly two numbers are required to calculate hypotenuse."
            )
        if any(x <= 0 for x in self.inputs):
            raise ValueError("Side lengths must be greater than zero.")

# return statement moved after HYPOTENUSE validation
return self
```

### Create example operation for hypotenuse in json_schema_extra

```py
"examples": [
    {"type": "addition", "inputs": [10.5, 3, 2]},
    {"type": "division", "inputs": [100, 2]},
    {"type": "hypotenuse", "inputs": [2, 6]}
]
```

## Add unit tests for Hypotenuse operation in test_calculator.py

### Add hypotenuse as import from app.operations

```py
from app.operations import add, subtract, multiply, divide, hypotenuse # Import the calculator functions from the operations module
```

### Add unit tests for valid inputs

```py
# ---------------------------------------------
# Unit Tests for the 'hypotenuse' Function
# ---------------------------------------------

@pytest.mark.parametrize(
    "a, b, expected",
    [
        (3, 4, 5),           # Test hypotenuse with two integers
        (2, 6, 6.32),           # Test hypotenuse with two integers reulsting with float
        (3.5, 5.2, 6.27),    # Test hypotenuse with two floats
        (4, 6.7, 7.8),       # Test hypotenuse with one integer and one float
    ],
    ids=[
        "hypotenuse_two_integers",
        "hypotenuse_two_integers_result_float",
        "hypotenuse_two_floats",
        "hypotenuse_one_integer_one_float",
    ]
)
def test_hypotenuse(a: Number, b: Number, expected: float) -> None:
    """
    Test the 'hypotenuse' operation with different combinations of integers and floats.

    This parameterized test verifies that the 'hypotenuse' function correctly finds the
    hypotenuse of a right triangle based on the two side lengths provided. It handles
    positive integers and floats. Parameterization allows for efficient and comprehensive 
    testing across multiple cases.

    Parameters:
    - a (Number): First side.
    - b (Number): Second side.
    - expected (float): The expected hypotenuse.

    Steps:
    1. Call the 'hypotenuse' function with arguments 'a' and 'b'.
    2. Assert that the result is equal to 'expected'.

    Example:
    >>> test_hypotenuse(2, 6, 6.32)
    >>> test_hypotenuse(4, 6.7, 7.8)
    """
    # Call the 'hypotenuse' function with the provided arguments
    result = hypotenuse(a, b)
    
    # Assert that the result of hypotenuse(a, b) matches the expected value
    assert result == expected, f"Expected hypotenuse({a}, {b}) to be {expected}, but got {result}"
```

### Add unit tests for invalid number of inputs

```py
# ---------------------------------------------
# Invalid Test Case: Incorrect number of inputs
# ---------------------------------------------

@pytest.mark.parametrize(
    "numbers",
    [
        (3,),
        (3, 4, 5),
    ],
    ids=[
        "hypotenuse_too_few_numbers",
        "hypotenuse_too_many_numbers",
    ]
)
def test_hypotenuse_invalid_number_of_inputs(numbers) -> None:
    """
    Test the 'hypotenuse' function with more than two numbers

    This test case verifies that inputs with an incorrect number of inputs
    raises a ValueError. It ensures that the application correctly handles
    invalid operations and provides meaningful feedback to the user.

    Steps:
    1. Attempt to call the 'hypotenuse' function with with an incorrect number of inputs, which should raise a ValueError.
    2. Use pytest's 'raises' context manager to catch the expected exception.
    3. Assert that the error message contains "Exactly two numbers are required to calculate hypotenuse.".

    Example:
    >>> test_hypotenuse_invalid_number_of_inputs()
    """
    # Use pytest's context manager to check for a ValueError when given an incorrect number of inputs
    with pytest.raises(ValueError) as excinfo:
        # Attempt to calculate hypotenuse with an incorrect number of inputs, which should raise ValueError
        hypotenuse(*numbers)
    
    # Assert that the exception message contains the expected error message
    assert "Exactly two numbers are required to calculate hypotenuse." in str(excinfo.value), \
        f"Expected error message 'Exactly two numbers are required to calculate hypotenuse.', but got '{excinfo.value}'"
```

### Add unit test for inputs with numbers less than or equal to 0

```py
# ---------------------------------------------
# Invalid Test Case: Number less than or equal to 0
# ---------------------------------------------

@pytest.mark.parametrize(
    "a, b",
    [
        (0, 4),
        (4, 0),
        (-3, 4),
        (3, -4),
        (-3, -4),
        (0, 0),
    ],
    ids=[
        "hypotenuse_zero_first_side",
        "hypotenuse_zero_second_side",
        "hypotenuse_negative_first_side",
        "hypotenuse_negative_second_side",
        "hypotenuse_both_negative",
        "hypotenuse_both_zero",
    ]
)
def test_hypotenuse_equal_or_less_than_zero(a: Number, b: Number) -> None:
    """
    Test the 'hypotenuse' function with a number less than one.

    This test case verifies that an input with any number less than or equal to zero raises a ValueError
    with the appropriate error message. It ensures that the application correctly handles
    invalid operations and provides meaningful feedback to the user.

    Steps:
    1. Attempt to call the 'hypotenuse' function with arguments 0 and 4, which should raise a ValueError.
    2. Use pytest's 'raises' context manager to catch the expected exception.
    3. Assert that the error message contains "Side lengths must be greater than zero.".

    Example:
    >>> test_hypotenuse_equal_or_less_than_zero()
    """
    # Use pytest's context manager to check for a ValueError when given a number equal to or less than 0
    with pytest.raises(ValueError) as excinfo:
        # Attempt to calculate hypotenuse with 0 and 4, which should raise ValueError
        hypotenuse(a, b)
    
    # Assert that the exception message contains the expected error message
    assert "Side lengths must be greater than zero." in str(excinfo.value), \
        f"Expected error message 'Side lengths must be greater than zero.', but got '{excinfo.value}'"
```

## Add code for hypotenuse operation initialization in app/operations/init.py

### Import math for square root function usage 

```py
import math               # Import math to use sqrt function for hypotenuse opeartion
```

### Define a function for hypotenuse operation

```py
def hypotenuse(*numbers):
    """
    Find the hypotenuse given two sides.
    
    Parameters:
    - *numbers: Exactly two numbers which represent the side lengths.
    
    Returns:
    - float: The hypotenuse rounded to two decimal places.

    Raises:
    - ValueError: If there are not exactly two inputs, or if
                  any input is less than or equal to zero.

    Examples:
    >>> hypotenuse(3, 4)
    5.0
    >>> hypotenuse(2, 6)
    6.32
    >>> hypotenuse(2, 3, 4)
    Traceback (most recent call last):
        ...
    ValueError: Exactly two numbers are required to calculate hypotenuse.
    >>> hypotenuse(0, 5)
        Traceback (most recent call last):
            ...
        ValueError: Side lengths must be greater than zero.
    """
    # Check if there are exactly two inputs
    if len(numbers) != 2:
        raise ValueError(
            "Exactly two numbers are required to calculate hypotenuse."
        )
    # Check if both inputs are greater than zero
    if any(number <= 0 for number in numbers):
        raise ValueError("Side lengths must be greater than zero.")

    # Find the hypotenuse of the two side lenghts
    result = round(
        math.sqrt(numbers[0] ** 2 + numbers[1] ** 2),
        2
    )
    return result
```

## Add UI functionality for Hypotenuse operation in templates/dashboard.html

### Add Hypotenuse option on line 57

```html
<option value="hypotenuse">Hypotenuse</option>
```

### Add number of input check for Hypotenuse in script block

**After:**

```js
const inputsVal = document.getElementById('calcInputs').value;
const inputs = inputsVal.split(',')
  .map(num => parseFloat(num.trim()))
  .filter(num => !isNaN(num));
```

**Add on line 415:**

```js
const calcType = document.getElementById('calcType').value;
```

**After:**

```js
if (inputs.length < 2) {
    showError('Please enter at least two valid numbers, separated by commas');
    
    // Highlight the input field with an error state
    const inputField = document.getElementById('calcInputs');
    inputField.classList.add('border-red-500');
    inputField.focus();
    
    // Remove error highlight after 3 seconds or when user types
    setTimeout(() => inputField.classList.remove('border-red-500'), 3000);
    inputField.addEventListener('input', () => inputField.classList.remove('border-red-500'), { once: true });
    
    return;
}
```

**Add on line 433:**

```js
if (calcType === 'hypotenuse') {
    if (inputs.length !== 2) {
        showError('Exactly two numbers are required to calculate hypotenuse.');
        return;
    }

    if (inputs.some(num => num <= 0)) {
        showError('Side lengths must be greater than zero.');
        return;
    }
}
```

### Simplify newCalc type on line 446

```js
const newCalc = {
    type: calcType,
    inputs
};
```

### Implement dynamic placeholder for hypotenuse calculation inside DOMContentLoaded event listener


**Add on line 190:**

```js
const calcTypeSelect = document.getElementById('calcType');
const calcInputsField = document.getElementById('calcInputs');

calcTypeSelect.addEventListener('change', function() {
if (this.value === 'hypotenuse') {
    calcInputsField.placeholder = 'e.g. 3, 4';
} else {
    calcInputsField.placeholder = 'e.g. 5, 10, 15';
}
});
```

### Add line to reset calculation inputs field placeholder

**On line 492 after form.reset()**

```js
calcInputsField.placeholder = 'e.g. 5, 10, 15';
```

## Implement Hypotenuse operation in edit_calculation template

### Add Hypotenuse case to switch statement in calculatePreview function

**Add after division case break on line 297:**

```js
case 'hypotenuse':
    if (inputs.length !== 2) {
        return 'Exactly two numbers required';
    }
    if (inputs.some(value => value <= 0)) {
        return 'Side lengths must be greater than zero';
    }
    result = Math.round(
        Math.sqrt(inputs[0] ** 2 + inputs[1] ** 2) * 100
    ) / 100;
    break;
```

### Add hypotenuse case to operator switch in updatePreview function

**Add after break statement for division case on line 344:**

```js
case 'hypotenuse':
    operator = ',';
    break;
```

### Change input help for Hypotenuse calculation in loadCalculation function

**Add on line 419:**

```js
if (calc.type === 'hypotenuse') {
  calcInputsInput.placeholder = 'e.g. 3, 4';
  document.getElementById('inputHelp').textContent =
    'Enter exactly two positive side lengths separated by commas.';
}
```

### Add validator for Hypotenuse operation inputs

**Add on line 489, after division by zero check:**

```js
if (calcTypeInput.value === 'hypotenuse') {
  if (newInputs.length !== 2) {
    showError('Exactly two numbers are required to calculate hypotenuse.');
    return;
  }

  if (newInputs.some(value => value <= 0)) {
    showError('Side lengths must be greater than zero.');
    return;
  }
}
```

## Implement Hypotenuse operation in view_calculation template

### Add hypotenuse case for operator switch in createCalculationVisual function

**Add on line 214 after division case break**

```js
case 'hypotenuse':
    opreator = ',';
    break;
```

## Implement integration tests for Hypotenuse operation in test_calculation_schema

### Define test function for creating valid hypotenuse CalculationCreate schema

**Add on line 23 after creating valid CalculationCreate schema test:**

```py
def test_calculation_create_hypotenuse_valid():
    """Test creating a valid hypotenuse CalculationCreate schema."""
    data = {
        "type": "hypotenuse",
        "inputs": [2, 6],
        "user_id": uuid4()
    }

    calc = CalculationCreate(**data)

    assert calc.type == "hypotenuse"
    assert calc.inputs == [2.0, 6.0]
    assert calc.user_id is not None
```

### Define test function for creating hypotenuse CalculationCreate schema with invalid inputs

**Add on line 37 after previous hypotenuse test:**

```py
def test_calculation_create_hypotenuse_invalid_number_of_inputs():
    """Test that hypotenuse requires exactly two inputs."""
    data = {
        "type": "hypotenuse",
        "inputs": [3, 4, 5],
        "user_id": uuid4()
    }

    with pytest.raises(ValidationError) as exc_info:
        CalculationCreate(**data)

    assert "exactly two numbers" in str(exc_info.value).lower()
```

### Define test function for hypotenuse CalculationSchema with invalid side lenghts using predefine parameters

**Add on line 50 after previous test:**

```py
@pytest.mark.parametrize(
    "inputs",
    [
        [0, 4],
        [4, 0],
        [-3, 4],
        [3, -4],
    ],
    ids=[
        "hypotenuse_zero_first_side",
        "hypotenuse_zero_second_side",
        "hypotenuse_negative_first_side",
        "hypotenuse_negative_second_side",
    ]
)
def test_calculation_create_hypotenuse_invalid_side_lengths(inputs):
    """Test that hypotenuse side lengths must be greater than zero."""
    data = {
        "type": "hypotenuse",
        "inputs": inputs,
        "user_id": uuid4()
    }

    with pytest.raises(ValidationError) as exc_info:
        CalculationCreate(**data)

    assert "side lengths must be greater than zero" in str(exc_info.value).lower()
```

## Implement integration tests for Hypotenuse operation in test_calculation

### Add Hypotenuse operation in import from app.models.calculation

```py
from app.models.calculation import (
    Calculation,
    Addition,
    Subtraction,
    Multiplication,
    Division,
    Hypotenuse,
)
```

### Define test for hypotenuse operation results

**Add on line 155 after test_invalid_inputs_for_division:**

```py
def test_hypotenuse_get_result():
    """
    Test that Hypotenuse.get_result returns the correct hypotenuse.
    """
    inputs = [2, 6]
    hypotenuse = Hypotenuse(user_id=dummy_user_id(), inputs=inputs)

    result = hypotenuse.get_result()

    assert result == 6.32, f"Expected 6.32, got {result}"
```

### Define calculation factory test for hypotenuse operation

**Add on line 166 after previous test:**

```py
def test_calculation_factory_hypotenuse():
    """
    Test the Calculation.create factory method for hypotenuse.
    """
    inputs = [3, 4]

    calc = Calculation.create(
        calculation_type='hypotenuse',
        user_id=dummy_user_id(),
        inputs=inputs,
    )

    assert isinstance(calc, Hypotenuse), \
        "Factory did not return a Hypotenuse instance."

    assert calc.get_result() == 5, \
        "Incorrect hypotenuse result."
```

### Define test for invalid hypotenuse operation inputs

**Add on line 184 after previous test:**

```py
def test_invalid_inputs_for_hypotenuse():
    """
    Test that invalid side lengths raise a ValueError.
    """
    hypotenuse = Hypotenuse(
        user_id=dummy_user_id(),
        inputs=[0, 4]
    )

    with pytest.raises(
        ValueError,
        match="Side lengths must be greater than zero."
    ):
        hypotenuse.get_result()
```

### Define test for invalid number of hypotenuse operation inputs

**Add on line 199 after previous test:**

```py
def test_invalid_number_of_inputs_for_hypotenuse():
    """
    Test that Hypotenuse requires exactly two inputs.
    """
    hypotenuse = Hypotenuse(
        user_id=dummy_user_id(),
        inputs=[3, 4, 5]
    )

    with pytest.raises(
        ValueError,
        match="Exactly two numbers are required to calculate hypotenuse."
    ):
        hypotenuse.get_result()
```

## Implement E2E test for Hypotenuse Operation in test_fastapi_calculator

**Add tests under existing endpoints tests.**

### Define test for creating hypotenuse operation with valid inputs

**Add on line 232 after division endpoints test:**

```py
def test_create_calculation_hypotenuse(base_url: str):
    user_data = {
        "first_name": "Calc",
        "last_name": "Hypotenuse",
        "email": f"calc.hyp{uuid4()}@example.com",
        "username": f"calc_hyp_{uuid4()}",
        "password": "SecurePass123!",
        "confirm_password": "SecurePass123!"
    }

    token_data = register_and_login(base_url, user_data)
    access_token = token_data["access_token"]
    headers = {"Authorization": f"Bearer {access_token}"}

    url = f"{base_url}/calculations"
    payload = {
        "type": "hypotenuse",
        "inputs": [2, 6],
        "user_id": "ignored"
    }

    response = requests.post(url, json=payload, headers=headers)

    assert response.status_code == 201
    data = response.json()

    assert data["type"] == "hypotenuse"
    assert data["inputs"] == [2.0, 6.0]
    assert data["result"] == 6.32
```

### Define test for creating hypotenuse operation with invalid inputs

**Add on line 262 after previous hypotenuse test:**

```py
def test_create_calculation_hypotenuse_invalid_inputs(base_url: str):
    user_data = {
        "first_name": "Calc",
        "last_name": "HypInvalid",
        "email": f"calc.hypinv{uuid4()}@example.com",
        "username": f"calc_hypinv_{uuid4()}",
        "password": "SecurePass123!",
        "confirm_password": "SecurePass123!"
    }

    token_data = register_and_login(base_url, user_data)
    access_token = token_data["access_token"]
    headers = {"Authorization": f"Bearer {access_token}"}

    url = f"{base_url}/calculations"
    payload = {
        "type": "hypotenuse",
        "inputs": [0, 4],
        "user_id": "ignored"
    }

    response = requests.post(url, json=payload, headers=headers)

    assert response.status_code in (400, 422)
```

### Define Hypotenuse model test

**Add on line 377 after division model test:**

```py
def test_model_hypotenuse():
    dummy_user_id = uuid4()
    calc = Calculation.create("hypotenuse", dummy_user_id, [2, 6])
    result = calc.get_result()
    assert result == 6.32, f"Hypotenuse result incorrect: expected 6.32, got {result}"

    # Test hypotenuse with invalid number of inputs
    with pytest.raises(ValueError):
        calc_invalid_input_amount = Calculation.create("hypotenuse", dummy_user_id, [2, 4, 5])
        calc_invalid_input_amount.get_result()

    # Test hypotenuse with invalid inputs (less than or equal to zero)
    with pytest.raises(ValueError):
        calc_invalid_inputs = Calculation.create("hypotenuse", dummy_user_id, [3, -1])
        calc_invalid_inputs.get_result()
```

## Update route handling error in app/main.py

**Update code on lines 360-367 to:**

```py
try:
    if calculation_update.inputs is not None:
        calculation.inputs = calculation_update.inputs
        calculation.result = calculation.get_result()

    calculation.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(calculation)
    return calculation

except ValueError as e:
    db.rollback()
    raise HTTPException(
        status_code=status.HTTP_400_BAD_REQUEST,
        detail=str(e)
    )
```

### Update code for failed registration in register template

**Update js code on lines 253-255 to:**

```js
if (!response.ok) {
    let errorMessage = 'Registration failed';

    if (Array.isArray(data.detail)) {
        errorMessage = data.detail
            .map(error => error.msg)
            .join(', ');
    } else if (typeof data.detail === 'string') {
        errorMessage = data.detail;
    }

    throw new Error(errorMessage);
}
```

## Implement playwright tests for Hypotenuse operation in e2e/test_auth_ui.py

### Create test file for testing Hypotenuse operation with Playwright

Create test_calculation_ui.py under tests/e2e/

**Add following imports at the top of the created py file:**

```py
import pytest
from playwright.sync_api import expect
from tests.e2e.test_auth_ui import create_user_data, register_user
```

### Define user login function

**Add below imports:**

```py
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
```

### Define valid Hypotenuse playwright tests using predefined parameters

```py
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
```

### Define invalid Hypotenuse Playwright tests using predefined parameters

```py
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
```

### Run the new Playwright tests

**Run pytest for newly created test file**

```bash
pytest tests/e2e/test_calculation_ui.py -v --no-cov
```

All tests PASSED

## Rebuild Docker image and Test

```bash
docker compose up --build -d

# After image rebuilt
pytest
```

**Output:**

```txt
138 passed, 1 skipped in 60.35s (0:01:00)
```

### Commit changes and push

```bash
git add .

git commit -m 'implemented hypotenuse operation and testing'

git push

# Push to docker
docker push dbal7/fais601_final_project:latest
```

# Fixes after Manual Testing

## Fix Typo in view_calculation.html

**Change "opreator" to "operator" in hypotenuse switch case**

## Update visual representation of Hypotenuse Operation in view_calculation.html

**Insert on line 201:**

```js
if (type === 'hypotenuse') {
    visualDiv.innerHTML = `
        <div class="text-center">
            <h3 class="text-lg font-semibold text-gray-700 mb-4">
                Hypotenuse Operation
            </h3>
            <div class="bg-white rounded-lg p-4 shadow-sm">
                <div class="text-xl font-medium text-gray-800">
                    √(${inputs[0]}² + ${inputs[1]}²)
                </div>
                <div class="w-full border-t border-gray-300 my-2"></div>
                <div class="text-2xl font-bold text-blue-700">
                    ${result}
                </div>
            </div>
        </div>
    `;
    return;
}
```

## Final Push

```bash
git add .

git commit -m 'updated hypotenuse visualization and application documentation'

git push
```

# Instructions

## Application Setup

1. Clone repo

```bash
git clone git@github.com:dbalicky/FAIS601_final_project.git
```

2. Open in IDE and set python version to 3.11.15 in terminal

```bash
pyenv local 3.11.15
```

3. Create and activate a virtual environment

```bash
python -m venv venv

source venv/bin/activate
```

4. Install the required Python dependencies

```bash
pip install -r requirements.txt
```

5. Install Playwright browsers and dependencies

```bash
playwright install --with-deps chromium
```

6. Build the Docker image and start the containers

```bash
docker compose up --build -d
```

7. Verify that the Docker containers are running

```bash
docker compose ps
```

Check that the postgres(db) and project(web) images are healthy.

8. Access the application

Navigate to the following links in a web browser:

-- Application: http://localhost:8000
-- FastAPI Swagger documentation: http://localhost:8000/docs
-- pgAdmin database: http://localhost:5050

## Application Testing

**Pytests**

- All tests
```bash
pytest
```

- E2E Tests
```bash
pytest tests/e2e/ -v --no-cov
```

- Integration Tests
```bash
pytest tests/integration/ -v --no-cov
```

- Unit Tests
```bash
pytest tests/unit/ -v --no-cov
```

- Hypotenuse Playwright Tests
```bash
pytest tests/e2e/test_calculation_ui.py -v --no-cov
```

If the application encounters missing database tables after
running pytest, restart the web container:

```bash
docker compose restart web
​```