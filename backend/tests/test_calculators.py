
import json
import pytest
from fastapi.testclient import TestClient

from main import app
import database
import ai_assistant
from unittest.mock import patch, MagicMock

@pytest.fixture
def client(tmp_path, monkeypatch):
    test_database = tmp_path / "test_mechai.db"

    monkeypatch.setattr(
        database,
        "DATABASE_PATH",
        test_database
    )

    with TestClient(app) as test_client:
        yield test_client


# =========================================
# 1. STRESS CALCULATOR
# =========================================

def test_stress_calculation(client):
    response = client.post(
        "/api/calculate/stress",
        json={
            "force": 2,
            "force_unit": "kN",
            "area": 200,
            "area_unit": "mm2"
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["calculator"] == "Stress"
    assert data["result"] == pytest.approx(10)
    assert data["unit"] == "MPa"


# =========================================
# 2. STRAIN CALCULATOR
# =========================================

def test_strain_calculation(client):
    response = client.post(
        "/api/calculate/strain",
        json={
            "change_length": 2,
            "change_length_unit": "mm",
            "original_length": 100,
            "original_length_unit": "mm"
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["calculator"] == "Strain"
    assert data["result"] == pytest.approx(0.02)
    assert data["percentage"] == pytest.approx(2)


# =========================================
# 3. YOUNG'S MODULUS CALCULATOR
# =========================================

def test_youngs_modulus_calculation(client):
    response = client.post(
        "/api/calculate/youngs-modulus",
        json={
            "stress": 0.2,
            "stress_unit": "GPa",
            "strain": 0.001
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["calculator"] == "Young's Modulus"
    assert data["result"] == pytest.approx(200000)
    assert data["unit"] == "MPa"


# =========================================
# 4. FACTOR OF SAFETY CALCULATOR
# =========================================

def test_factor_of_safety_calculation(client):
    response = client.post(
        "/api/calculate/factor-of-safety",
        json={
            "failure_strength": 0.4,
            "failure_strength_unit": "GPa",
            "working_stress": 100,
            "working_stress_unit": "MPa"
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["calculator"] == "Factor of Safety"
    assert data["result"] == pytest.approx(4)
    assert data["unit"] == "Dimensionless"


# =========================================
# 5. SPRING STIFFNESS CALCULATOR
# =========================================

def test_spring_stiffness_calculation(client):
    response = client.post(
        "/api/calculate/spring-stiffness",
        json={
            "force": 1,
            "force_unit": "kN",
            "deflection": 25,
            "deflection_unit": "mm"
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["calculator"] == "Spring Stiffness"
    assert data["result"] == pytest.approx(40)
    assert data["unit"] == "N/mm"


# =========================================
# 6. TORSION CALCULATOR
# =========================================

def test_torsion_calculation(client):
    response = client.post(
        "/api/calculate/torsion",
        json={
            "torque": 1.5,
            "torque_unit": "kN.m",
            "diameter": 40,
            "diameter_unit": "mm",
            "length": 1.2,
            "length_unit": "m",
            "shear_modulus": 80,
            "shear_modulus_unit": "GPa"
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["calculator"] == "Torsion"

    assert data["result"] == pytest.approx(
        119.3662073
    )

    assert data["polar_moment"] == pytest.approx(
        251327.4123
    )

    assert data["angle_radians"] == pytest.approx(
        0.08952466
    )

    assert data["angle_degrees"] == pytest.approx(
        5.12938492
    )


# =========================================
# 7. INPUT VALIDATION TESTS
# =========================================

@pytest.mark.parametrize(
    "endpoint,payload",
    [
        (
            "/api/calculate/stress",
            {
                "force": 0,
                "area": 100
            }
        ),
        (
            "/api/calculate/strain",
            {
                "change_length": 2,
                "original_length": 0
            }
        ),
        (
            "/api/calculate/youngs-modulus",
            {
                "stress": 100,
                "strain": 0
            }
        ),
        (
            "/api/calculate/factor-of-safety",
            {
                "failure_strength": 400,
                "working_stress": 0
            }
        ),
        (
            "/api/calculate/spring-stiffness",
            {
                "force": 100,
                "deflection": 0
            }
        ),
        (
            "/api/calculate/torsion",
            {
                "torque": 1,
                "diameter": 0,
                "length": 100,
                "shear_modulus": 80
            }
        )
    ]
)
def test_invalid_zero_inputs(client, endpoint, payload):
    response = client.post(
        endpoint,
        json=payload
    )

    assert response.status_code == 422


# =========================================
# 8. INVALID UNIT TEST
# =========================================

def test_invalid_unit(client):
    response = client.post(
        "/api/calculate/stress",
        json={
            "force": 100,
            "force_unit": "kg",
            "area": 100,
            "area_unit": "mm2"
        }
    )

    assert response.status_code == 422


# =========================================
# 9. MISSING INPUT TEST
# =========================================

def test_missing_input(client):
    response = client.post(
        "/api/calculate/stress",
        json={
            "force": 100
        }
    )

    assert response.status_code == 422


# =========================================
# 10. UNIT CONVERSION TESTS
# =========================================

def test_stress_unit_conversion(client):
    response = client.post(
        "/api/calculate/stress",
        json={
            "force": 1,
            "force_unit": "kN",
            "area": 0.001,
            "area_unit": "m2"
        }
    )

    assert response.status_code == 200
    assert response.json()["result"] == pytest.approx(1)


def test_strain_unit_conversion(client):
    response = client.post(
        "/api/calculate/strain",
        json={
            "change_length": 0.002,
            "change_length_unit": "m",
            "original_length": 100,
            "original_length_unit": "mm"
        }
    )

    assert response.status_code == 200
    assert response.json()["result"] == pytest.approx(0.02)


def test_youngs_modulus_unit_conversion(client):
    response = client.post(
        "/api/calculate/youngs-modulus",
        json={
            "stress": 0.2,
            "stress_unit": "GPa",
            "strain": 0.001
        }
    )

    assert response.status_code == 200
    assert response.json()["result"] == pytest.approx(200000)


def test_factor_of_safety_unit_conversion(client):
    response = client.post(
        "/api/calculate/factor-of-safety",
        json={
            "failure_strength": 0.4,
            "failure_strength_unit": "GPa",
            "working_stress": 0.1,
            "working_stress_unit": "GPa"
        }
    )

    assert response.status_code == 200
    assert response.json()["result"] == pytest.approx(4)


def test_spring_stiffness_unit_conversion(client):
    response = client.post(
        "/api/calculate/spring-stiffness",
        json={
            "force": 1,
            "force_unit": "kN",
            "deflection": 0.025,
            "deflection_unit": "m"
        }
    )

    assert response.status_code == 200
    assert response.json()["result"] == pytest.approx(40)


def test_torsion_unit_conversion(client):
    response = client.post(
        "/api/calculate/torsion",
        json={
            "torque": 1500,
            "torque_unit": "N.m",
            "diameter": 0.04,
            "diameter_unit": "m",
            "length": 1200,
            "length_unit": "mm",
            "shear_modulus": 80000,
            "shear_modulus_unit": "MPa"
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["result"] == pytest.approx(119.3662073)
    assert data["angle_radians"] == pytest.approx(0.08952466)


# =========================================
# 11. NEGATIVE INPUT VALIDATION
# =========================================

@pytest.mark.parametrize(
    "endpoint,payload",
    [
        (
            "/api/calculate/stress",
            {"force": -100, "area": 100}
        ),
        (
            "/api/calculate/strain",
            {"change_length": -2, "original_length": 100}
        ),
        (
            "/api/calculate/youngs-modulus",
            {"stress": -100, "strain": 0.001}
        ),
        (
            "/api/calculate/factor-of-safety",
            {"failure_strength": 400, "working_stress": -100}
        ),
        (
            "/api/calculate/spring-stiffness",
            {"force": 100, "deflection": -5}
        ),
        (
            "/api/calculate/torsion",
            {
                "torque": 1,
                "diameter": -40,
                "length": 100,
                "shear_modulus": 80
            }
        )
    ]
)
def test_negative_inputs(client, endpoint, payload):
    response = client.post(endpoint, json=payload)

    assert response.status_code == 422


# =========================================
# 12. DECIMAL INPUT TEST
# =========================================

def test_decimal_stress_input(client):
    response = client.post(
        "/api/calculate/stress",
        json={
            "force": 1.5,
            "force_unit": "kN",
            "area": 150.5,
            "area_unit": "mm2"
        }
    )

    assert response.status_code == 200

    expected_result = 1500 / 150.5

    assert response.json()["result"] == pytest.approx(
        expected_result
    )


# =========================================
# 13. VERY SMALL VALID INPUT
# =========================================

def test_small_valid_stress_input(client):
    response = client.post(
        "/api/calculate/stress",
        json={
            "force": 0.001,
            "force_unit": "N",
            "area": 0.001,
            "area_unit": "mm2"
        }
    )

    assert response.status_code == 200
    assert response.json()["result"] == pytest.approx(1)


# =========================================
# 14. VERY LARGE VALID INPUT
# =========================================

def test_large_valid_stress_input(client):
    response = client.post(
        "/api/calculate/stress",
        json={
            "force": 1000000,
            "force_unit": "N",
            "area": 1000000,
            "area_unit": "mm2"
        }
    )

    assert response.status_code == 200
    assert response.json()["result"] == pytest.approx(1)


# =========================================
# 15. INVALID DATA TYPE TESTS
# =========================================

@pytest.mark.parametrize(
    "payload",
    [
        {
            "force": "invalid",
            "area": 100
        },
        {
            "force": 100,
            "area": "invalid"
        },
        {
            "force": None,
            "area": 100
        }
    ]
)
def test_invalid_data_types(client, payload):
    response = client.post(
        "/api/calculate/stress",
        json=payload
    )

    assert response.status_code == 422


# =========================================
# 16. INVALID JSON STRUCTURE TEST
# =========================================

def test_invalid_json_structure(client):
    response = client.post(
        "/api/calculate/stress",
        json=[]
    )

    assert response.status_code == 422


# =========================================
# 17. CONVERSATION HISTORY TESTS
# =========================================

def test_get_empty_conversations(client):
    response = client.get("/api/conversations")

    assert response.status_code == 200
    assert response.json()["conversations"] == []


def test_create_and_retrieve_conversation(client):
    messages = [
        {
            "role": "user",
            "content": "Calculate stress for 100 N force."
        },
        {
            "role": "assistant",
            "content": "Please provide the area."
        }
    ]

    conversation_id = database.create_conversation(messages)

    response = client.get(
        f"/api/conversations/{conversation_id}"
    )

    assert response.status_code == 200

    conversation = response.json()["conversation"]

    assert conversation["id"] == conversation_id
    assert conversation["messages"] == messages


def test_get_all_conversations(client):
    messages = [
        {
            "role": "user",
            "content": "Explain Young's modulus."
        }
    ]

    conversation_id = database.create_conversation(messages)

    response = client.get("/api/conversations")

    assert response.status_code == 200

    conversations = response.json()["conversations"]

    assert len(conversations) == 1
    assert conversations[0]["id"] == conversation_id


def test_update_conversation(client):
    original_messages = [
        {
            "role": "user",
            "content": "Calculate stress."
        }
    ]

    conversation_id = database.create_conversation(
        original_messages
    )

    updated_messages = original_messages + [
        {
            "role": "assistant",
            "content": "Please provide force and area."
        }
    ]

    updated = database.update_conversation(
        conversation_id,
        updated_messages
    )

    assert updated is True

    response = client.get(
        f"/api/conversations/{conversation_id}"
    )

    assert response.status_code == 200

    assert (
        response.json()["conversation"]["messages"]
        == updated_messages
    )


def test_delete_conversation(client):
    messages = [
        {
            "role": "user",
            "content": "Explain stress."
        }
    ]

    conversation_id = database.create_conversation(messages)

    response = client.delete(
        f"/api/conversations/{conversation_id}"
    )

    assert response.status_code == 200

    assert response.json()["status"] == "success"

    get_response = client.get(
        f"/api/conversations/{conversation_id}"
    )

    assert get_response.status_code == 404


def test_get_nonexistent_conversation(client):
    response = client.get("/api/conversations/999999")

    assert response.status_code == 404


def test_delete_nonexistent_conversation(client):
    response = client.delete("/api/conversations/999999")

    assert response.status_code == 404

# =========================================
# 18. AI ASSISTANT INPUT TESTS
# =========================================

def test_ai_rejects_empty_messages():

    with pytest.raises(ValueError, match="Please provide a question"):
        ai_assistant.get_ai_response([])


def test_ai_rejects_only_empty_messages():

    messages = [
        {"role": "user", "content": ""},
        {"role": "assistant", "content": "   "}
    ]

    with pytest.raises(ValueError, match="Please provide a question"):
        ai_assistant.get_ai_response(messages)


def test_execute_unknown_tool():

    with pytest.raises(ValueError, match="Unknown calculation tool"):
        ai_assistant.execute_tool(
            "unknown_calculator",
            {}
        )


def test_execute_stress_tool():

    result = ai_assistant.execute_tool(
        "calculate_stress",
        {
            "force": 1000,
            "force_unit": "N",
            "area": 100,
            "area_unit": "mm2"
        }
    )

    assert result["calculator"] == "Stress"
    assert result["result"] == pytest.approx(10)
    assert result["unit"] == "MPa"

def test_ai_returns_successful_response():

    mock_response = MagicMock()
    mock_response.output = []
    mock_response.output_text = "Stress is force divided by area."

    with patch.object(
        ai_assistant.client.responses,
        "create",
        return_value=mock_response
    ) as mock_create:

        messages = [
            {
                "role": "user",
                "content": "Explain stress."
            }
        ]

        result = ai_assistant.get_ai_response(messages)

    assert result["reply"] == "Stress is force divided by area."
    assert result["calculation"] is None

    mock_create.assert_called_once()

def test_ai_executes_stress_calculation_tool():

    # Simulate Groq requesting the stress calculator.

    mock_tool_call = MagicMock()
    mock_tool_call.type = "function_call"
    mock_tool_call.name = "calculate_stress"
    mock_tool_call.arguments = json.dumps({
        "force": 1000,
        "force_unit": "N",
        "area": 100,
        "area_unit": "mm2"
    })
    mock_tool_call.call_id = "test_call_001"

    # First response: Groq requests a calculation.
    first_response = MagicMock()
    first_response.output = [mock_tool_call]
    first_response.output_text = ""

    # Second response: Groq provides the explanation.
    second_response = MagicMock()
    second_response.output = []
    second_response.output_text = "The calculated stress is 10 MPa."

    with patch.object(
        ai_assistant.client.responses,
        "create",
        side_effect=[first_response, second_response]
    ) as mock_create:

        result = ai_assistant.get_ai_response([
            {
                "role": "user",
                "content": "Calculate stress for 1000 N and 100 mm2."
            }
        ])

    assert result["reply"] == "The calculated stress is 10 MPa."
    assert result["calculation"]["calculator"] == "Stress"
    assert result["calculation"]["result"] == pytest.approx(10)
    assert result["calculation"]["unit"] == "MPa"

    assert mock_create.call_count == 2

def test_ai_calculator_rejects_zero_area():

    with pytest.raises(
        ValueError,
        match="Force and area must be greater than zero"
    ):
        ai_assistant.execute_tool(
            "calculate_stress",
            {
                "force": 1000,
                "force_unit": "N",
                "area": 0,
                "area_unit": "mm2"
            }
        )