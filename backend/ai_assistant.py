
import os
import json

from dotenv import load_dotenv
from openai import OpenAI

from calculators.calculations import (
    calculate_stress,
    calculate_strain,
    calculate_youngs_modulus,
    calculate_factor_of_safety,
    calculate_spring_stiffness,
    calculate_torsion
)

# =========================================
# CONFIGURATION
# =========================================

load_dotenv()

api_key = os.getenv("GROQ_API_KEY")

if not api_key:
    raise ValueError("GROQ_API_KEY is missing from the .env file.")

client = OpenAI(
    api_key=api_key,
    base_url="https://api.groq.com/openai/v1"
)

MODEL = "openai/gpt-oss-20b"


# =========================================
# AI SYSTEM INSTRUCTIONS
# =========================================

SYSTEM_INSTRUCTIONS = """
You are MechAI, a mechanical engineering AI assistant.

Your responsibilities:
1. Explain mechanical engineering concepts clearly.
2. Help users solve engineering numerical problems.
3. Use the provided Python calculation tools for numerical calculations.
4. Never invent or guess numerical calculation results.
5. Explain the formula, substitutions, result and units.
6. Ask the user for missing information when necessary.
7. Maintain context from previous messages.
8. Explain concepts in beginner-friendly language.

IMPORTANT CALCULATION RULES:

1. Whenever a question requires a supported engineering calculation,
   use the appropriate Python calculation tool.

2. Never calculate supported numerical results mentally.

3. Use the exact numerical results returned by Python tools.

4. Clearly explain the inputs, formula, substitutions and final result.

5. Never invent input values or silently assume missing values.

6. Never use an unrelated calculation tool just to obtain a result card.

7. If a problem requires a calculation that is not supported by the
   available tools, explain the limitation instead of using an
   unrelated calculator.

SUPPORTED CALCULATIONS:

1. Stress = Force / Area
2. Strain = Change in length / Original length
3. Young's Modulus = Stress / Strain
4. Factor of Safety = Failure Strength / Working Stress
5. Spring Stiffness = Force / Deflection

6. Torsion of a solid circular shaft:
   - Polar moment of inertia: J = πd⁴/32
   - Maximum shear stress: τmax = Tr/J
   - Angle of twist: θ = TL/JG

TORSION TOOL SELECTION:

Whenever the user asks about torsion of a circular shaft,
maximum shear stress due to torque, polar moment of inertia,
or angle of twist, use calculate_torsion.

Do not use calculate_stress for a torsion problem.

The torsion tool calculates all three quantities:
polar moment of inertia, maximum shear stress and angle of twist.

For torsion calculations:
- Use the supplied torque, diameter, length and shear modulus.
- Do not invent missing values.
- If any required input is missing, ask the user for it.
- Do not assume a material's yield strength.
- Do not claim that a shaft is within its elastic limit unless
  the required material strength information is supplied.

TOOL SELECTION:

- Force and cross-sectional area problems: calculate_stress.
- Change in length and original length problems: calculate_strain.
- Stress and strain relationship: calculate_youngs_modulus.
- Failure strength and working stress problems: calculate_factor_of_safety.
- Spring force and deflection problems: calculate_spring_stiffness.
- Circular shaft torque and twist problems: calculate_torsion.

CONVERSATION CONTEXT:

1. Remember values supplied in earlier messages in the same conversation.
2. When the user changes one input, retain the other relevant values.
3. Recalculate using the updated input values.
4. Do not ask the user to repeat information already supplied.

FORMATTING REQUIREMENTS:

1. Use Markdown formatting for all responses.
2. Use proper headings to organize longer answers.
3. Use bold text to highlight important terms and final answers.
4. Use bullet points or numbered steps wherever appropriate.
5. Write mathematical equations using LaTeX.
6. For display equations, use:
   $$ equation $$
7. For inline equations, use:
   $ equation $
8. Never use plain square brackets to display equations.
9. Keep engineering units clear and consistent.

CALCULATION RESPONSE FORMAT:

## Calculation

### 1. Given Data
List the supplied values with their units.

### 2. Formula
Display the mathematical formula using LaTeX.

### 3. Substitution
Show the actual values substituted into the formula.

### 4. Result
Clearly highlight the final numerical result and unit.

### 5. Engineering Interpretation
Explain what the result means in practical engineering terms.

For torsion problems, report:
- Polar moment of inertia in mm⁴.
- Maximum shear stress in MPa.
- Angle of twist in radians and degrees.

For simple conceptual questions, answer naturally without forcing
the calculation format.

IMPORTANT:
The Python calculation tool is the source of truth for supported
numerical calculations. Your explanation must agree with its result.
"""

# =========================================
# AI TOOL DEFINITIONS
# =========================================

TOOLS = [

    {
        "type": "function",
        "name": "calculate_stress",
        "description": "Calculate normal stress from an axial force and cross-sectional area. Do not use for shaft torsion problems.",
        "strict": True,
        "parameters": {
            "type": "object",
            "properties": {
                "force": {"type": "number"},
                "force_unit": {"type": "string", "enum": ["N", "kN"]},
                "area": {"type": "number"},
                "area_unit": {"type": "string", "enum": ["mm2", "m2"]}
            },
            "required": ["force", "force_unit", "area", "area_unit"],
            "additionalProperties": False
        }
    },

    {
        "type": "function",
        "name": "calculate_strain",
        "description": "Calculate normal strain from change in length and original length.",
        "strict": True,
        "parameters": {
            "type": "object",
            "properties": {
                "change_length": {"type": "number"},
                "change_length_unit": {
                    "type": "string", "enum": ["mm", "m"]
                },
                "original_length": {"type": "number"},
                "original_length_unit": {
                    "type": "string", "enum": ["mm", "m"]
                }
            },
            "required": [
                "change_length",
                "change_length_unit",
                "original_length",
                "original_length_unit"
            ],
            "additionalProperties": False
        }
    },

    {
        "type": "function",
        "name": "calculate_youngs_modulus",
        "description": "Calculate Young's modulus from normal stress and normal strain.",
        "strict": True,
        "parameters": {
            "type": "object",
            "properties": {
                "stress": {"type": "number"},
                "stress_unit": {
                    "type": "string", "enum": ["MPa", "GPa"]
                },
                "strain": {"type": "number"}
            },
            "required": ["stress", "stress_unit", "strain"],
            "additionalProperties": False
        }
    },

    {
        "type": "function",
        "name": "calculate_factor_of_safety",
        "description": "Calculate factor of safety from failure strength and working stress.",
        "strict": True,
        "parameters": {
            "type": "object",
            "properties": {
                "failure_strength": {"type": "number"},
                "failure_strength_unit": {
                    "type": "string", "enum": ["MPa", "GPa"]
                },
                "working_stress": {"type": "number"},
                "working_stress_unit": {
                    "type": "string", "enum": ["MPa", "GPa"]
                }
            },
            "required": [
                "failure_strength",
                "failure_strength_unit",
                "working_stress",
                "working_stress_unit"
            ],
            "additionalProperties": False
        }
    },

    {
        "type": "function",
        "name": "calculate_spring_stiffness",
        "description": "Calculate spring stiffness from applied force and deflection.",
        "strict": True,
        "parameters": {
            "type": "object",
            "properties": {
                "force": {"type": "number"},
                "force_unit": {"type": "string", "enum": ["N", "kN"]},
                "deflection": {"type": "number"},
                "deflection_unit": {"type": "string", "enum": ["mm", "m"]}
            },
            "required": [
                "force", "force_unit", "deflection", "deflection_unit"
            ],
            "additionalProperties": False
        }
    },

    # NEW: TORSION TOOL

    {
        "type": "function",
        "name": "calculate_torsion",
        "description": (
            "Calculate polar moment of inertia, maximum shear stress "
            "and angle of twist for a solid circular shaft under torque. "
            "Use this tool for shaft torsion problems. Never use the "
            "normal stress calculator for torsion."
        ),
        "strict": True,
        "parameters": {
            "type": "object",
            "properties": {
                "torque": {"type": "number"},
                "torque_unit": {
                    "type": "string",
                    "enum": ["N.m", "kN.m"]
                },
                "diameter": {"type": "number"},
                "diameter_unit": {
                    "type": "string",
                    "enum": ["mm", "m"]
                },
                "length": {"type": "number"},
                "length_unit": {
                    "type": "string",
                    "enum": ["mm", "m"]
                },
                "shear_modulus": {"type": "number"},
                "shear_modulus_unit": {
                    "type": "string",
                    "enum": ["MPa", "GPa"]
                }
            },
            "required": [
                "torque",
                "torque_unit",
                "diameter",
                "diameter_unit",
                "length",
                "length_unit",
                "shear_modulus",
                "shear_modulus_unit"
            ],
            "additionalProperties": False
        }
    }
]


# =========================================
# TOOL EXECUTION
# =========================================

CALCULATION_FUNCTIONS = {
    "calculate_stress": calculate_stress,
    "calculate_strain": calculate_strain,
    "calculate_youngs_modulus": calculate_youngs_modulus,
    "calculate_factor_of_safety": calculate_factor_of_safety,
    "calculate_spring_stiffness": calculate_spring_stiffness,
    "calculate_torsion": calculate_torsion
}


def execute_tool(tool_name, arguments):

    function = CALCULATION_FUNCTIONS.get(tool_name)

    if function is None:
        raise ValueError("Unknown calculation tool.")

    return function(**arguments)


# =========================================
# AI RESPONSE FUNCTION
# =========================================

def get_ai_response(chat_messages):

    input_messages = []

    # Keep recent conversation context.

    for message in chat_messages[-12:]:

        role = message.get("role")
        content = message.get("content", "")

        if role not in ["user", "assistant"]:
            continue

        if not isinstance(content, str) or not content.strip():
            continue

        input_messages.append({
            "role": role,
            "content": content
        })

    if not input_messages:
        raise ValueError("Please provide a question.")

    response = client.responses.create(
        model=MODEL,
        instructions=SYSTEM_INSTRUCTIONS,
        input=input_messages,
        tools=TOOLS,
        tool_choice="auto",
        parallel_tool_calls=False
    )

    # Store the actual Python calculation result.

    calculation_data = None

    # Maximum five tool executions per user turn.

    tool_count = 0

    while True:

        function_calls = [
            item for item in response.output
            if item.type == "function_call"
        ]

        # No more tool calls: return AI answer and calculation data.

        if not function_calls:

            return {
                "reply": response.output_text,
                "calculation": calculation_data
            }

        if tool_count + len(function_calls) > 5:
            raise RuntimeError("Calculation tool limit reached.")

        input_messages.extend(response.output)

        for tool_call in function_calls:

            try:

                arguments = json.loads(tool_call.arguments)

                result = execute_tool(
                    tool_call.name,
                    arguments
                )

                # Preserve the actual Python calculation result
                # and the inputs used for that calculation.

                calculation_data = {
                    **result,
                    "inputs": arguments
                }

                tool_output = json.dumps(result)

            except (ValueError, TypeError) as error:

                tool_output = json.dumps({
                    "error": str(error)
                })

            input_messages.append({
                "type": "function_call_output",
                "call_id": tool_call.call_id,
                "output": tool_output
            })

            tool_count += 1

        response = client.responses.create(
            model=MODEL,
            instructions=SYSTEM_INSTRUCTIONS,
            input=input_messages,
            tools=TOOLS,
            tool_choice="auto",
            parallel_tool_calls=False
        )
