# ABOUTME: Marine engineering module initialization.
# ABOUTME: Exports wave loading and hydrostatics calculation functions.

"""
Marine Engineering Module
=========================

Provides calculations for marine and offshore engineering applications
including wave loading and hydrostatics.
"""

from eng_calcs.marine.wave_loads import (
    morison_force,
    morison_distributed,
    wave_kinematics,
    regular_wave_profile,
    WaveTheory,
    WaveParameters,
    MorisonCoefficients,
)
from eng_calcs.marine.hydrostatics import (
    buoyancy_force,
    hydrostatic_pressure,
    submerged_volume,
    metacentric_height,
    vessel_displacement,
    VesselHydrostatics,
)

__all__ = [
    "morison_force",
    "morison_distributed",
    "wave_kinematics",
    "regular_wave_profile",
    "WaveTheory",
    "WaveParameters",
    "MorisonCoefficients",
    "buoyancy_force",
    "hydrostatic_pressure",
    "submerged_volume",
    "metacentric_height",
    "vessel_displacement",
    "VesselHydrostatics",
]
