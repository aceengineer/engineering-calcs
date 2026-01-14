# ABOUTME: Main package initialization for engineering calculations library.
# ABOUTME: Provides unified access to structural, marine, and pressure vessel modules.

"""
Engineering Calculations Library
================================

A collection of validated engineering calculation modules for structural,
marine, and pressure vessel applications.

Modules:
    structural: Beam, column, and plate analysis
    marine: Wave loading and hydrostatics
    pressure_vessel: ASME pressure vessel calculations
    units: Unit conversion utilities
"""

from eng_calcs.units import UnitConverter

__version__ = "0.1.0"
__author__ = "AceEngineer"

__all__ = [
    "UnitConverter",
    "structural",
    "marine",
    "pressure_vessel",
]
