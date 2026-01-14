#!/usr/bin/env python3
# ABOUTME: Example usage of structural analysis calculations.
# ABOUTME: Demonstrates beam, column, and plate buckling analysis.

"""
Structural Engineering Examples
===============================

This script demonstrates the usage of the eng_calcs structural module
for common engineering calculations.
"""

from eng_calcs.structural import (
    simply_supported_point_load,
    simply_supported_uniform_load,
    cantilever_point_load,
    cantilever_uniform_load,
    BeamAnalysis,
    BeamSection,
    SupportType,
    euler_buckling_load,
    euler_buckling_stress,
    slenderness_ratio,
    ColumnSection,
    EndCondition,
    plate_buckling_stress,
    dnv_plate_buckling,
    PlateEdgeCondition,
)
from eng_calcs.units import UnitConverter


def beam_examples():
    """Demonstrate beam analysis calculations."""
    print("=" * 60)
    print("BEAM ANALYSIS EXAMPLES")
    print("=" * 60)

    # Material properties - Steel
    E = 200e9  # Pa (200 GPa)

    # Beam section - W310x97 (approximate properties)
    # I = 222e-6 m^4, depth = 308 mm
    I = 222e-6  # m^4

    print("\n1. Simply Supported Beam with Central Point Load")
    print("-" * 50)
    # 6m span, 50 kN central load
    result = simply_supported_point_load(
        length=6.0,
        load=50000,
        position=3.0,  # Central
        E=E,
        I=I,
    )
    print(f"   Span: 6.0 m")
    print(f"   Load: 50 kN at midspan")
    print(f"   Results:")
    print(f"     Max Moment: {result.max_moment/1000:.2f} kN-m")
    print(f"     Max Shear: {result.max_shear/1000:.2f} kN")
    print(f"     Max Deflection: {result.max_deflection*1000:.2f} mm")
    print(f"     Reactions: {result.reaction_left/1000:.2f} kN, {result.reaction_right/1000:.2f} kN")

    print("\n2. Simply Supported Beam with Uniform Load")
    print("-" * 50)
    # 8m span, 10 kN/m uniform load
    result = simply_supported_uniform_load(
        length=8.0,
        load_intensity=10000,
        E=E,
        I=I,
    )
    print(f"   Span: 8.0 m")
    print(f"   Load: 10 kN/m uniform")
    print(f"   Results:")
    print(f"     Max Moment: {result.max_moment/1000:.2f} kN-m (at midspan)")
    print(f"     Max Shear: {result.max_shear/1000:.2f} kN (at supports)")
    print(f"     Max Deflection: {result.max_deflection*1000:.2f} mm")

    print("\n3. Cantilever Beam with End Point Load")
    print("-" * 50)
    # 3m cantilever, 20 kN at free end
    result = cantilever_point_load(
        length=3.0,
        load=20000,
        position=3.0,  # At free end
        E=E,
        I=I,
    )
    print(f"   Length: 3.0 m")
    print(f"   Load: 20 kN at free end")
    print(f"   Results:")
    print(f"     Max Moment: {result.max_moment/1000:.2f} kN-m (at fixed end)")
    print(f"     Max Deflection: {result.max_deflection*1000:.2f} mm (at free end)")

    print("\n4. Beam Section Properties")
    print("-" * 50)
    # Create I-section
    section = BeamSection.i_section(
        flange_width=0.200,       # 200 mm
        flange_thickness=0.015,   # 15 mm
        web_height=0.270,         # 270 mm
        web_thickness=0.010,      # 10 mm
    )
    print(f"   I-Section: 200 x 300 mm (approx)")
    print(f"     Area: {section.area*1e4:.2f} cm^2")
    print(f"     I_xx: {section.I_xx*1e8:.2f} x 10^4 mm^4")
    print(f"     y_max: {section.y_max*1000:.1f} mm")


def column_examples():
    """Demonstrate column buckling calculations."""
    print("\n" + "=" * 60)
    print("COLUMN BUCKLING EXAMPLES")
    print("=" * 60)

    # Material properties - Steel
    E = 200e9  # Pa
    Fy = 350e6  # Pa (350 MPa yield)

    print("\n1. Euler Buckling Load - Steel Column")
    print("-" * 50)
    # W250x73 section (approximate)
    section = ColumnSection.w_section(
        flange_width=0.254,
        flange_thickness=0.014,
        web_height=0.225,
        web_thickness=0.009,
    )
    length = 5.0  # 5m column

    print(f"   Column: W250x73 (approx)")
    print(f"   Length: {length} m")
    print(f"   Section Properties:")
    print(f"     Area: {section.area*1e4:.2f} cm^2")
    print(f"     I_min: {section.I_min*1e8:.2f} x 10^4 mm^4")
    print(f"     r_min: {section.r_min*1000:.1f} mm")

    for end_cond in [EndCondition.PINNED_PINNED, EndCondition.FIXED_FIXED, EndCondition.FIXED_FREE]:
        P_cr = euler_buckling_load(length, E, section.I_min, end_cond)
        sigma_cr = euler_buckling_stress(length, E, section, end_cond)
        lambda_val = slenderness_ratio(length, section.r_min, end_cond)

        print(f"\n   {end_cond.value}:")
        print(f"     Slenderness ratio: {lambda_val:.1f}")
        print(f"     Critical load: {P_cr/1000:.1f} kN")
        print(f"     Critical stress: {sigma_cr/1e6:.1f} MPa")
        print(f"     Yield stress: {Fy/1e6:.1f} MPa")
        if sigma_cr > Fy:
            print(f"     --> Yielding governs (stocky column)")
        else:
            print(f"     --> Buckling governs (slender column)")

    print("\n2. Circular Hollow Section Column")
    print("-" * 50)
    # CHS 168.3 x 6.3
    section_chs = ColumnSection.hollow_circular(0.1683, 0.1683 - 2*0.0063)
    length = 4.0

    P_cr = euler_buckling_load(length, E, section_chs.I_min)
    lambda_val = slenderness_ratio(length, section_chs.r_min)

    print(f"   Section: CHS 168.3 x 6.3")
    print(f"   Length: {length} m")
    print(f"   Slenderness: {lambda_val:.1f}")
    print(f"   Critical load: {P_cr/1000:.1f} kN")


def plate_buckling_examples():
    """Demonstrate plate buckling calculations."""
    print("\n" + "=" * 60)
    print("PLATE BUCKLING EXAMPLES")
    print("=" * 60)

    # Material properties - Steel
    E = 200e9  # Pa
    nu = 0.3
    Fy = 355e6  # Pa (S355 steel)

    print("\n1. Simply Supported Plate Under Compression")
    print("-" * 50)
    # 12mm thick, 400mm wide, 800mm long plate
    t = 0.012  # m
    b = 0.400  # m
    a = 0.800  # m

    sigma_cr = plate_buckling_stress(t, b, a, E, nu)
    print(f"   Dimensions: {a*1000:.0f} x {b*1000:.0f} x {t*1000:.0f} mm")
    print(f"   Aspect ratio: {a/b:.2f}")
    print(f"   Critical buckling stress: {sigma_cr/1e6:.1f} MPa")
    print(f"   Yield stress: {Fy/1e6:.1f} MPa")

    if sigma_cr > Fy:
        print(f"   --> Plate yields before buckling (compact)")
    else:
        print(f"   --> Elastic buckling governs (slender plate)")

    print("\n2. DNV Plate Strength Assessment")
    print("-" * 50)
    result = dnv_plate_buckling(t, b, a, E, Fy, nu)
    print(f"   Plate slenderness: {result.slenderness:.2f}")
    print(f"   Reduction factor: {result.reduction_factor:.3f}")
    print(f"   Elastic buckling stress: {result.buckling_stress/1e6:.1f} MPa")
    print(f"   Ultimate plate stress: {result.ultimate_stress/1e6:.1f} MPa")

    print("\n3. Stiffened Panel Plate")
    print("-" * 50)
    # Thinner plate between stiffeners
    t2 = 0.010
    stiff_spacing = 0.600
    result2 = dnv_plate_buckling(t2, stiff_spacing, 2.0, E, Fy, nu)
    print(f"   Stiffener spacing: {stiff_spacing*1000:.0f} mm")
    print(f"   Plate thickness: {t2*1000:.0f} mm")
    print(f"   Slenderness: {result2.slenderness:.2f}")
    print(f"   Reduction factor: {result2.reduction_factor:.3f}")
    print(f"   Ultimate stress: {result2.ultimate_stress/1e6:.1f} MPa")


def unit_conversion_examples():
    """Demonstrate unit conversion utilities."""
    print("\n" + "=" * 60)
    print("UNIT CONVERSION EXAMPLES")
    print("=" * 60)

    uc = UnitConverter()

    print("\n1. Length Conversions")
    print("-" * 50)
    print(f"   1 m = {uc.length(1, 'm', 'ft'):.4f} ft")
    print(f"   1 m = {uc.length(1, 'm', 'in'):.4f} in")
    print(f"   25.4 mm = {uc.length(25.4, 'mm', 'in'):.4f} in")

    print("\n2. Force Conversions")
    print("-" * 50)
    print(f"   1 kN = {uc.force(1, 'kN', 'kip'):.4f} kip")
    print(f"   1 kip = {uc.force(1, 'kip', 'kN'):.4f} kN")

    print("\n3. Pressure Conversions")
    print("-" * 50)
    print(f"   1 MPa = {uc.pressure(1, 'MPa', 'psi'):.2f} psi")
    print(f"   1 ksi = {uc.pressure(1, 'ksi', 'MPa'):.4f} MPa")
    print(f"   250 MPa = {uc.pressure(250, 'MPa', 'ksi'):.2f} ksi")


def main():
    """Run all examples."""
    print("\n" + "#" * 60)
    print("# ENGINEERING CALCULATIONS LIBRARY - EXAMPLES")
    print("#" * 60)

    beam_examples()
    column_examples()
    plate_buckling_examples()
    unit_conversion_examples()

    print("\n" + "=" * 60)
    print("EXAMPLES COMPLETE")
    print("=" * 60 + "\n")


if __name__ == "__main__":
    main()
