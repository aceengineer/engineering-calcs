# ABOUTME: Plate buckling and stress calculations for structural engineering.
# ABOUTME: Supports various plate configurations and boundary conditions.

"""
Plate Analysis Module
=====================

Provides calculations for plate buckling and stress analysis commonly
used in structural and marine engineering applications.

Theory Reference:
    - Timoshenko & Woinowsky-Krieger, Theory of Plates and Shells
    - Roark's Formulas for Stress and Strain
    - DNV-RP-C201 Buckling Strength of Plated Structures

Units Convention:
    - Length: meters (m)
    - Stress: Pascals (Pa)
    - Elastic Modulus: Pascals (Pa)
"""

from dataclasses import dataclass
from enum import Enum
from typing import Tuple
import math


class PlateEdgeCondition(Enum):
    """
    Plate edge support conditions for buckling analysis.
    """
    ALL_SIMPLY_SUPPORTED = "all_simply_supported"  # SSSS
    ALL_CLAMPED = "all_clamped"                    # CCCC
    LOADED_SIMPLY_CLAMPED_SIDES = "loaded_ss_sides_clamped"  # SCSC
    THREE_SIMPLY_ONE_FREE = "three_ss_one_free"    # SSSF


class LoadingType(Enum):
    """
    Types of plate loading for buckling analysis.
    """
    UNIFORM_COMPRESSION = "uniform_compression"
    IN_PLANE_BENDING = "in_plane_bending"
    SHEAR = "shear"
    COMBINED = "combined"


def plate_buckling_coefficient(
    aspect_ratio: float,
    edge_condition: PlateEdgeCondition = PlateEdgeCondition.ALL_SIMPLY_SUPPORTED,
    loading_type: LoadingType = LoadingType.UNIFORM_COMPRESSION,
    num_half_waves: int = 1,
) -> float:
    """
    Calculate plate buckling coefficient k.

    The buckling coefficient depends on aspect ratio, boundary conditions,
    and loading type. For simply supported plates under uniform compression,
    the classical result is:

    k = (m * b/a + a/(m * b))^2

    where m is the number of half-waves.

    Args:
        aspect_ratio: Plate length/width ratio (a/b)
        edge_condition: Plate boundary conditions
        loading_type: Type of applied loading
        num_half_waves: Number of half-waves in buckled shape

    Returns:
        Buckling coefficient k (dimensionless)

    Example:
        >>> k = plate_buckling_coefficient(1.0)  # Square plate
        >>> abs(k - 4.0) < 0.01
        True
    """
    alpha = aspect_ratio
    m = num_half_waves

    if loading_type == LoadingType.UNIFORM_COMPRESSION:
        if edge_condition == PlateEdgeCondition.ALL_SIMPLY_SUPPORTED:
            # Classical formula: k = (m/alpha + alpha/m)^2
            # For minimum k, optimal m = round(alpha)
            k = (m / alpha + alpha / m) ** 2

            # Find optimal number of half-waves for minimum k
            k_min = k
            for test_m in range(1, int(alpha) + 3):
                k_test = (test_m / alpha + alpha / test_m) ** 2
                if k_test < k_min:
                    k_min = k_test

            return k_min

        elif edge_condition == PlateEdgeCondition.ALL_CLAMPED:
            # Approximate formula for clamped edges
            # k is approximately 6.97 for square plate
            if alpha <= 1.0:
                k = 5.73 + 1.63 / alpha**2
            else:
                k = 5.73 + 1.63 * alpha**2

            return k

        elif edge_condition == PlateEdgeCondition.LOADED_SIMPLY_CLAMPED_SIDES:
            # Loaded edges simply supported, sides clamped
            k = 5.42 + 0.37 / alpha**2 if alpha <= 1.0 else 5.42 + 0.37 * alpha**2
            return k

        elif edge_condition == PlateEdgeCondition.THREE_SIMPLY_ONE_FREE:
            # Three simply supported, one unloaded edge free
            k = 0.425 + (alpha**2) / (math.pi**2) if alpha <= 1.0 else 0.425
            return max(k, 0.425)

    elif loading_type == LoadingType.SHEAR:
        if edge_condition == PlateEdgeCondition.ALL_SIMPLY_SUPPORTED:
            # Shear buckling coefficient
            if alpha <= 1.0:
                k = 5.34 + 4.0 / alpha**2
            else:
                k = 5.34 / alpha**2 + 4.0
            return k

        elif edge_condition == PlateEdgeCondition.ALL_CLAMPED:
            if alpha <= 1.0:
                k = 8.98 + 5.6 / alpha**2
            else:
                k = 8.98 / alpha**2 + 5.6
            return k

    elif loading_type == LoadingType.IN_PLANE_BENDING:
        if edge_condition == PlateEdgeCondition.ALL_SIMPLY_SUPPORTED:
            # Plate under in-plane bending stress
            k = 23.9  # Approximate for long plates
            return k

    # Default fallback
    return 4.0


def plate_buckling_stress(
    thickness: float,
    width: float,
    length: float,
    E: float,
    nu: float,
    edge_condition: PlateEdgeCondition = PlateEdgeCondition.ALL_SIMPLY_SUPPORTED,
    loading_type: LoadingType = LoadingType.UNIFORM_COMPRESSION,
) -> float:
    """
    Calculate plate elastic buckling stress.

    Formula: sigma_cr = k * pi^2 * E / (12 * (1 - nu^2)) * (t/b)^2

    or equivalently:

    sigma_cr = k * pi^2 * D / (b^2 * t)

    where D = E * t^3 / (12 * (1 - nu^2)) is the flexural rigidity.

    Args:
        thickness: Plate thickness (m)
        width: Plate width perpendicular to load (m)
        length: Plate length parallel to load (m)
        E: Elastic modulus (Pa)
        nu: Poisson's ratio (dimensionless)
        edge_condition: Plate boundary conditions
        loading_type: Type of applied loading

    Returns:
        Critical buckling stress (Pa)

    Example:
        >>> # 10mm thick, 500mm wide steel plate
        >>> sigma_cr = plate_buckling_stress(
        ...     0.01, 0.5, 1.0, 200e9, 0.3
        ... )
        >>> sigma_cr > 100e6  # Should be significant
        True
    """
    t = thickness
    b = width
    a = length
    alpha = a / b  # Aspect ratio

    k = plate_buckling_coefficient(alpha, edge_condition, loading_type)

    # Buckling stress formula
    sigma_cr = k * math.pi**2 * E / (12 * (1 - nu**2)) * (t / b)**2

    return sigma_cr


def flat_plate_stress(
    pressure: float,
    width: float,
    length: float,
    thickness: float,
    edge_condition: PlateEdgeCondition = PlateEdgeCondition.ALL_SIMPLY_SUPPORTED,
) -> Tuple[float, float]:
    """
    Calculate maximum stress in a flat plate under uniform pressure.

    Uses plate bending theory with stress coefficients based on
    aspect ratio and edge conditions.

    For simply supported plate:
        sigma_max = beta * p * b^2 / t^2

    where beta depends on aspect ratio (a/b).

    Args:
        pressure: Uniform pressure load (Pa)
        width: Short dimension of plate (m)
        length: Long dimension of plate (m)
        thickness: Plate thickness (m)
        edge_condition: Plate boundary conditions

    Returns:
        Tuple of (max_stress, max_deflection) in (Pa, m)

    Example:
        >>> stress, defl = flat_plate_stress(0.1e6, 0.5, 1.0, 0.02)
        >>> stress > 0
        True
    """
    # Ensure width is the shorter dimension
    b = min(width, length)
    a = max(width, length)
    alpha = a / b
    t = thickness
    p = pressure

    # Stress coefficient (Roark's Table 11.4)
    if edge_condition == PlateEdgeCondition.ALL_SIMPLY_SUPPORTED:
        # Beta coefficients for maximum bending stress
        if alpha <= 1.0:
            beta = 0.2874
        elif alpha <= 1.2:
            beta = 0.3762
        elif alpha <= 1.4:
            beta = 0.4530
        elif alpha <= 1.6:
            beta = 0.5172
        elif alpha <= 1.8:
            beta = 0.5688
        elif alpha <= 2.0:
            beta = 0.6102
        else:
            beta = 0.75  # Approaches 0.75 for infinite strip

        # Deflection coefficient
        if alpha <= 1.0:
            alpha_d = 0.0444
        elif alpha <= 1.5:
            alpha_d = 0.0843
        elif alpha <= 2.0:
            alpha_d = 0.1106
        else:
            alpha_d = 0.1422

    elif edge_condition == PlateEdgeCondition.ALL_CLAMPED:
        if alpha <= 1.0:
            beta = 0.0513
        elif alpha <= 1.5:
            beta = 0.0665
        elif alpha <= 2.0:
            beta = 0.0757
        else:
            beta = 0.0833  # Long plate limit

        if alpha <= 1.0:
            alpha_d = 0.0138
        elif alpha <= 1.5:
            alpha_d = 0.0240
        elif alpha <= 2.0:
            alpha_d = 0.0277
        else:
            alpha_d = 0.0284

    else:
        # Default to simply supported values
        beta = 0.5
        alpha_d = 0.1

    # Maximum bending stress
    sigma_max = beta * p * (b / t)**2

    # Maximum deflection (assuming E = 200 GPa, nu = 0.3 for steel)
    E = 200e9
    nu = 0.3
    D = E * t**3 / (12 * (1 - nu**2))
    w_max = alpha_d * p * b**4 / D

    return sigma_max, w_max


@dataclass
class PlateStrength:
    """
    Results from plate strength calculations.

    Attributes:
        buckling_stress: Elastic buckling stress (Pa)
        slenderness: Plate slenderness parameter (dimensionless)
        reduction_factor: Buckling reduction factor (dimensionless)
        ultimate_stress: Ultimate plate stress capacity (Pa)
    """
    buckling_stress: float
    slenderness: float
    reduction_factor: float
    ultimate_stress: float


def dnv_plate_buckling(
    thickness: float,
    width: float,
    length: float,
    E: float,
    yield_stress: float,
    nu: float = 0.3,
) -> PlateStrength:
    """
    Calculate plate buckling strength per DNV-RP-C201 methodology.

    DNV uses a reduction factor approach that accounts for both elastic
    buckling and material yielding.

    The plate slenderness is defined as:
        lambda_p = sqrt(f_y / sigma_E)

    where sigma_E is the elastic buckling stress.

    The reduction factor is:
        rho = 1.0                           if lambda_p <= 0.673
        rho = (1 - 0.22/lambda_p)/lambda_p  if lambda_p > 0.673

    Args:
        thickness: Plate thickness (m)
        width: Plate width (m)
        length: Plate length (m)
        E: Elastic modulus (Pa)
        yield_stress: Material yield stress (Pa)
        nu: Poisson's ratio

    Returns:
        PlateStrength with buckling parameters

    Example:
        >>> result = dnv_plate_buckling(0.012, 0.4, 0.8, 200e9, 355e6)
        >>> 0 < result.reduction_factor <= 1.0
        True
    """
    # Calculate elastic buckling stress
    sigma_E = plate_buckling_stress(
        thickness, width, length, E, nu,
        edge_condition=PlateEdgeCondition.ALL_SIMPLY_SUPPORTED,
        loading_type=LoadingType.UNIFORM_COMPRESSION,
    )

    # Plate slenderness
    lambda_p = math.sqrt(yield_stress / sigma_E)

    # Reduction factor (Winter formula variant)
    if lambda_p <= 0.673:
        rho = 1.0
    else:
        rho = (1.0 - 0.22 / lambda_p) / lambda_p
        rho = min(rho, 1.0)

    # Ultimate stress capacity
    sigma_u = rho * yield_stress

    return PlateStrength(
        buckling_stress=sigma_E,
        slenderness=lambda_p,
        reduction_factor=rho,
        ultimate_stress=sigma_u,
    )


def stiffened_plate_effective_width(
    thickness: float,
    stiffener_spacing: float,
    E: float,
    yield_stress: float,
    applied_stress: float,
    nu: float = 0.3,
) -> float:
    """
    Calculate effective width of plate between stiffeners.

    For stiffened panels, the effective width concept accounts for
    post-buckling strength by reducing the plate width used in
    stress calculations.

    Args:
        thickness: Plate thickness (m)
        stiffener_spacing: Spacing between stiffeners (m)
        E: Elastic modulus (Pa)
        yield_stress: Material yield stress (Pa)
        applied_stress: Applied compressive stress (Pa)
        nu: Poisson's ratio

    Returns:
        Effective width as fraction of actual width (dimensionless)

    Example:
        >>> b_eff = stiffened_plate_effective_width(
        ...     0.012, 0.6, 200e9, 355e6, 150e6
        ... )
        >>> 0 < b_eff <= 1.0
        True
    """
    t = thickness
    b = stiffener_spacing

    # Plate slenderness parameter
    # beta = (b/t) * sqrt(sigma_y / E)
    beta = (b / t) * math.sqrt(yield_stress / E)

    # Effective width ratio (based on Faulkner's formula)
    if beta <= 1.0:
        b_eff_ratio = 1.0
    else:
        b_eff_ratio = (2.0 / beta) - (1.0 / beta**2)
        b_eff_ratio = max(b_eff_ratio, 0.0)
        b_eff_ratio = min(b_eff_ratio, 1.0)

    return b_eff_ratio
