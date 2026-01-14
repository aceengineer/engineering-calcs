# ABOUTME: Wave loading calculations using Morison equation and linear wave theory.
# ABOUTME: Supports regular waves and various member configurations.

"""
Wave Loading Module
===================

Provides calculations for wave-induced forces on offshore structures
using Morison's equation and linear (Airy) wave theory.

Theory Reference:
    - Morison, J.R. et al. (1950): "The Force Exerted by Surface Waves on Piles"
    - Dean & Dalrymple, Water Wave Mechanics for Engineers and Scientists
    - DNV-RP-C205 Environmental Conditions and Environmental Loads

Units Convention:
    - Length: meters (m)
    - Time: seconds (s)
    - Force: Newtons (N)
    - Density: kg/m^3
    - Velocity: m/s
    - Acceleration: m/s^2
"""

from dataclasses import dataclass
from enum import Enum
from typing import Optional, Tuple, List
import math


class WaveTheory(Enum):
    """Wave theory selection for kinematics calculations."""
    LINEAR = "linear"          # Airy wave theory
    STOKES_2ND = "stokes_2nd"  # Stokes 2nd order
    STOKES_5TH = "stokes_5th"  # Stokes 5th order
    STREAM = "stream"          # Stream function


@dataclass
class WaveParameters:
    """
    Wave parameters for regular wave calculations.

    Attributes:
        height: Wave height H (m) - crest to trough
        period: Wave period T (s)
        depth: Water depth d (m)
        direction: Wave direction (degrees from North, optional)
    """
    height: float
    period: float
    depth: float
    direction: float = 0.0

    @property
    def wavelength(self) -> float:
        """
        Calculate wavelength using dispersion relation.

        Dispersion relation: omega^2 = g * k * tanh(k * d)

        For deep water (d/L > 0.5): L = g * T^2 / (2 * pi)
        For shallow water (d/L < 0.05): L = T * sqrt(g * d)
        """
        g = 9.81
        T = self.period
        d = self.depth

        # Deep water wavelength as initial guess
        L0 = g * T**2 / (2 * math.pi)

        # Iterative solution for finite depth
        L = L0
        for _ in range(50):
            L_new = L0 * math.tanh(2 * math.pi * d / L)
            if abs(L_new - L) < 1e-6:
                break
            L = L_new

        return L

    @property
    def wave_number(self) -> float:
        """Wave number k = 2*pi/L (rad/m)."""
        return 2 * math.pi / self.wavelength

    @property
    def angular_frequency(self) -> float:
        """Angular frequency omega = 2*pi/T (rad/s)."""
        return 2 * math.pi / self.period

    @property
    def phase_velocity(self) -> float:
        """Phase velocity c = L/T (m/s)."""
        return self.wavelength / self.period


@dataclass
class MorisonCoefficients:
    """
    Morison equation hydrodynamic coefficients.

    Typical values for circular cylinders:
        Cd = 0.6 - 1.2 depending on Reynolds number and surface roughness
        Cm = 1.6 - 2.0 for smooth cylinder, 1.2 - 1.6 for rough

    Reference: DNV-RP-C205 Section 6

    Attributes:
        Cd: Drag coefficient
        Cm: Inertia coefficient (= 1 + Ca where Ca is added mass coefficient)
    """
    Cd: float = 1.0
    Cm: float = 2.0


def wave_kinematics(
    wave: WaveParameters,
    x: float,
    z: float,
    t: float,
    theory: WaveTheory = WaveTheory.LINEAR,
) -> Tuple[float, float, float, float]:
    """
    Calculate wave kinematics (velocity and acceleration) at a point.

    For linear (Airy) wave theory:
        u = (H/2) * omega * cosh(k*(z+d)) / sinh(k*d) * cos(k*x - omega*t)
        w = (H/2) * omega * sinh(k*(z+d)) / sinh(k*d) * sin(k*x - omega*t)
        du/dt = (H/2) * omega^2 * cosh(k*(z+d)) / sinh(k*d) * sin(k*x - omega*t)
        dw/dt = -(H/2) * omega^2 * sinh(k*(z+d)) / sinh(k*d) * cos(k*x - omega*t)

    Args:
        wave: Wave parameters
        x: Horizontal position (m)
        z: Vertical position (m), positive up from still water level
        t: Time (s)
        theory: Wave theory to use

    Returns:
        Tuple of (u, w, du_dt, dw_dt) - horizontal/vertical velocities and accelerations

    Example:
        >>> wave = WaveParameters(height=5.0, period=10.0, depth=50.0)
        >>> u, w, ax, az = wave_kinematics(wave, 0.0, 0.0, 0.0)
        >>> u > 0  # Velocity at crest
        True
    """
    H = wave.height
    d = wave.depth
    k = wave.wave_number
    omega = wave.angular_frequency

    if z > H / 2:
        # Above wave crest, no wave action
        return 0.0, 0.0, 0.0, 0.0

    if z < -d:
        # Below seabed
        raise ValueError("Position below seabed")

    # Phase angle
    theta = k * x - omega * t

    if theory == WaveTheory.LINEAR:
        # Linear wave theory
        cosh_factor = math.cosh(k * (z + d)) / math.sinh(k * d)
        sinh_factor = math.sinh(k * (z + d)) / math.sinh(k * d)

        # Velocities
        u = (H / 2) * omega * cosh_factor * math.cos(theta)
        w = (H / 2) * omega * sinh_factor * math.sin(theta)

        # Accelerations
        ax = (H / 2) * omega**2 * cosh_factor * math.sin(theta)
        az = -(H / 2) * omega**2 * sinh_factor * math.cos(theta)

        return u, w, ax, az

    else:
        raise NotImplementedError(f"Wave theory {theory} not yet implemented")


def regular_wave_profile(
    wave: WaveParameters,
    x: float,
    t: float,
) -> float:
    """
    Calculate water surface elevation for regular wave.

    For linear wave: eta = (H/2) * cos(k*x - omega*t)

    Args:
        wave: Wave parameters
        x: Horizontal position (m)
        t: Time (s)

    Returns:
        Surface elevation (m) relative to still water level

    Example:
        >>> wave = WaveParameters(height=5.0, period=10.0, depth=50.0)
        >>> eta_crest = regular_wave_profile(wave, 0.0, 0.0)
        >>> abs(eta_crest - 2.5) < 0.01  # Half wave height
        True
    """
    H = wave.height
    k = wave.wave_number
    omega = wave.angular_frequency

    theta = k * x - omega * t
    eta = (H / 2) * math.cos(theta)

    return eta


def morison_force(
    u: float,
    ax: float,
    diameter: float,
    rho: float = 1025.0,
    coeffs: Optional[MorisonCoefficients] = None,
) -> Tuple[float, float]:
    """
    Calculate Morison force per unit length on a cylinder.

    Morison equation:
        F = F_D + F_I
        F_D = (1/2) * rho * Cd * D * |u| * u  (drag force)
        F_I = rho * Cm * (pi * D^2 / 4) * ax  (inertia force)

    The drag term is nonlinear (quadratic) in velocity, while the
    inertia term is linear in acceleration.

    Args:
        u: Water particle velocity (m/s)
        ax: Water particle acceleration (m/s^2)
        diameter: Member diameter (m)
        rho: Water density (kg/m^3), default seawater
        coeffs: Morison coefficients, default Cd=1.0, Cm=2.0

    Returns:
        Tuple of (total_force, drag_force) per unit length (N/m)

    Example:
        >>> F_total, F_drag = morison_force(2.0, 0.5, 1.0)
        >>> F_total > 0
        True
    """
    if coeffs is None:
        coeffs = MorisonCoefficients()

    D = diameter

    # Drag force (nonlinear)
    F_D = 0.5 * rho * coeffs.Cd * D * abs(u) * u

    # Inertia force (linear)
    A = math.pi * D**2 / 4  # Cross-sectional area
    F_I = rho * coeffs.Cm * A * ax

    F_total = F_D + F_I

    return F_total, F_D


def morison_distributed(
    wave: WaveParameters,
    diameter: float,
    bottom_elevation: float,
    top_elevation: float,
    x: float = 0.0,
    t: float = 0.0,
    num_segments: int = 20,
    rho: float = 1025.0,
    coeffs: Optional[MorisonCoefficients] = None,
) -> Tuple[float, float, float]:
    """
    Calculate total Morison force on a vertical cylinder by integration.

    Integrates Morison force from bottom to top of member (or to
    instantaneous wave surface).

    Args:
        wave: Wave parameters
        diameter: Member diameter (m)
        bottom_elevation: Bottom of member (m, from still water)
        top_elevation: Top of member (m, from still water)
        x: Horizontal position of member (m)
        t: Time instant (s)
        num_segments: Number of integration segments
        rho: Water density (kg/m^3)
        coeffs: Morison coefficients

    Returns:
        Tuple of (total_force, base_shear, overturning_moment) in (N, N, Nm)

    Example:
        >>> wave = WaveParameters(height=5.0, period=10.0, depth=50.0)
        >>> F, V, M = morison_distributed(wave, 1.0, -50.0, 0.0)
        >>> F > 0
        True
    """
    if coeffs is None:
        coeffs = MorisonCoefficients()

    # Get instantaneous wave surface elevation
    eta = regular_wave_profile(wave, x, t)

    # Determine integration limits
    z_bottom = max(bottom_elevation, -wave.depth)
    z_top = min(top_elevation, eta)

    if z_top <= z_bottom:
        return 0.0, 0.0, 0.0

    # Integration using midpoint rule
    dz = (z_top - z_bottom) / num_segments
    total_force = 0.0
    base_shear = 0.0
    overturning_moment = 0.0

    for i in range(num_segments):
        z_mid = z_bottom + (i + 0.5) * dz

        # Get kinematics at segment midpoint
        u, w, ax, az = wave_kinematics(wave, x, z_mid, t)

        # Calculate force per unit length
        f, f_d = morison_force(u, ax, diameter, rho, coeffs)

        # Force on segment
        F_seg = f * dz
        total_force += F_seg
        base_shear += F_seg

        # Moment about seabed
        lever_arm = z_mid - (-wave.depth)
        overturning_moment += F_seg * lever_arm

    return total_force, base_shear, overturning_moment


def drag_inertia_ratio(
    wave: WaveParameters,
    diameter: float,
    coeffs: Optional[MorisonCoefficients] = None,
) -> float:
    """
    Calculate drag-to-inertia force ratio for wave loading.

    The ratio indicates whether drag or inertia dominates:
        - Ratio << 1: Inertia-dominated (large structures, small waves)
        - Ratio >> 1: Drag-dominated (small structures, large waves)

    Args:
        wave: Wave parameters
        diameter: Member diameter (m)
        coeffs: Morison coefficients

    Returns:
        Drag-to-inertia ratio (dimensionless)
    """
    if coeffs is None:
        coeffs = MorisonCoefficients()

    # Maximum velocity amplitude
    k = wave.wave_number
    omega = wave.angular_frequency
    H = wave.height
    d = wave.depth

    u_max = (H / 2) * omega * math.cosh(k * d) / math.sinh(k * d)

    # Maximum acceleration amplitude
    ax_max = u_max * omega

    # Force amplitudes per unit length
    D = diameter
    A = math.pi * D**2 / 4
    rho = 1025.0

    F_D_max = 0.5 * rho * coeffs.Cd * D * u_max**2
    F_I_max = rho * coeffs.Cm * A * ax_max

    ratio = F_D_max / F_I_max

    return ratio


def keulegan_carpenter_number(
    wave: WaveParameters,
    diameter: float,
    elevation: float = 0.0,
) -> float:
    """
    Calculate Keulegan-Carpenter number.

    KC = u_max * T / D

    This parameter characterizes the relative importance of drag vs
    inertia forces and the flow regime around the cylinder.

        KC < 3: Inertia-dominated, no vortex shedding
        3 < KC < 15: Intermediate regime
        15 < KC < 45: Drag significant, regular vortex shedding
        KC > 45: Quasi-steady drag

    Args:
        wave: Wave parameters
        diameter: Member diameter (m)
        elevation: Vertical position (m), default at SWL

    Returns:
        Keulegan-Carpenter number (dimensionless)
    """
    k = wave.wave_number
    omega = wave.angular_frequency
    H = wave.height
    d = wave.depth
    z = elevation

    # Maximum horizontal velocity at given elevation
    cosh_factor = math.cosh(k * (z + d)) / math.sinh(k * d)
    u_max = (H / 2) * omega * cosh_factor

    KC = u_max * wave.period / diameter

    return KC
