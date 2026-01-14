# ABOUTME: Column buckling calculations using Euler's critical load theory.
# ABOUTME: Supports various end conditions and cross-section types.

"""
Column Buckling Module
======================

Provides calculations for column buckling analysis based on Euler's
critical load theory and related methods.

Theory Reference:
    - Euler, L. (1744): "De curvis elasticis"
    - Timoshenko & Gere, Theory of Elastic Stability

Units Convention:
    - Length: meters (m)
    - Force: Newtons (N)
    - Stress: Pascals (Pa)
    - Elastic Modulus: Pascals (Pa)
    - Second Moment of Area: m^4
"""

from dataclasses import dataclass
from enum import Enum
from typing import Optional, Tuple
import math


class EndCondition(Enum):
    """
    Column end conditions affecting effective length.

    The effective length factor K relates the actual column length
    to the theoretical pinned-pinned buckling length.
    """
    PINNED_PINNED = "pinned_pinned"       # K = 1.0
    FIXED_FREE = "fixed_free"              # K = 2.0
    FIXED_PINNED = "fixed_pinned"          # K = 0.7
    FIXED_FIXED = "fixed_fixed"            # K = 0.5


# Effective length factors (theoretical values)
K_FACTORS = {
    EndCondition.PINNED_PINNED: 1.0,
    EndCondition.FIXED_FREE: 2.0,
    EndCondition.FIXED_PINNED: 0.7,  # Theoretical 0.699
    EndCondition.FIXED_FIXED: 0.5,
}

# Recommended design values (AISC) - more conservative
K_FACTORS_DESIGN = {
    EndCondition.PINNED_PINNED: 1.0,
    EndCondition.FIXED_FREE: 2.1,   # Conservative for cantilever
    EndCondition.FIXED_PINNED: 0.8,
    EndCondition.FIXED_FIXED: 0.65,
}


@dataclass
class ColumnSection:
    """
    Cross-section properties for column analysis.

    Attributes:
        area: Cross-sectional area (m^2)
        I_min: Minimum second moment of area (m^4)
        r_min: Minimum radius of gyration (m)
    """
    area: float
    I_min: float
    r_min: float

    @classmethod
    def from_dimensions(cls, area: float, I_min: float) -> "ColumnSection":
        """
        Create section from area and moment of inertia.

        Args:
            area: Cross-sectional area (m^2)
            I_min: Minimum second moment of area (m^4)

        Returns:
            ColumnSection with calculated radius of gyration
        """
        r_min = math.sqrt(I_min / area)
        return cls(area=area, I_min=I_min, r_min=r_min)

    @classmethod
    def rectangular(cls, width: float, thickness: float) -> "ColumnSection":
        """
        Create rectangular solid section.

        Args:
            width: Section width (m)
            thickness: Section thickness (m)

        Returns:
            ColumnSection with properties
        """
        area = width * thickness
        # Use minimum I (about the weaker axis)
        I_min = min(
            width * thickness**3 / 12,
            thickness * width**3 / 12
        )
        r_min = math.sqrt(I_min / area)
        return cls(area=area, I_min=I_min, r_min=r_min)

    @classmethod
    def circular(cls, diameter: float) -> "ColumnSection":
        """
        Create circular solid section.

        Args:
            diameter: Section diameter (m)

        Returns:
            ColumnSection with properties
        """
        r = diameter / 2
        area = math.pi * r**2
        I = math.pi * r**4 / 4
        r_gyration = r / 2  # For solid circle: r_g = d/4 = r/2
        return cls(area=area, I_min=I, r_min=r_gyration)

    @classmethod
    def hollow_circular(cls, outer_diameter: float, inner_diameter: float) -> "ColumnSection":
        """
        Create hollow circular (pipe) section.

        Args:
            outer_diameter: Outer diameter (m)
            inner_diameter: Inner diameter (m)

        Returns:
            ColumnSection with properties
        """
        ro = outer_diameter / 2
        ri = inner_diameter / 2
        area = math.pi * (ro**2 - ri**2)
        I = math.pi * (ro**4 - ri**4) / 4
        r_min = math.sqrt(I / area)
        return cls(area=area, I_min=I, r_min=r_min)

    @classmethod
    def w_section(
        cls,
        flange_width: float,
        flange_thickness: float,
        web_height: float,
        web_thickness: float,
    ) -> "ColumnSection":
        """
        Create W-section (wide flange) properties.

        Args:
            flange_width: Width of flanges (m)
            flange_thickness: Thickness of flanges (m)
            web_height: Height of web between flanges (m)
            web_thickness: Thickness of web (m)

        Returns:
            ColumnSection with properties (using minimum I)
        """
        total_height = web_height + 2 * flange_thickness

        # Area
        area = 2 * flange_width * flange_thickness + web_height * web_thickness

        # I about strong axis (x-x)
        I_flanges_xx = 2 * (
            flange_width * flange_thickness**3 / 12 +
            flange_width * flange_thickness * (web_height / 2 + flange_thickness / 2)**2
        )
        I_web_xx = web_thickness * web_height**3 / 12
        I_xx = I_flanges_xx + I_web_xx

        # I about weak axis (y-y)
        I_flanges_yy = 2 * (flange_thickness * flange_width**3 / 12)
        I_web_yy = web_height * web_thickness**3 / 12
        I_yy = I_flanges_yy + I_web_yy

        I_min = min(I_xx, I_yy)
        r_min = math.sqrt(I_min / area)

        return cls(area=area, I_min=I_min, r_min=r_min)


def effective_length_factor(
    end_condition: EndCondition,
    use_design_values: bool = True,
) -> float:
    """
    Get effective length factor K for given end conditions.

    The effective length L_e = K * L, where L is the actual column length.

    Args:
        end_condition: Column end support condition
        use_design_values: If True, use conservative design values (AISC)

    Returns:
        Effective length factor K

    Example:
        >>> effective_length_factor(EndCondition.FIXED_PINNED)
        0.8
        >>> effective_length_factor(EndCondition.FIXED_PINNED, use_design_values=False)
        0.7
    """
    if use_design_values:
        return K_FACTORS_DESIGN[end_condition]
    return K_FACTORS[end_condition]


def slenderness_ratio(
    length: float,
    r_min: float,
    end_condition: EndCondition = EndCondition.PINNED_PINNED,
    use_design_k: bool = True,
) -> float:
    """
    Calculate column slenderness ratio.

    Formula: lambda = K * L / r

    where:
        K = effective length factor
        L = actual column length
        r = minimum radius of gyration

    Args:
        length: Actual column length (m)
        r_min: Minimum radius of gyration (m)
        end_condition: Column end support condition
        use_design_k: Use conservative design K values

    Returns:
        Slenderness ratio (dimensionless)

    Example:
        >>> slenderness_ratio(3.0, 0.05, EndCondition.PINNED_PINNED)
        60.0
    """
    K = effective_length_factor(end_condition, use_design_k)
    return K * length / r_min


def euler_buckling_load(
    length: float,
    E: float,
    I: float,
    end_condition: EndCondition = EndCondition.PINNED_PINNED,
    use_design_k: bool = True,
) -> float:
    """
    Calculate Euler critical buckling load.

    Formula: P_cr = pi^2 * E * I / (K * L)^2

    This is the theoretical elastic buckling load. The column will buckle
    when the applied compressive load reaches this value.

    Args:
        length: Actual column length (m)
        E: Elastic modulus (Pa)
        I: Minimum second moment of area (m^4)
        end_condition: Column end support condition
        use_design_k: Use conservative design K values

    Returns:
        Critical buckling load (N)

    Example:
        >>> # Steel column: E = 200 GPa, I = 8.33e-6 m^4, L = 3 m
        >>> P_cr = euler_buckling_load(3.0, 200e9, 8.33e-6)
        >>> P_cr > 1e6  # Should be over 1 MN
        True
    """
    K = effective_length_factor(end_condition, use_design_k)
    L_effective = K * length
    P_cr = math.pi**2 * E * I / L_effective**2
    return P_cr


def euler_buckling_stress(
    length: float,
    E: float,
    section: ColumnSection,
    end_condition: EndCondition = EndCondition.PINNED_PINNED,
    use_design_k: bool = True,
) -> float:
    """
    Calculate Euler critical buckling stress.

    Formula: sigma_cr = pi^2 * E / (K * L / r)^2 = pi^2 * E / lambda^2

    where lambda is the slenderness ratio.

    Args:
        length: Actual column length (m)
        E: Elastic modulus (Pa)
        section: Column cross-section properties
        end_condition: Column end support condition
        use_design_k: Use conservative design K values

    Returns:
        Critical buckling stress (Pa)

    Example:
        >>> section = ColumnSection.rectangular(0.1, 0.1)
        >>> sigma_cr = euler_buckling_stress(3.0, 200e9, section)
        >>> sigma_cr > 100e6  # Should be significant stress
        True
    """
    lambda_ratio = slenderness_ratio(length, section.r_min, end_condition, use_design_k)

    if lambda_ratio < 1e-10:
        raise ValueError("Slenderness ratio too small - column is too short for buckling")

    sigma_cr = math.pi**2 * E / lambda_ratio**2
    return sigma_cr


def column_capacity_check(
    applied_load: float,
    length: float,
    E: float,
    section: ColumnSection,
    yield_stress: float,
    end_condition: EndCondition = EndCondition.PINNED_PINNED,
    safety_factor: float = 1.67,
) -> Tuple[bool, float, str]:
    """
    Check column capacity considering buckling and yielding.

    Compares applied stress against both:
    1. Euler buckling stress (elastic instability)
    2. Yield stress (material failure)

    The governing mode depends on the slenderness ratio.

    Args:
        applied_load: Axial compressive load (N)
        length: Column length (m)
        E: Elastic modulus (Pa)
        section: Column cross-section properties
        yield_stress: Material yield stress (Pa)
        end_condition: Column end support condition
        safety_factor: Required safety factor

    Returns:
        Tuple of (is_acceptable, utilization_ratio, governing_mode)

    Example:
        >>> section = ColumnSection.rectangular(0.1, 0.1)
        >>> ok, util, mode = column_capacity_check(
        ...     100000, 3.0, 200e9, section, 250e6
        ... )
        >>> ok
        True
    """
    applied_stress = applied_load / section.area
    buckling_stress = euler_buckling_stress(length, E, section, end_condition)

    # Calculate transition slenderness (where buckling = yielding)
    lambda_c = math.pi * math.sqrt(E / yield_stress)
    actual_lambda = slenderness_ratio(length, section.r_min, end_condition)

    # Determine governing stress
    if buckling_stress < yield_stress:
        # Buckling governs (slender column)
        allowable_stress = buckling_stress / safety_factor
        governing_mode = "elastic_buckling"
    else:
        # Yielding governs (stocky column)
        allowable_stress = yield_stress / safety_factor
        governing_mode = "yielding"

    utilization = applied_stress / allowable_stress
    is_acceptable = utilization <= 1.0

    return is_acceptable, utilization, governing_mode


def johnson_parabola_stress(
    length: float,
    E: float,
    section: ColumnSection,
    yield_stress: float,
    end_condition: EndCondition = EndCondition.PINNED_PINNED,
) -> float:
    """
    Calculate critical stress using Johnson's parabola for intermediate columns.

    Johnson's formula applies to columns with slenderness ratio below the
    transition point where Euler buckling stress equals yield stress.

    Formula: sigma_cr = Fy * (1 - (Fy * lambda^2) / (4 * pi^2 * E))

    Args:
        length: Column length (m)
        E: Elastic modulus (Pa)
        section: Column cross-section properties
        yield_stress: Material yield stress (Pa)
        end_condition: Column end support condition

    Returns:
        Critical stress from Johnson's parabola (Pa)

    Note:
        If slenderness ratio is above transition, returns Euler stress instead.
    """
    lambda_ratio = slenderness_ratio(length, section.r_min, end_condition)
    lambda_c = math.pi * math.sqrt(E / yield_stress)  # Transition slenderness

    if lambda_ratio >= lambda_c:
        # Use Euler formula for slender columns
        return euler_buckling_stress(length, E, section, end_condition)
    else:
        # Use Johnson's parabola for intermediate columns
        sigma_cr = yield_stress * (1 - (yield_stress * lambda_ratio**2) / (4 * math.pi**2 * E))
        return sigma_cr
