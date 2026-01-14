# ABOUTME: ASME pressure vessel thickness and pressure calculations.
# ABOUTME: Based on ASME BPVC Section VIII Division 1 formulas.

"""
ASME Pressure Vessel Module
===========================

Provides calculations for pressure vessel design per ASME Boiler and
Pressure Vessel Code (BPVC) Section VIII, Division 1.

This module covers:
    - Cylindrical and spherical shells under internal pressure
    - Various head types (ellipsoidal, hemispherical, torispherical, flat)
    - Maximum allowable working pressure
    - Hydrostatic test pressure requirements

Reference:
    ASME BPVC Section VIII, Division 1
    Rules for Construction of Pressure Vessels

Units Convention:
    - Pressure: Pascals (Pa) or MPa
    - Length: meters (m) or millimeters (mm)
    - Stress: Pascals (Pa) or MPa

Note:
    These calculations provide thickness estimates. Actual vessel design
    requires consideration of additional factors including corrosion
    allowance, weld joint efficiency, manufacturing tolerances, and
    nozzle reinforcement.
"""

from dataclasses import dataclass, field
from enum import Enum
from typing import Optional, Tuple, Dict
import math


class HeadType(Enum):
    """Pressure vessel head types."""
    HEMISPHERICAL = "hemispherical"
    ELLIPSOIDAL_2_1 = "ellipsoidal_2_1"  # 2:1 ratio
    TORISPHERICAL = "torispherical"      # ASME F&D
    FLAT = "flat"


def cylindrical_shell_thickness(
    pressure: float,
    inner_radius: float,
    allowable_stress: float,
    joint_efficiency: float = 1.0,
    corrosion_allowance: float = 0.0,
) -> Tuple[float, str]:
    """
    Calculate minimum required thickness for cylindrical shell.

    ASME Section VIII, Div. 1, UG-27

    For circumferential stress (longitudinal joints):
        t = P * R / (S * E - 0.6 * P)

    For longitudinal stress (circumferential joints):
        t = P * R / (2 * S * E + 0.4 * P)

    The larger value governs.

    Applicability:
        - t <= R/2 (thin-wall approximation)
        - P <= 0.385 * S * E

    Args:
        pressure: Internal design pressure (Pa)
        inner_radius: Inside radius of shell (m)
        allowable_stress: Maximum allowable stress (Pa)
        joint_efficiency: Weld joint efficiency (0.0-1.0)
        corrosion_allowance: Additional thickness for corrosion (m)

    Returns:
        Tuple of (required_thickness, governing_stress_type) in (m, str)

    Example:
        >>> t, mode = cylindrical_shell_thickness(1e6, 0.5, 137e6, 0.85)
        >>> t > 0.003  # Should need several mm
        True
    """
    P = pressure
    R = inner_radius
    S = allowable_stress
    E = joint_efficiency

    # Check applicability
    if P > 0.385 * S * E:
        raise ValueError(
            f"Pressure {P/1e6:.2f} MPa exceeds limit for thin-wall formula. "
            f"Maximum: {0.385 * S * E / 1e6:.2f} MPa. "
            "Use Division 2 or thick-wall analysis."
        )

    # Circumferential stress (longitudinal joints) - usually governs
    t_circ = P * R / (S * E - 0.6 * P)

    # Longitudinal stress (circumferential joints)
    t_long = P * R / (2 * S * E + 0.4 * P)

    if t_circ >= t_long:
        t_calc = t_circ
        governing = "circumferential"
    else:
        t_calc = t_long
        governing = "longitudinal"

    # Add corrosion allowance
    t_required = t_calc + corrosion_allowance

    # Check thin-wall assumption
    if t_required > R / 2:
        raise ValueError(
            f"Calculated thickness {t_required*1000:.1f} mm exceeds R/2 = {R*1000/2:.1f} mm. "
            "Thin-wall formula not applicable. Use thick-wall analysis."
        )

    return t_required, governing


def spherical_shell_thickness(
    pressure: float,
    inner_radius: float,
    allowable_stress: float,
    joint_efficiency: float = 1.0,
    corrosion_allowance: float = 0.0,
) -> float:
    """
    Calculate minimum required thickness for spherical shell.

    ASME Section VIII, Div. 1, UG-27

    Formula: t = P * R / (2 * S * E - 0.2 * P)

    Applicability:
        - t <= 0.356 * R
        - P <= 0.665 * S * E

    Args:
        pressure: Internal design pressure (Pa)
        inner_radius: Inside radius of shell (m)
        allowable_stress: Maximum allowable stress (Pa)
        joint_efficiency: Weld joint efficiency (0.0-1.0)
        corrosion_allowance: Additional thickness for corrosion (m)

    Returns:
        Required thickness (m)

    Example:
        >>> t = spherical_shell_thickness(2e6, 1.0, 137e6, 0.85)
        >>> t > 0.005
        True
    """
    P = pressure
    R = inner_radius
    S = allowable_stress
    E = joint_efficiency

    if P > 0.665 * S * E:
        raise ValueError(
            f"Pressure {P/1e6:.2f} MPa exceeds limit for thin-wall formula. "
            "Use Division 2 or thick-wall analysis."
        )

    t_calc = P * R / (2 * S * E - 0.2 * P)
    t_required = t_calc + corrosion_allowance

    if t_required > 0.356 * R:
        raise ValueError("Calculated thickness exceeds applicability limit.")

    return t_required


def ellipsoidal_head_thickness(
    pressure: float,
    inner_diameter: float,
    allowable_stress: float,
    joint_efficiency: float = 1.0,
    corrosion_allowance: float = 0.0,
    aspect_ratio: float = 2.0,
) -> float:
    """
    Calculate minimum required thickness for ellipsoidal head.

    ASME Section VIII, Div. 1, UG-32(d)

    For standard 2:1 ellipsoidal head (D/2h = 2):
        t = P * D / (2 * S * E - 0.2 * P)

    For other ratios:
        K = (1/6) * [2 + (D/2h)^2]
        t = P * D * K / (2 * S * E - 0.2 * P)

    Args:
        pressure: Internal design pressure (Pa)
        inner_diameter: Inside diameter of head (m)
        allowable_stress: Maximum allowable stress (Pa)
        joint_efficiency: Weld joint efficiency (0.0-1.0)
        corrosion_allowance: Additional thickness for corrosion (m)
        aspect_ratio: D/2h ratio (2.0 for standard 2:1 head)

    Returns:
        Required thickness (m)

    Example:
        >>> t = ellipsoidal_head_thickness(1.5e6, 1.0, 137e6, 0.85)
        >>> t > 0.004
        True
    """
    P = pressure
    D = inner_diameter
    S = allowable_stress
    E = joint_efficiency

    # K factor for ellipsoidal head
    K = (1/6) * (2 + aspect_ratio**2)

    t_calc = P * D * K / (2 * S * E - 0.2 * P)
    t_required = t_calc + corrosion_allowance

    return t_required


def hemispherical_head_thickness(
    pressure: float,
    inner_radius: float,
    allowable_stress: float,
    joint_efficiency: float = 1.0,
    corrosion_allowance: float = 0.0,
) -> float:
    """
    Calculate minimum required thickness for hemispherical head.

    Same formula as spherical shell (UG-27):
        t = P * R / (2 * S * E - 0.2 * P)

    Hemispherical heads are the most efficient shape but most expensive
    to fabricate.

    Args:
        pressure: Internal design pressure (Pa)
        inner_radius: Inside radius of head (m)
        allowable_stress: Maximum allowable stress (Pa)
        joint_efficiency: Weld joint efficiency (0.0-1.0)
        corrosion_allowance: Additional thickness for corrosion (m)

    Returns:
        Required thickness (m)
    """
    return spherical_shell_thickness(
        pressure, inner_radius, allowable_stress,
        joint_efficiency, corrosion_allowance
    )


def torispherical_head_thickness(
    pressure: float,
    inner_diameter: float,
    allowable_stress: float,
    joint_efficiency: float = 1.0,
    corrosion_allowance: float = 0.0,
    crown_radius_ratio: float = 1.0,
    knuckle_radius_ratio: float = 0.06,
) -> float:
    """
    Calculate minimum required thickness for torispherical head.

    ASME Section VIII, Div. 1, UG-32(e) (ASME Flanged and Dished)

    Standard ASME F&D head has:
        - Crown radius L = D (L/D = 1.0)
        - Knuckle radius r = 0.06D (r/D = 0.06)

    Formula: t = P * L * M / (2 * S * E - 0.2 * P)

    where M = (1/4) * [3 + sqrt(L/r)]

    Args:
        pressure: Internal design pressure (Pa)
        inner_diameter: Inside diameter of head (m)
        allowable_stress: Maximum allowable stress (Pa)
        joint_efficiency: Weld joint efficiency (0.0-1.0)
        corrosion_allowance: Additional thickness for corrosion (m)
        crown_radius_ratio: L/D ratio (1.0 for standard)
        knuckle_radius_ratio: r/D ratio (0.06 for standard)

    Returns:
        Required thickness (m)

    Example:
        >>> t = torispherical_head_thickness(1e6, 1.0, 137e6, 0.85)
        >>> t > 0.003
        True
    """
    P = pressure
    D = inner_diameter
    S = allowable_stress
    E = joint_efficiency

    L = crown_radius_ratio * D
    r = knuckle_radius_ratio * D

    # Stress intensification factor
    M = 0.25 * (3 + math.sqrt(L / r))

    t_calc = P * L * M / (2 * S * E - 0.2 * P)
    t_required = t_calc + corrosion_allowance

    return t_required


def flat_head_thickness(
    pressure: float,
    diameter: float,
    allowable_stress: float,
    attachment_factor: float = 0.33,
    joint_efficiency: float = 1.0,
    corrosion_allowance: float = 0.0,
) -> float:
    """
    Calculate minimum required thickness for flat head/cover.

    ASME Section VIII, Div. 1, UG-34

    Formula: t = d * sqrt(C * P / (S * E))

    where C is attachment factor depending on edge condition:
        - C = 0.33: Welded, full penetration, no fillet
        - C = 0.25: Integral with shell
        - C = 0.3: Corner welded
        - C = 0.5: Bolted, gasket inside bolt circle

    Args:
        pressure: Internal design pressure (Pa)
        diameter: Inside diameter of flat head (m)
        allowable_stress: Maximum allowable stress (Pa)
        attachment_factor: C factor for edge condition
        joint_efficiency: Weld joint efficiency (0.0-1.0)
        corrosion_allowance: Additional thickness for corrosion (m)

    Returns:
        Required thickness (m)

    Example:
        >>> t = flat_head_thickness(1e6, 0.5, 137e6, 0.33)
        >>> t > 0.01
        True
    """
    P = pressure
    d = diameter
    S = allowable_stress
    E = joint_efficiency
    C = attachment_factor

    t_calc = d * math.sqrt(C * P / (S * E))
    t_required = t_calc + corrosion_allowance

    return t_required


def maximum_allowable_working_pressure(
    actual_thickness: float,
    inner_radius: float,
    allowable_stress: float,
    joint_efficiency: float = 1.0,
    corrosion_allowance: float = 0.0,
    vessel_type: str = "cylindrical",
) -> float:
    """
    Calculate maximum allowable working pressure (MAWP) for existing vessel.

    This is the inverse calculation - given actual thickness, find
    maximum allowable pressure.

    For cylindrical shell:
        P = S * E * t / (R + 0.6 * t)

    For spherical shell:
        P = 2 * S * E * t / (R + 0.2 * t)

    Args:
        actual_thickness: Actual wall thickness (m)
        inner_radius: Inside radius (m)
        allowable_stress: Maximum allowable stress at design temperature (Pa)
        joint_efficiency: Weld joint efficiency (0.0-1.0)
        corrosion_allowance: Thickness lost to corrosion (m)
        vessel_type: "cylindrical" or "spherical"

    Returns:
        Maximum allowable working pressure (Pa)

    Example:
        >>> P = maximum_allowable_working_pressure(0.01, 0.5, 137e6, 0.85)
        >>> P > 2e6
        True
    """
    # Effective thickness after corrosion
    t = actual_thickness - corrosion_allowance
    if t <= 0:
        raise ValueError("Effective thickness after corrosion is zero or negative")

    R = inner_radius
    S = allowable_stress
    E = joint_efficiency

    if vessel_type == "cylindrical":
        P = S * E * t / (R + 0.6 * t)
    elif vessel_type == "spherical":
        P = 2 * S * E * t / (R + 0.2 * t)
    else:
        raise ValueError(f"Unknown vessel type: {vessel_type}")

    return P


def hydrostatic_test_pressure(
    design_pressure: float,
    allowable_stress_ambient: float,
    allowable_stress_design: float,
) -> float:
    """
    Calculate required hydrostatic test pressure.

    ASME Section VIII, Div. 1, UG-99

    Formula: P_test = 1.3 * P_design * (S_ambient / S_design)

    The test pressure shall be at least 1.3 times the MAWP, adjusted
    for the ratio of allowable stress at ambient temperature to
    allowable stress at design temperature.

    Args:
        design_pressure: Design/operating pressure (Pa)
        allowable_stress_ambient: Allowable stress at test temperature (Pa)
        allowable_stress_design: Allowable stress at design temperature (Pa)

    Returns:
        Required hydrostatic test pressure (Pa)

    Example:
        >>> P_test = hydrostatic_test_pressure(1e6, 137e6, 120e6)
        >>> P_test > 1.3e6
        True
    """
    stress_ratio = allowable_stress_ambient / allowable_stress_design
    P_test = 1.3 * design_pressure * stress_ratio
    return P_test


@dataclass
class PressureVesselDesign:
    """
    Complete pressure vessel design calculations.

    Provides methods for designing a pressure vessel with cylindrical
    shell and various head types.

    Attributes:
        design_pressure: Internal design pressure (Pa)
        design_temperature: Design temperature (K or degC)
        inner_diameter: Inside diameter (m)
        allowable_stress: Maximum allowable stress (Pa)
        joint_efficiency: Weld joint efficiency (0.0-1.0)
        corrosion_allowance: Additional thickness for corrosion (m)
        head_type: Type of vessel heads

    Example:
        >>> vessel = PressureVesselDesign(
        ...     design_pressure=1.5e6,
        ...     design_temperature=150,
        ...     inner_diameter=1.0,
        ...     allowable_stress=137e6,
        ...     joint_efficiency=0.85,
        ...     corrosion_allowance=0.003,
        ... )
        >>> results = vessel.calculate_thicknesses()
        >>> results['shell'] > 0
        True
    """
    design_pressure: float
    design_temperature: float
    inner_diameter: float
    allowable_stress: float
    joint_efficiency: float = 1.0
    corrosion_allowance: float = 0.0
    head_type: HeadType = HeadType.ELLIPSOIDAL_2_1

    def calculate_thicknesses(self) -> Dict[str, float]:
        """
        Calculate required thicknesses for shell and heads.

        Returns:
            Dictionary with 'shell', 'head' thicknesses and other parameters
        """
        R = self.inner_diameter / 2

        # Shell thickness
        t_shell, governing = cylindrical_shell_thickness(
            self.design_pressure,
            R,
            self.allowable_stress,
            self.joint_efficiency,
            self.corrosion_allowance,
        )

        # Head thickness
        if self.head_type == HeadType.HEMISPHERICAL:
            t_head = hemispherical_head_thickness(
                self.design_pressure,
                R,
                self.allowable_stress,
                self.joint_efficiency,
                self.corrosion_allowance,
            )
        elif self.head_type == HeadType.ELLIPSOIDAL_2_1:
            t_head = ellipsoidal_head_thickness(
                self.design_pressure,
                self.inner_diameter,
                self.allowable_stress,
                self.joint_efficiency,
                self.corrosion_allowance,
            )
        elif self.head_type == HeadType.TORISPHERICAL:
            t_head = torispherical_head_thickness(
                self.design_pressure,
                self.inner_diameter,
                self.allowable_stress,
                self.joint_efficiency,
                self.corrosion_allowance,
            )
        elif self.head_type == HeadType.FLAT:
            t_head = flat_head_thickness(
                self.design_pressure,
                self.inner_diameter,
                self.allowable_stress,
                0.33,  # Typical attachment factor
                self.joint_efficiency,
                self.corrosion_allowance,
            )
        else:
            raise ValueError(f"Unknown head type: {self.head_type}")

        return {
            'shell': t_shell,
            'head': t_head,
            'governing_stress': governing,
            'head_type': self.head_type.value,
        }

    def calculate_mawp(self, actual_shell_thickness: float) -> float:
        """
        Calculate MAWP for given actual shell thickness.

        Args:
            actual_shell_thickness: Actual wall thickness (m)

        Returns:
            Maximum allowable working pressure (Pa)
        """
        R = self.inner_diameter / 2
        return maximum_allowable_working_pressure(
            actual_shell_thickness,
            R,
            self.allowable_stress,
            self.joint_efficiency,
            self.corrosion_allowance,
        )

    def weight_estimate(
        self,
        shell_length: float,
        material_density: float = 7850.0,
    ) -> Dict[str, float]:
        """
        Estimate vessel weight.

        Args:
            shell_length: Length of cylindrical section (m)
            material_density: Material density (kg/m^3), default steel

        Returns:
            Dictionary with component and total weights (kg)
        """
        thicknesses = self.calculate_thicknesses()
        t_shell = thicknesses['shell']
        t_head = thicknesses['head']

        R_inner = self.inner_diameter / 2
        R_outer_shell = R_inner + t_shell

        # Shell volume
        V_shell = math.pi * (R_outer_shell**2 - R_inner**2) * shell_length

        # Head volume (approximate)
        if self.head_type == HeadType.HEMISPHERICAL:
            # Hemisphere
            R_outer_head = R_inner + t_head
            V_head = (2/3) * math.pi * (R_outer_head**3 - R_inner**3)
        elif self.head_type in [HeadType.ELLIPSOIDAL_2_1, HeadType.TORISPHERICAL]:
            # Approximate as dished
            V_head = 0.5 * math.pi * R_inner**2 * t_head * 1.5  # Rough estimate
        else:
            V_head = math.pi * R_inner**2 * t_head

        # Total for 2 heads
        V_heads_total = 2 * V_head

        W_shell = V_shell * material_density
        W_heads = V_heads_total * material_density
        W_total = W_shell + W_heads

        return {
            'shell_weight': W_shell,
            'heads_weight': W_heads,
            'total_weight': W_total,
            'shell_volume': V_shell,
            'heads_volume': V_heads_total,
        }
