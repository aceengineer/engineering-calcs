# ABOUTME: Beam bending analysis calculations for structural engineering.
# ABOUTME: Supports simply supported and cantilever beams with various loading.

"""
Beam Analysis Module
====================

Provides calculations for beam bending moments, shear forces, and deflections
for common loading conditions.

Theory Reference:
    Roark's Formulas for Stress and Strain, 8th Edition
    Timoshenko, Strength of Materials

Units Convention:
    All inputs and outputs use consistent SI units unless otherwise specified:
    - Length: meters (m)
    - Force: Newtons (N)
    - Moment: Newton-meters (Nm)
    - Stress: Pascals (Pa)
    - Elastic Modulus: Pascals (Pa)
    - Second Moment of Area: m^4
"""

from dataclasses import dataclass
from enum import Enum
from typing import List, Optional, Tuple
import math


class LoadType(Enum):
    """Types of beam loading."""
    POINT = "point"
    UNIFORM = "uniform"
    TRIANGULAR = "triangular"
    MOMENT = "moment"


class SupportType(Enum):
    """Types of beam support conditions."""
    SIMPLY_SUPPORTED = "simply_supported"
    CANTILEVER = "cantilever"
    FIXED_FIXED = "fixed_fixed"
    PROPPED_CANTILEVER = "propped_cantilever"


@dataclass
class BeamLoading:
    """
    Defines a load applied to a beam.

    Attributes:
        load_type: Type of loading (point, uniform, etc.)
        magnitude: Load magnitude (N for point, N/m for distributed)
        position: Position along beam from left support (m)
        length: Length of distributed load (m), None for point loads
    """
    load_type: LoadType
    magnitude: float
    position: float = 0.0
    length: Optional[float] = None


@dataclass
class BeamResults:
    """
    Results from beam analysis.

    Attributes:
        max_moment: Maximum bending moment (Nm)
        max_shear: Maximum shear force (N)
        max_deflection: Maximum deflection (m)
        moment_location: Location of maximum moment (m)
        deflection_location: Location of maximum deflection (m)
        reaction_left: Left support reaction (N)
        reaction_right: Right support reaction (N)
    """
    max_moment: float
    max_shear: float
    max_deflection: float
    moment_location: float
    deflection_location: float
    reaction_left: float
    reaction_right: float


def simply_supported_point_load(
    length: float,
    load: float,
    position: float,
    E: float,
    I: float,
) -> BeamResults:
    """
    Analyze simply supported beam with single point load.

    Beam configuration:
        P
        |
        v
    ====*=========
    ^           ^
    R_A         R_B
    |<--- a --->|
    |<-------- L ------->|

    Formulas (Roark's Table 8.1, Case 1a):
        R_A = P * b / L
        R_B = P * a / L
        M_max = P * a * b / L  (at load point)
        delta_max = P * a * b * (L + b) * sqrt(3*a*(L+b)) / (27 * E * I * L)
                    (approximately at x = sqrt((L^2 - b^2)/3) for a >= b)

    Args:
        length: Beam span length (m)
        load: Applied point load, positive downward (N)
        position: Distance from left support to load (m)
        E: Elastic modulus (Pa)
        I: Second moment of area (m^4)

    Returns:
        BeamResults with analysis results

    Example:
        >>> results = simply_supported_point_load(
        ...     length=6.0, load=10000, position=3.0,
        ...     E=200e9, I=8.33e-6
        ... )
        >>> abs(results.max_moment - 15000.0) < 1.0
        True
    """
    if position < 0 or position > length:
        raise ValueError("Load position must be within beam span")

    a = position  # distance from left support to load
    b = length - position  # distance from load to right support
    L = length

    # Reactions
    R_A = load * b / L
    R_B = load * a / L

    # Maximum moment (at load point for simply supported)
    M_max = load * a * b / L

    # Maximum shear (larger of the two reactions)
    V_max = max(R_A, R_B)

    # Maximum deflection location (for a >= b)
    if a >= b:
        x_delta_max = math.sqrt((L**2 - b**2) / 3) if L**2 > b**2 else L / 2
    else:
        x_delta_max = L - math.sqrt((L**2 - a**2) / 3) if L**2 > a**2 else L / 2

    # Maximum deflection
    # For load at center: delta = P*L^3 / (48*E*I)
    # General formula from Roark's
    if abs(a - b) < 1e-10:  # Load at center
        delta_max = load * L**3 / (48 * E * I)
    else:
        # Deflection at load point (often close to maximum)
        delta_at_load = load * a**2 * b**2 / (3 * E * I * L)
        delta_max = delta_at_load  # Approximation for general case

    return BeamResults(
        max_moment=M_max,
        max_shear=V_max,
        max_deflection=delta_max,
        moment_location=position,
        deflection_location=x_delta_max,
        reaction_left=R_A,
        reaction_right=R_B,
    )


def simply_supported_uniform_load(
    length: float,
    load_intensity: float,
    E: float,
    I: float,
) -> BeamResults:
    """
    Analyze simply supported beam with uniform distributed load.

    Beam configuration:
        w (N/m)
    |||||||||||||||||||
    ===================
    ^                 ^
    R_A               R_B
    |<------- L ------>|

    Formulas (Roark's Table 8.1, Case 2a):
        R_A = R_B = w * L / 2
        M_max = w * L^2 / 8  (at center)
        V_max = w * L / 2    (at supports)
        delta_max = 5 * w * L^4 / (384 * E * I)  (at center)

    Args:
        length: Beam span length (m)
        load_intensity: Uniform load per unit length (N/m)
        E: Elastic modulus (Pa)
        I: Second moment of area (m^4)

    Returns:
        BeamResults with analysis results

    Example:
        >>> results = simply_supported_uniform_load(
        ...     length=6.0, load_intensity=5000,
        ...     E=200e9, I=8.33e-6
        ... )
        >>> abs(results.max_moment - 22500.0) < 1.0
        True
    """
    w = load_intensity
    L = length

    # Reactions (symmetric)
    R = w * L / 2

    # Maximum moment at center
    M_max = w * L**2 / 8

    # Maximum shear at supports
    V_max = w * L / 2

    # Maximum deflection at center
    delta_max = 5 * w * L**4 / (384 * E * I)

    return BeamResults(
        max_moment=M_max,
        max_shear=V_max,
        max_deflection=delta_max,
        moment_location=L / 2,
        deflection_location=L / 2,
        reaction_left=R,
        reaction_right=R,
    )


def cantilever_point_load(
    length: float,
    load: float,
    position: float,
    E: float,
    I: float,
) -> BeamResults:
    """
    Analyze cantilever beam with point load.

    Beam configuration (fixed at left):
                   P
                   |
                   v
    ||||===========*====
    ||||
    |<----- a ---->|
    |<-------- L ------->|

    Formulas (Roark's Table 8.1, Case 1d):
        R = P (reaction at fixed end)
        M_max = P * a (at fixed end)
        delta_max = P * a^2 * (3*L - a) / (6 * E * I) (at free end)

    Args:
        length: Beam length from fixed end (m)
        load: Applied point load, positive downward (N)
        position: Distance from fixed end to load (m)
        E: Elastic modulus (Pa)
        I: Second moment of area (m^4)

    Returns:
        BeamResults with analysis results
    """
    if position < 0 or position > length:
        raise ValueError("Load position must be within beam length")

    a = position
    L = length

    # Reaction at fixed end
    R = load

    # Maximum moment at fixed end
    M_max = load * a

    # Maximum shear
    V_max = load

    # Deflection at free end
    delta_free = load * a**2 * (3 * L - a) / (6 * E * I)

    # Deflection at load point
    delta_at_load = load * a**3 / (3 * E * I)

    return BeamResults(
        max_moment=M_max,
        max_shear=V_max,
        max_deflection=delta_free,
        moment_location=0.0,  # At fixed end
        deflection_location=L,  # At free end
        reaction_left=R,
        reaction_right=0.0,  # No support at free end
    )


def cantilever_uniform_load(
    length: float,
    load_intensity: float,
    E: float,
    I: float,
) -> BeamResults:
    """
    Analyze cantilever beam with uniform distributed load.

    Beam configuration (fixed at left):
          w (N/m)
    ||||||||||||||||||
    ||||==================
    ||||
    |<-------- L ------->|

    Formulas (Roark's Table 8.1, Case 2d):
        R = w * L
        M_max = w * L^2 / 2 (at fixed end)
        V_max = w * L (at fixed end)
        delta_max = w * L^4 / (8 * E * I) (at free end)

    Args:
        length: Beam length from fixed end (m)
        load_intensity: Uniform load per unit length (N/m)
        E: Elastic modulus (Pa)
        I: Second moment of area (m^4)

    Returns:
        BeamResults with analysis results
    """
    w = load_intensity
    L = length

    # Reaction at fixed end
    R = w * L

    # Maximum moment at fixed end
    M_max = w * L**2 / 2

    # Maximum shear at fixed end
    V_max = w * L

    # Maximum deflection at free end
    delta_max = w * L**4 / (8 * E * I)

    return BeamResults(
        max_moment=M_max,
        max_shear=V_max,
        max_deflection=delta_max,
        moment_location=0.0,
        deflection_location=L,
        reaction_left=R,
        reaction_right=0.0,
    )


@dataclass
class BeamSection:
    """
    Cross-section properties for beam analysis.

    Attributes:
        area: Cross-sectional area (m^2)
        I_xx: Second moment of area about x-axis (m^4)
        I_yy: Second moment of area about y-axis (m^4)
        y_max: Distance from neutral axis to extreme fiber (m)
    """
    area: float
    I_xx: float
    I_yy: float
    y_max: float

    @classmethod
    def rectangular(cls, width: float, height: float) -> "BeamSection":
        """
        Create rectangular section properties.

        Args:
            width: Section width (m)
            height: Section height (m)

        Returns:
            BeamSection with calculated properties
        """
        area = width * height
        I_xx = width * height**3 / 12
        I_yy = height * width**3 / 12
        y_max = height / 2
        return cls(area=area, I_xx=I_xx, I_yy=I_yy, y_max=y_max)

    @classmethod
    def circular(cls, diameter: float) -> "BeamSection":
        """
        Create circular section properties.

        Args:
            diameter: Section diameter (m)

        Returns:
            BeamSection with calculated properties
        """
        r = diameter / 2
        area = math.pi * r**2
        I = math.pi * r**4 / 4
        return cls(area=area, I_xx=I, I_yy=I, y_max=r)

    @classmethod
    def i_section(
        cls,
        flange_width: float,
        flange_thickness: float,
        web_height: float,
        web_thickness: float,
    ) -> "BeamSection":
        """
        Create I-section (wide flange) properties.

        Args:
            flange_width: Width of flanges (m)
            flange_thickness: Thickness of flanges (m)
            web_height: Height of web (m)
            web_thickness: Thickness of web (m)

        Returns:
            BeamSection with calculated properties
        """
        total_height = web_height + 2 * flange_thickness

        # Area
        area = 2 * flange_width * flange_thickness + web_height * web_thickness

        # I_xx using parallel axis theorem
        I_flanges = 2 * (
            flange_width * flange_thickness**3 / 12 +
            flange_width * flange_thickness * (web_height / 2 + flange_thickness / 2)**2
        )
        I_web = web_thickness * web_height**3 / 12
        I_xx = I_flanges + I_web

        # I_yy
        I_yy = 2 * (flange_thickness * flange_width**3 / 12) + web_height * web_thickness**3 / 12

        y_max = total_height / 2

        return cls(area=area, I_xx=I_xx, I_yy=I_yy, y_max=y_max)


class BeamAnalysis:
    """
    General beam analysis class for complex loading scenarios.

    Attributes:
        length: Beam span length (m)
        E: Elastic modulus (Pa)
        I: Second moment of area (m^4)
        support_type: Type of beam support
        loads: List of applied loads

    Example:
        >>> beam = BeamAnalysis(
        ...     length=6.0, E=200e9, I=8.33e-6,
        ...     support_type=SupportType.SIMPLY_SUPPORTED
        ... )
        >>> beam.add_point_load(10000, 3.0)
        >>> results = beam.analyze()
    """

    def __init__(
        self,
        length: float,
        E: float,
        I: float,
        support_type: SupportType = SupportType.SIMPLY_SUPPORTED,
    ):
        self.length = length
        self.E = E
        self.I = I
        self.support_type = support_type
        self.loads: List[BeamLoading] = []

    def add_point_load(self, magnitude: float, position: float) -> None:
        """Add a point load to the beam."""
        self.loads.append(BeamLoading(
            load_type=LoadType.POINT,
            magnitude=magnitude,
            position=position,
        ))

    def add_uniform_load(
        self, intensity: float, start: float = 0.0, length: Optional[float] = None
    ) -> None:
        """Add a uniform distributed load to the beam."""
        if length is None:
            length = self.length - start
        self.loads.append(BeamLoading(
            load_type=LoadType.UNIFORM,
            magnitude=intensity,
            position=start,
            length=length,
        ))

    def analyze(self) -> BeamResults:
        """
        Analyze beam with all applied loads using superposition.

        Returns:
            BeamResults with combined analysis results
        """
        if not self.loads:
            raise ValueError("No loads applied to beam")

        total_moment = 0.0
        total_deflection = 0.0
        total_reaction_left = 0.0
        total_reaction_right = 0.0
        max_shear = 0.0

        for load in self.loads:
            if self.support_type == SupportType.SIMPLY_SUPPORTED:
                if load.load_type == LoadType.POINT:
                    result = simply_supported_point_load(
                        self.length, load.magnitude, load.position,
                        self.E, self.I
                    )
                elif load.load_type == LoadType.UNIFORM:
                    result = simply_supported_uniform_load(
                        self.length, load.magnitude,
                        self.E, self.I
                    )
                else:
                    raise NotImplementedError(f"Load type {load.load_type} not implemented")

            elif self.support_type == SupportType.CANTILEVER:
                if load.load_type == LoadType.POINT:
                    result = cantilever_point_load(
                        self.length, load.magnitude, load.position,
                        self.E, self.I
                    )
                elif load.load_type == LoadType.UNIFORM:
                    result = cantilever_uniform_load(
                        self.length, load.magnitude,
                        self.E, self.I
                    )
                else:
                    raise NotImplementedError(f"Load type {load.load_type} not implemented")
            else:
                raise NotImplementedError(f"Support type {self.support_type} not implemented")

            total_moment += result.max_moment
            total_deflection += result.max_deflection
            total_reaction_left += result.reaction_left
            total_reaction_right += result.reaction_right
            max_shear = max(max_shear, result.max_shear)

        return BeamResults(
            max_moment=total_moment,
            max_shear=max_shear,
            max_deflection=total_deflection,
            moment_location=self.length / 2,  # Simplified
            deflection_location=self.length / 2,  # Simplified
            reaction_left=total_reaction_left,
            reaction_right=total_reaction_right,
        )

    def bending_stress(self, moment: float, section: BeamSection) -> float:
        """
        Calculate maximum bending stress.

        Formula: sigma = M * y / I

        Args:
            moment: Bending moment (Nm)
            section: Beam cross-section properties

        Returns:
            Maximum bending stress (Pa)
        """
        return abs(moment) * section.y_max / section.I_xx
