# ABOUTME: Hydrostatics calculations for marine and offshore applications.
# ABOUTME: Includes buoyancy, displacement, and stability calculations.

"""
Hydrostatics Module
===================

Provides calculations for hydrostatic analysis of floating structures
and submerged objects.

Theory Reference:
    - Rawson & Tupper, Basic Ship Theory
    - Lewis, Principles of Naval Architecture
    - DNV-OS-C301 Stability and Watertight Integrity

Units Convention:
    - Length: meters (m)
    - Mass: kilograms (kg)
    - Force: Newtons (N)
    - Density: kg/m^3
    - Volume: m^3
"""

from dataclasses import dataclass
from typing import Optional, Tuple, List
import math


# Standard constants
G = 9.81  # Gravitational acceleration (m/s^2)
RHO_SEAWATER = 1025.0  # Seawater density (kg/m^3)
RHO_FRESHWATER = 1000.0  # Freshwater density (kg/m^3)


def hydrostatic_pressure(
    depth: float,
    rho: float = RHO_SEAWATER,
    include_atmospheric: bool = False,
) -> float:
    """
    Calculate hydrostatic pressure at a given depth.

    Formula: P = rho * g * h (+ P_atm if included)

    Args:
        depth: Depth below water surface (m), positive downward
        rho: Water density (kg/m^3)
        include_atmospheric: Add atmospheric pressure (101325 Pa)

    Returns:
        Hydrostatic pressure (Pa)

    Example:
        >>> P = hydrostatic_pressure(10.0)
        >>> abs(P - 100552.5) < 1.0  # ~1 bar per 10m
        True
    """
    P_hydro = rho * G * depth

    if include_atmospheric:
        P_atm = 101325.0  # Pa
        return P_hydro + P_atm

    return P_hydro


def buoyancy_force(
    volume: float,
    rho: float = RHO_SEAWATER,
) -> float:
    """
    Calculate buoyancy force on a submerged volume.

    Archimedes' principle: F_b = rho * g * V

    Args:
        volume: Displaced volume (m^3)
        rho: Water density (kg/m^3)

    Returns:
        Buoyancy force (N), positive upward

    Example:
        >>> F = buoyancy_force(100.0)
        >>> F > 1e6  # 100 m^3 displaces ~100 tonnes
        True
    """
    return rho * G * volume


def submerged_volume(
    mass: float,
    rho: float = RHO_SEAWATER,
) -> float:
    """
    Calculate required displaced volume for flotation equilibrium.

    At equilibrium: mass * g = rho * g * V
    Therefore: V = mass / rho

    Args:
        mass: Object mass (kg)
        rho: Water density (kg/m^3)

    Returns:
        Required submerged volume (m^3)

    Example:
        >>> V = submerged_volume(1025.0)  # 1025 kg
        >>> abs(V - 1.0) < 0.01  # 1 m^3 in seawater
        True
    """
    return mass / rho


def vessel_displacement(
    length: float,
    beam: float,
    draft: float,
    block_coefficient: float = 0.7,
    rho: float = RHO_SEAWATER,
) -> Tuple[float, float]:
    """
    Calculate vessel displacement from principal dimensions.

    Volume: V = L * B * T * Cb
    Displacement: Delta = rho * V

    where Cb is the block coefficient (ratio of actual volume to
    rectangular prism L * B * T).

    Typical Cb values:
        - Tanker: 0.80 - 0.85
        - Bulk carrier: 0.75 - 0.82
        - Container ship: 0.60 - 0.70
        - Naval vessel: 0.45 - 0.55
        - Yacht: 0.35 - 0.45

    Args:
        length: Length at waterline (m)
        beam: Beam at waterline (m)
        draft: Draft (m)
        block_coefficient: Hull block coefficient (dimensionless)
        rho: Water density (kg/m^3)

    Returns:
        Tuple of (volume, displacement_mass) in (m^3, kg)

    Example:
        >>> V, Delta = vessel_displacement(100, 20, 5, 0.7)
        >>> V > 5000  # Should be 7000 m^3
        True
    """
    volume = length * beam * draft * block_coefficient
    displacement = rho * volume

    return volume, displacement


@dataclass
class VesselHydrostatics:
    """
    Complete hydrostatic properties of a floating vessel.

    Attributes:
        displacement: Displacement mass (kg)
        volume: Displaced volume (m^3)
        LCB: Longitudinal center of buoyancy from midship (m)
        VCB: Vertical center of buoyancy above keel (m)
        TCB: Transverse center of buoyancy from centerline (m)
        BM_T: Transverse metacentric radius (m)
        BM_L: Longitudinal metacentric radius (m)
        KM_T: Height of transverse metacentre above keel (m)
        KM_L: Height of longitudinal metacentre above keel (m)
        TPC: Tonnes per centimeter immersion (tonnes/cm)
        MTC: Moment to change trim 1 cm (tonne-m/cm)
        waterplane_area: Waterplane area (m^2)
    """
    displacement: float
    volume: float
    LCB: float
    VCB: float
    TCB: float
    BM_T: float
    BM_L: float
    KM_T: float
    KM_L: float
    TPC: float
    MTC: float
    waterplane_area: float


def metacentric_height(
    KG: float,
    KM: float,
) -> float:
    """
    Calculate metacentric height GM.

    GM = KM - KG

    where:
        KG = Height of center of gravity above keel
        KM = Height of metacentre above keel

    Positive GM indicates initial stability. Larger GM means stiffer
    vessel (faster roll period) but more uncomfortable motion.

    Typical GM values:
        - Large tanker: 0.5 - 2.0 m
        - Container ship: 1.0 - 2.5 m
        - Naval vessel: 0.8 - 1.5 m
        - Offshore platform: 3.0 - 10.0 m

    Args:
        KG: Height of center of gravity above keel (m)
        KM: Height of metacentre above keel (m)

    Returns:
        Metacentric height GM (m)

    Example:
        >>> GM = metacentric_height(5.0, 7.0)
        >>> GM
        2.0
    """
    return KM - KG


def bm_rectangular_barge(
    beam: float,
    length: float,
    draft: float,
) -> Tuple[float, float]:
    """
    Calculate metacentric radius for rectangular barge.

    For rectangular section:
        I_T = L * B^3 / 12  (transverse)
        I_L = B * L^3 / 12  (longitudinal)
        V = L * B * T

        BM = I / V

    Args:
        beam: Barge beam (m)
        length: Barge length (m)
        draft: Barge draft (m)

    Returns:
        Tuple of (BM_transverse, BM_longitudinal) in meters

    Example:
        >>> BM_T, BM_L = bm_rectangular_barge(20, 100, 5)
        >>> BM_T > 0
        True
    """
    V = length * beam * draft

    I_T = length * beam**3 / 12
    I_L = beam * length**3 / 12

    BM_T = I_T / V
    BM_L = I_L / V

    return BM_T, BM_L


def kb_rectangular_barge(draft: float) -> float:
    """
    Calculate height of center of buoyancy above keel for rectangular section.

    For rectangular (uniform) section:
        KB = T / 2

    Args:
        draft: Barge draft (m)

    Returns:
        KB height (m)
    """
    return draft / 2


def tonnes_per_cm_immersion(
    waterplane_area: float,
    rho: float = RHO_SEAWATER,
) -> float:
    """
    Calculate tonnes per centimeter immersion (TPC).

    TPC is the mass required to change draft by 1 cm.

    Formula: TPC = rho * Aw / 100 / 1000

    where Aw is waterplane area in m^2.

    Args:
        waterplane_area: Waterplane area (m^2)
        rho: Water density (kg/m^3)

    Returns:
        TPC (tonnes/cm)

    Example:
        >>> TPC = tonnes_per_cm_immersion(2000)  # 2000 m^2
        >>> TPC > 15  # Should be ~20.5 tonnes/cm
        True
    """
    # Convert: kg/m * m^2 * (1m/100cm) * (1 tonne/1000 kg)
    return rho * waterplane_area / 100 / 1000


def moment_to_change_trim(
    waterplane_area: float,
    length: float,
    GML: float,
    displacement: float,
) -> float:
    """
    Calculate moment to change trim 1 cm (MTC or MCT).

    MTC = Delta * GML / (100 * L)

    where Delta is displacement in tonnes.

    Args:
        waterplane_area: Waterplane area (m^2)
        length: Length between perpendiculars (m)
        GML: Longitudinal metacentric height (m)
        displacement: Displacement (kg)

    Returns:
        MTC (tonne-m per cm of trim)
    """
    displacement_tonnes = displacement / 1000
    MTC = displacement_tonnes * GML / (100 * length)
    return MTC


def righting_arm_small_angle(
    GM: float,
    heel_angle_deg: float,
) -> float:
    """
    Calculate righting arm GZ for small heel angles.

    For small angles (< 15 degrees):
        GZ = GM * sin(phi)

    This is the "wall-sided" approximation valid for initial stability.

    Args:
        GM: Metacentric height (m)
        heel_angle_deg: Heel angle (degrees)

    Returns:
        Righting arm GZ (m)

    Example:
        >>> GZ = righting_arm_small_angle(2.0, 10.0)
        >>> 0 < GZ < 0.5
        True
    """
    phi_rad = math.radians(heel_angle_deg)
    return GM * math.sin(phi_rad)


def roll_period(
    beam: float,
    GM: float,
    roll_radius_ratio: float = 0.4,
) -> float:
    """
    Estimate natural roll period.

    Formula: T_roll = 2 * pi * k / sqrt(g * GM)

    where k is the roll radius of gyration, often approximated as
    k = C * B, with C typically 0.35 - 0.45 for ships.

    Args:
        beam: Vessel beam (m)
        GM: Metacentric height (m)
        roll_radius_ratio: Ratio k/B (typically 0.35-0.45)

    Returns:
        Roll period (seconds)

    Example:
        >>> T = roll_period(20.0, 2.0, 0.4)
        >>> 5 < T < 20  # Typical range
        True
    """
    k = roll_radius_ratio * beam
    T_roll = 2 * math.pi * k / math.sqrt(G * GM)
    return T_roll


@dataclass
class CylinderBuoyancy:
    """
    Buoyancy properties for a vertical or horizontal cylinder.

    Useful for spar platforms, tension leg platforms, and similar structures.
    """
    diameter: float
    length: float
    orientation: str  # "vertical" or "horizontal"
    submergence: float  # Draft for vertical, depth to axis for horizontal

    def volume(self) -> float:
        """Calculate total cylinder volume."""
        r = self.diameter / 2
        return math.pi * r**2 * self.length

    def submerged_volume_vertical(self, draft: float) -> float:
        """Calculate submerged volume for vertical cylinder."""
        r = self.diameter / 2
        submerged_length = min(draft, self.length)
        return math.pi * r**2 * submerged_length

    def center_of_buoyancy_vertical(self, draft: float) -> float:
        """Height of COB above bottom of cylinder for vertical orientation."""
        submerged_length = min(draft, self.length)
        return submerged_length / 2

    def waterplane_area_vertical(self) -> float:
        """Waterplane area for vertical cylinder."""
        r = self.diameter / 2
        return math.pi * r**2

    def BM_vertical(self, draft: float) -> float:
        """
        Metacentric radius for vertical cylinder.

        BM = I / V = (pi * r^4 / 4) / (pi * r^2 * T) = r^2 / (4 * T)
        """
        r = self.diameter / 2
        submerged_length = min(draft, self.length)
        if submerged_length <= 0:
            return 0.0
        return r**2 / (4 * submerged_length)


def spar_hydrostatics(
    diameter: float,
    draft: float,
    freeboard: float,
    KG: float,
    rho: float = RHO_SEAWATER,
) -> dict:
    """
    Calculate hydrostatic properties for a spar platform.

    A spar is a deep-draft floating platform with a vertical
    cylindrical hull.

    Args:
        diameter: Spar hull diameter (m)
        draft: Draft below waterline (m)
        freeboard: Height above waterline (m)
        KG: Height of center of gravity above keel (m)
        rho: Water density (kg/m^3)

    Returns:
        Dictionary with hydrostatic properties

    Example:
        >>> props = spar_hydrostatics(40, 150, 20, 70)
        >>> props['GM'] > 0  # Should be stable
        True
    """
    r = diameter / 2
    total_length = draft + freeboard

    # Submerged volume and displacement
    V = math.pi * r**2 * draft
    displacement = rho * V
    displacement_tonnes = displacement / 1000

    # Center of buoyancy
    KB = draft / 2

    # Metacentric radius
    I = math.pi * r**4 / 4  # Second moment of waterplane area
    BM = I / V

    # Metacentre height
    KM = KB + BM

    # Metacentric height
    GM = KM - KG

    # Waterplane properties
    Aw = math.pi * r**2
    TPC = rho * Aw / 100 / 1000

    return {
        'volume': V,
        'displacement_kg': displacement,
        'displacement_tonnes': displacement_tonnes,
        'KB': KB,
        'BM': BM,
        'KM': KM,
        'GM': GM,
        'waterplane_area': Aw,
        'TPC': TPC,
        'stable': GM > 0,
    }
