# ABOUTME: Unit conversion utilities for engineering calculations.
# ABOUTME: Supports SI/Imperial conversions for length, force, pressure, and mass.

"""
Unit Conversion Module
======================

Provides utilities for converting between SI and Imperial units commonly
used in engineering applications.
"""

from dataclasses import dataclass
from typing import Dict, Literal


# Conversion factors (multiply SI value to get target unit)
LENGTH_CONVERSIONS: Dict[str, float] = {
    "m_to_ft": 3.28084,
    "m_to_in": 39.3701,
    "mm_to_in": 0.0393701,
    "ft_to_m": 0.3048,
    "in_to_m": 0.0254,
    "in_to_mm": 25.4,
}

FORCE_CONVERSIONS: Dict[str, float] = {
    "N_to_lbf": 0.224809,
    "kN_to_kip": 0.224809,
    "lbf_to_N": 4.44822,
    "kip_to_kN": 4.44822,
}

PRESSURE_CONVERSIONS: Dict[str, float] = {
    "Pa_to_psi": 0.000145038,
    "MPa_to_ksi": 0.145038,
    "psi_to_Pa": 6894.76,
    "ksi_to_MPa": 6.89476,
    "MPa_to_psi": 145.038,
    "psi_to_MPa": 0.00689476,
}

MASS_CONVERSIONS: Dict[str, float] = {
    "kg_to_lb": 2.20462,
    "lb_to_kg": 0.453592,
    "tonne_to_ton": 1.10231,
    "ton_to_tonne": 0.907185,
}

MOMENT_CONVERSIONS: Dict[str, float] = {
    "Nm_to_lbft": 0.737562,
    "kNm_to_kipft": 0.737562,
    "lbft_to_Nm": 1.35582,
    "kipft_to_kNm": 1.35582,
}


@dataclass
class UnitConverter:
    """
    Engineering unit converter supporting SI and Imperial systems.

    Provides methods for converting common engineering quantities between
    unit systems with validated conversion factors.

    Example:
        >>> uc = UnitConverter()
        >>> uc.length(1.0, "m", "ft")
        3.28084
        >>> uc.pressure(100.0, "MPa", "ksi")
        14.5038
    """

    def length(
        self,
        value: float,
        from_unit: Literal["m", "mm", "ft", "in"],
        to_unit: Literal["m", "mm", "ft", "in"]
    ) -> float:
        """
        Convert length between units.

        Args:
            value: Numerical value to convert
            from_unit: Source unit (m, mm, ft, in)
            to_unit: Target unit (m, mm, ft, in)

        Returns:
            Converted value in target units

        Example:
            >>> uc = UnitConverter()
            >>> uc.length(1000, "mm", "in")
            39.3701
        """
        # Convert to meters first, then to target unit
        to_m = {"m": 1.0, "mm": 0.001, "ft": 0.3048, "in": 0.0254}
        from_m = {"m": 1.0, "mm": 1000.0, "ft": 3.28084, "in": 39.3701}

        meters = value * to_m[from_unit]
        return meters * from_m[to_unit]

    def force(
        self,
        value: float,
        from_unit: Literal["N", "kN", "lbf", "kip"],
        to_unit: Literal["N", "kN", "lbf", "kip"]
    ) -> float:
        """
        Convert force between units.

        Args:
            value: Numerical value to convert
            from_unit: Source unit (N, kN, lbf, kip)
            to_unit: Target unit (N, kN, lbf, kip)

        Returns:
            Converted value in target units
        """
        to_n = {"N": 1.0, "kN": 1000.0, "lbf": 4.44822, "kip": 4448.22}
        from_n = {"N": 1.0, "kN": 0.001, "lbf": 0.224809, "kip": 0.000224809}

        newtons = value * to_n[from_unit]
        return newtons * from_n[to_unit]

    def pressure(
        self,
        value: float,
        from_unit: Literal["Pa", "kPa", "MPa", "psi", "ksi"],
        to_unit: Literal["Pa", "kPa", "MPa", "psi", "ksi"]
    ) -> float:
        """
        Convert pressure/stress between units.

        Args:
            value: Numerical value to convert
            from_unit: Source unit (Pa, kPa, MPa, psi, ksi)
            to_unit: Target unit (Pa, kPa, MPa, psi, ksi)

        Returns:
            Converted value in target units

        Example:
            >>> uc = UnitConverter()
            >>> uc.pressure(250, "MPa", "ksi")
            36.2595
        """
        to_pa = {"Pa": 1.0, "kPa": 1000.0, "MPa": 1e6, "psi": 6894.76, "ksi": 6894760.0}
        from_pa = {"Pa": 1.0, "kPa": 0.001, "MPa": 1e-6, "psi": 0.000145038, "ksi": 1.45038e-7}

        pascals = value * to_pa[from_unit]
        return pascals * from_pa[to_unit]

    def mass(
        self,
        value: float,
        from_unit: Literal["kg", "tonne", "lb", "ton"],
        to_unit: Literal["kg", "tonne", "lb", "ton"]
    ) -> float:
        """
        Convert mass between units.

        Args:
            value: Numerical value to convert
            from_unit: Source unit (kg, tonne, lb, ton)
            to_unit: Target unit (kg, tonne, lb, ton)

        Returns:
            Converted value in target units
        """
        to_kg = {"kg": 1.0, "tonne": 1000.0, "lb": 0.453592, "ton": 907.185}
        from_kg = {"kg": 1.0, "tonne": 0.001, "lb": 2.20462, "ton": 0.00110231}

        kilograms = value * to_kg[from_unit]
        return kilograms * from_kg[to_unit]

    def moment(
        self,
        value: float,
        from_unit: Literal["Nm", "kNm", "lbft", "kipft"],
        to_unit: Literal["Nm", "kNm", "lbft", "kipft"]
    ) -> float:
        """
        Convert moment/torque between units.

        Args:
            value: Numerical value to convert
            from_unit: Source unit (Nm, kNm, lbft, kipft)
            to_unit: Target unit (Nm, kNm, lbft, kipft)

        Returns:
            Converted value in target units
        """
        to_nm = {"Nm": 1.0, "kNm": 1000.0, "lbft": 1.35582, "kipft": 1355.82}
        from_nm = {"Nm": 1.0, "kNm": 0.001, "lbft": 0.737562, "kipft": 0.000737562}

        newton_meters = value * to_nm[from_unit]
        return newton_meters * from_nm[to_unit]
