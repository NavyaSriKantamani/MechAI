import math

# =========================================
# PYTHON CALCULATION FUNCTIONS
# =========================================

def calculate_stress(force, force_unit, area, area_unit):

    if force <= 0 or area <= 0:
        raise ValueError("Force and area must be greater than zero.")

    if force_unit not in ["N", "kN"]:
        raise ValueError("Unsupported force unit.")

    if area_unit not in ["mm2", "m2"]:
        raise ValueError("Unsupported area unit.")

    force_n = force * (1000 if force_unit == "kN" else 1)
    area_mm2 = area * (1000000 if area_unit == "m2" else 1)

    result = force_n / area_mm2

    return {
        "calculator": "Stress",
        "formula": "Stress = Force / Area",
        "substitution": f"{force_n} / {area_mm2}",
        "result": result,
        "unit": "MPa"
    }


def calculate_strain(
    change_length,
    change_length_unit,
    original_length,
    original_length_unit
):

    if change_length <= 0 or original_length <= 0:
        raise ValueError("Lengths must be greater than zero.")

    if change_length_unit not in ["mm", "m"]:
        raise ValueError("Unsupported change length unit.")

    if original_length_unit not in ["mm", "m"]:
        raise ValueError("Unsupported original length unit.")

    change_mm = change_length * (
        1000 if change_length_unit == "m" else 1
    )

    original_mm = original_length * (
        1000 if original_length_unit == "m" else 1
    )

    result = change_mm / original_mm

    return {
        "calculator": "Strain",
        "formula": "Strain = Change in Length / Original Length",
        "substitution": f"{change_mm} / {original_mm}",
        "result": result,
        "percentage": result * 100,
        "unit": "Dimensionless"
    }


def calculate_youngs_modulus(stress, stress_unit, strain):

    if stress <= 0 or strain <= 0:
        raise ValueError("Stress and strain must be greater than zero.")

    if stress_unit not in ["MPa", "GPa"]:
        raise ValueError("Unsupported stress unit.")

    stress_mpa = stress * (
        1000 if stress_unit == "GPa" else 1
    )

    result = stress_mpa / strain

    return {
        "calculator": "Young's Modulus",
        "formula": "Young's Modulus = Stress / Strain",
        "substitution": f"{stress_mpa} / {strain}",
        "result": result,
        "unit": "MPa"
    }


def calculate_factor_of_safety(
    failure_strength,
    failure_strength_unit,
    working_stress,
    working_stress_unit
):

    if failure_strength <= 0 or working_stress <= 0:
        raise ValueError("Strength and stress must be greater than zero.")

    if failure_strength_unit not in ["MPa", "GPa"]:
        raise ValueError("Unsupported failure strength unit.")

    if working_stress_unit not in ["MPa", "GPa"]:
        raise ValueError("Unsupported working stress unit.")

    failure_mpa = failure_strength * (
        1000 if failure_strength_unit == "GPa" else 1
    )

    working_mpa = working_stress * (
        1000 if working_stress_unit == "GPa" else 1
    )

    result = failure_mpa / working_mpa

    return {
        "calculator": "Factor of Safety",
        "formula": "FOS = Failure Strength / Working Stress",
        "substitution": f"{failure_mpa} / {working_mpa}",
        "result": result,
        "unit": "Dimensionless"
    }


def calculate_spring_stiffness(
    force,
    force_unit,
    deflection,
    deflection_unit
):

    if force <= 0 or deflection <= 0:
        raise ValueError("Force and deflection must be greater than zero.")

    if force_unit not in ["N", "kN"]:
        raise ValueError("Unsupported force unit.")

    if deflection_unit not in ["mm", "m"]:
        raise ValueError("Unsupported deflection unit.")

    force_n = force * (
        1000 if force_unit == "kN" else 1
    )

    deflection_mm = deflection * (
        1000 if deflection_unit == "m" else 1
    )

    result = force_n / deflection_mm

    return {
        "calculator": "Spring Stiffness",
        "formula": "Spring Stiffness = Force / Deflection",
        "substitution": f"{force_n} / {deflection_mm}",
        "result": result,
        "unit": "N/mm"
    }


# =========================================
# 6. TORSION CALCULATION FUNCTION
# =========================================

def calculate_torsion(
    torque,
    torque_unit,
    diameter,
    diameter_unit,
    length,
    length_unit,
    shear_modulus,
    shear_modulus_unit
):

    # Validate numerical inputs.

    values = {
        "Torque": torque,
        "Diameter": diameter,
        "Length": length,
        "Shear modulus": shear_modulus
    }

    for name, value in values.items():

        if not math.isfinite(value) or value <= 0:
            raise ValueError(
                f"{name} must be a finite number greater than zero."
            )

    # Validate units.

    if torque_unit not in ["N.m", "kN.m"]:
        raise ValueError("Unsupported torque unit.")

    if diameter_unit not in ["mm", "m"]:
        raise ValueError("Unsupported diameter unit.")

    if length_unit not in ["mm", "m"]:
        raise ValueError("Unsupported length unit.")

    if shear_modulus_unit not in ["MPa", "GPa"]:
        raise ValueError("Unsupported shear modulus unit.")

    # Convert inputs to N-mm-MPa system.

    torque_nmm = torque * (
        1_000_000 if torque_unit == "kN.m" else 1000
    )

    diameter_mm = diameter * (
        1000 if diameter_unit == "m" else 1
    )

    length_mm = length * (
        1000 if length_unit == "m" else 1
    )

    shear_modulus_mpa = shear_modulus * (
        1000 if shear_modulus_unit == "GPa" else 1
    )

    # Calculate polar moment of inertia.

    polar_moment = (
        math.pi * diameter_mm ** 4 / 32
    )

    # Calculate maximum shear stress.

    maximum_shear_stress = (
        torque_nmm * (diameter_mm / 2)
    ) / polar_moment

    # Calculate angle of twist in radians.

    angle_radians = (
        torque_nmm * length_mm
    ) / (
        polar_moment * shear_modulus_mpa
    )

    # Convert angle to degrees.

    angle_degrees = math.degrees(angle_radians)

    # Validate calculation results.

    results = {
        "Polar moment": polar_moment,
        "Maximum shear stress": maximum_shear_stress,
        "Angle in radians": angle_radians,
        "Angle in degrees": angle_degrees
    }

    for name, value in results.items():

        if not math.isfinite(value):
            raise ValueError(
                f"{name} calculation produced an invalid result."
            )

    return {
        "calculator": "Torsion",
        "formula": "J = πd⁴/32, τmax = Tr/J, θ = TL/JG",

        "substitution": (
            f"J = π × {diameter_mm}⁴ / 32; "
            f"τmax = ({torque_nmm} × {diameter_mm / 2}) / {polar_moment}; "
            f"θ = ({torque_nmm} × {length_mm}) / "
            f"({polar_moment} × {shear_modulus_mpa})"
        ),

        # Primary result used by the calculation card.

        "result": maximum_shear_stress,
        "unit": "MPa",

        # Additional torsion results.

        "polar_moment": polar_moment,
        "polar_moment_unit": "mm4",

        "maximum_shear_stress": maximum_shear_stress,
        "maximum_shear_stress_unit": "MPa",

        "angle_radians": angle_radians,
        "angle_degrees": angle_degrees,

        "conversions": [
            {
                "label": "Torque",
                "original": f"{torque} {torque_unit}",
                "converted": f"{torque_nmm} N.mm"
            },
            {
                "label": "Diameter",
                "original": f"{diameter} {diameter_unit}",
                "converted": f"{diameter_mm} mm"
            },
            {
                "label": "Length",
                "original": f"{length} {length_unit}",
                "converted": f"{length_mm} mm"
            },
            {
                "label": "Shear Modulus",
                "original": f"{shear_modulus} {shear_modulus_unit}",
                "converted": f"{shear_modulus_mpa} MPa"
            }
        ],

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
