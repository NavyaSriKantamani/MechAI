
import math
from typing import Literal

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field


router = APIRouter()


# =========================================
# COMMON VALIDATION
# =========================================

PositiveNumber = Field(
    gt=0,
    allow_inf_nan=False
)


def validate_result(result: float) -> float:
    """Ensure that a calculation produces a finite result."""

    if not math.isfinite(result):
        raise HTTPException(
            status_code=422,
            detail="The calculation produced an invalid numerical result."
        )

    return result


# =========================================
# INPUT MODELS
# =========================================

class StressInput(BaseModel):
    force: float = PositiveNumber
    force_unit: Literal["N", "kN"] = "N"

    area: float = PositiveNumber
    area_unit: Literal["mm2", "m2"] = "mm2"


class StrainInput(BaseModel):
    change_length: float = PositiveNumber
    change_length_unit: Literal["mm", "m"] = "mm"

    original_length: float = PositiveNumber
    original_length_unit: Literal["mm", "m"] = "mm"


class YoungsModulusInput(BaseModel):
    stress: float = PositiveNumber
    stress_unit: Literal["MPa", "GPa"] = "MPa"

    strain: float = PositiveNumber


class FactorOfSafetyInput(BaseModel):
    failure_strength: float = PositiveNumber
    failure_strength_unit: Literal["MPa", "GPa"] = "MPa"

    working_stress: float = PositiveNumber
    working_stress_unit: Literal["MPa", "GPa"] = "MPa"


class SpringStiffnessInput(BaseModel):
    force: float = PositiveNumber
    force_unit: Literal["N", "kN"] = "N"

    deflection: float = PositiveNumber
    deflection_unit: Literal["mm", "m"] = "mm"


class TorsionInput(BaseModel):
    torque: float = PositiveNumber
    torque_unit: Literal["N.m", "kN.m"] = "N.m"

    diameter: float = PositiveNumber
    diameter_unit: Literal["mm", "m"] = "mm"

    length: float = PositiveNumber
    length_unit: Literal["mm", "m"] = "mm"

    shear_modulus: float = PositiveNumber
    shear_modulus_unit: Literal["MPa", "GPa"] = "GPa"


# =========================================
# 1. STRESS CALCULATOR
# =========================================

@router.post("/api/calculate/stress")
def calculate_stress(data: StressInput):

    force_n = data.force * (
        1000 if data.force_unit == "kN" else 1
    )

    area_mm2 = data.area * (
        1_000_000 if data.area_unit == "m2" else 1
    )

    result = validate_result(force_n / area_mm2)

    return {
        "calculator": "Stress",
        "formula": "Stress = Force / Area",
        "original_input": {
            "force": data.force,
            "force_unit": data.force_unit,
            "area": data.area,
            "area_unit": data.area_unit
        },
        "conversions": [
            {
                "label": "Force",
                "original": f"{data.force} {data.force_unit}",
                "converted": f"{force_n} N"
            },
            {
                "label": "Area",
                "original": f"{data.area} {data.area_unit}",
                "converted": f"{area_mm2} mm2"
            }
        ],
        "substitution": f"{force_n} / {area_mm2}",
        "result": result,
        "unit": "MPa"
    }


# =========================================
# 2. STRAIN CALCULATOR
# =========================================

@router.post("/api/calculate/strain")
def calculate_strain(data: StrainInput):

    change_length_mm = data.change_length * (
        1000 if data.change_length_unit == "m" else 1
    )

    original_length_mm = data.original_length * (
        1000 if data.original_length_unit == "m" else 1
    )

    result = validate_result(
        change_length_mm / original_length_mm
    )

    return {
        "calculator": "Strain",
        "formula": "Strain = Change in Length / Original Length",
        "conversions": [
            {
                "label": "Change in Length",
                "original": f"{data.change_length} {data.change_length_unit}",
                "converted": f"{change_length_mm} mm"
            },
            {
                "label": "Original Length",
                "original": f"{data.original_length} {data.original_length_unit}",
                "converted": f"{original_length_mm} mm"
            }
        ],
        "substitution": f"{change_length_mm} / {original_length_mm}",
        "result": result,
        "percentage": result * 100,
        "unit": "Dimensionless"
    }


# =========================================
# 3. YOUNG'S MODULUS CALCULATOR
# =========================================

@router.post("/api/calculate/youngs-modulus")
def calculate_youngs_modulus(data: YoungsModulusInput):

    stress_mpa = data.stress * (
        1000 if data.stress_unit == "GPa" else 1
    )

    result = validate_result(
        stress_mpa / data.strain
    )

    return {
        "calculator": "Young's Modulus",
        "formula": "Young's Modulus = Stress / Strain",
        "conversions": [
            {
                "label": "Stress",
                "original": f"{data.stress} {data.stress_unit}",
                "converted": f"{stress_mpa} MPa"
            },
            {
                "label": "Strain",
                "original": str(data.strain),
                "converted": str(data.strain)
            }
        ],
        "substitution": f"{stress_mpa} / {data.strain}",
        "result": result,
        "unit": "MPa"
    }


# =========================================
# 4. FACTOR OF SAFETY CALCULATOR
# =========================================

@router.post("/api/calculate/factor-of-safety")
def calculate_factor_of_safety(data: FactorOfSafetyInput):

    failure_strength_mpa = data.failure_strength * (
        1000 if data.failure_strength_unit == "GPa" else 1
    )

    working_stress_mpa = data.working_stress * (
        1000 if data.working_stress_unit == "GPa" else 1
    )

    result = validate_result(
        failure_strength_mpa / working_stress_mpa
    )

    return {
        "calculator": "Factor of Safety",
        "formula": "FOS = Failure Strength / Working Stress",
        "conversions": [
            {
                "label": "Failure Strength",
                "original": f"{data.failure_strength} {data.failure_strength_unit}",
                "converted": f"{failure_strength_mpa} MPa"
            },
            {
                "label": "Working Stress",
                "original": f"{data.working_stress} {data.working_stress_unit}",
                "converted": f"{working_stress_mpa} MPa"
            }
        ],
        "substitution": f"{failure_strength_mpa} / {working_stress_mpa}",
        "result": result,
        "unit": "Dimensionless"
    }


# =========================================
# 5. SPRING STIFFNESS CALCULATOR
# =========================================

@router.post("/api/calculate/spring-stiffness")
def calculate_spring_stiffness(data: SpringStiffnessInput):

    force_n = data.force * (
        1000 if data.force_unit == "kN" else 1
    )

    deflection_mm = data.deflection * (
        1000 if data.deflection_unit == "m" else 1
    )

    result = validate_result(
        force_n / deflection_mm
    )

    return {
        "calculator": "Spring Stiffness",
        "formula": "Spring Stiffness = Force / Deflection",
        "conversions": [
            {
                "label": "Force",
                "original": f"{data.force} {data.force_unit}",
                "converted": f"{force_n} N"
            },
            {
                "label": "Deflection",
                "original": f"{data.deflection} {data.deflection_unit}",
                "converted": f"{deflection_mm} mm"
            }
        ],
        "substitution": f"{force_n} / {deflection_mm}",
        "result": result,
        "unit": "N/mm"
    }


# =========================================
# 6. TORSION CALCULATOR
# =========================================

@router.post("/api/calculate/torsion")
def calculate_torsion(data: TorsionInput):

    torque_nmm = data.torque * (
        1_000_000 if data.torque_unit == "kN.m" else 1000
    )

    diameter_mm = data.diameter * (
        1000 if data.diameter_unit == "m" else 1
    )

    length_mm = data.length * (
        1000 if data.length_unit == "m" else 1
    )

    shear_modulus_mpa = data.shear_modulus * (
        1000 if data.shear_modulus_unit == "GPa" else 1
    )

    polar_moment = math.pi * diameter_mm ** 4 / 32

    maximum_shear_stress = (
        torque_nmm * (diameter_mm / 2)
    ) / polar_moment

    angle_radians = (
        torque_nmm * length_mm
    ) / (polar_moment * shear_modulus_mpa)

    angle_degrees = math.degrees(angle_radians)

    polar_moment = validate_result(polar_moment)
    maximum_shear_stress = validate_result(maximum_shear_stress)
    angle_radians = validate_result(angle_radians)
    angle_degrees = validate_result(angle_degrees)

    return {
        "calculator": "Torsion",
        "formula": "J = πd⁴/32, τmax = Tr/J, θ = TL/JG",
        "original_input": {
            "torque": data.torque,
            "torque_unit": data.torque_unit,
            "diameter": data.diameter,
            "diameter_unit": data.diameter_unit,
            "length": data.length,
            "length_unit": data.length_unit,
            "shear_modulus": data.shear_modulus,
            "shear_modulus_unit": data.shear_modulus_unit
        },
        "conversions": [
            {
                "label": "Torque",
                "original": f"{data.torque} {data.torque_unit}",
                "converted": f"{torque_nmm} N.mm"
            },
            {
                "label": "Diameter",
                "original": f"{data.diameter} {data.diameter_unit}",
                "converted": f"{diameter_mm} mm"
            },
            {
                "label": "Length",
                "original": f"{data.length} {data.length_unit}",
                "converted": f"{length_mm} mm"
            },
            {
                "label": "Shear Modulus",
                "original": f"{data.shear_modulus} {data.shear_modulus_unit}",
                "converted": f"{shear_modulus_mpa} MPa"
            }
        ],
        "substitution": (
            f"({torque_nmm} × {diameter_mm / 2}) / {polar_moment}"
        ),
        "result": maximum_shear_stress,
        "unit": "MPa",
        "polar_moment": polar_moment,
        "polar_moment_unit": "mm4",
        "maximum_shear_stress": maximum_shear_stress,
        "maximum_shear_stress_unit": "MPa",
        "angle_radians": angle_radians,
        "angle_degrees": angle_degrees,
        "additional_results": {
            "polar_moment": {
                "value": polar_moment,
                "unit": "mm4"
            },
            "maximum_shear_stress": {
                "value": maximum_shear_stress,
                "unit": "MPa"
            },
            "angle_of_twist": {
                "radians": angle_radians,
                "degrees": angle_degrees
            }
        }
    }
