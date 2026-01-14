#!/usr/bin/env python3
# ABOUTME: Example usage of ASME pressure vessel calculations.
# ABOUTME: Demonstrates shell and head thickness design.

"""
Pressure Vessel Design Examples
===============================

This script demonstrates the usage of the eng_calcs pressure_vessel module
for ASME BPVC Section VIII Division 1 calculations.
"""

from eng_calcs.pressure_vessel import (
    cylindrical_shell_thickness,
    spherical_shell_thickness,
    ellipsoidal_head_thickness,
    hemispherical_head_thickness,
    torispherical_head_thickness,
    flat_head_thickness,
    maximum_allowable_working_pressure,
    hydrostatic_test_pressure,
    PressureVesselDesign,
    HeadType,
)
from eng_calcs.units import UnitConverter


def shell_thickness_examples():
    """Demonstrate shell thickness calculations."""
    print("=" * 60)
    print("SHELL THICKNESS EXAMPLES")
    print("=" * 60)

    # Material: SA-516 Grade 70 at 150°C
    S = 137e6  # Pa (137 MPa allowable stress)
    E = 0.85   # Joint efficiency (spot examined welds)

    print("\n1. Cylindrical Shell Under Internal Pressure")
    print("-" * 50)
    # Design conditions
    P = 2.0e6   # 2.0 MPa design pressure
    R = 0.75    # 750 mm inside radius
    CA = 0.003  # 3 mm corrosion allowance

    t, governing = cylindrical_shell_thickness(P, R, S, E, CA)

    print(f"   Design Pressure: {P/1e6:.1f} MPa")
    print(f"   Inside Diameter: {2*R*1000:.0f} mm")
    print(f"   Allowable Stress: {S/1e6:.0f} MPa")
    print(f"   Joint Efficiency: {E}")
    print(f"   Corrosion Allowance: {CA*1000:.0f} mm")
    print(f"   Results:")
    print(f"     Required thickness: {t*1000:.2f} mm")
    print(f"     Governing stress: {governing}")
    print(f"     Suggested nominal: {(t*1000 + 1)//2*2:.0f} mm")

    print("\n2. Spherical Shell/Head")
    print("-" * 50)
    t_sphere = spherical_shell_thickness(P, R, S, E, CA)
    print(f"   Same conditions as above")
    print(f"   Required thickness: {t_sphere*1000:.2f} mm")
    print(f"   Ratio to cylinder: {t_sphere/t:.2f}")

    print("\n3. Comparison of Different Pressures")
    print("-" * 50)
    print(f"   {'Pressure (MPa)':<16} {'Cylinder (mm)':<16} {'Sphere (mm)':<16}")
    print("   " + "-" * 48)
    for pressure in [1.0, 2.0, 3.0, 5.0, 10.0]:
        P_test = pressure * 1e6
        try:
            t_cyl, _ = cylindrical_shell_thickness(P_test, R, S, E, CA)
            t_sph = spherical_shell_thickness(P_test, R, S, E, CA)
            print(f"   {pressure:<16.1f} {t_cyl*1000:<16.2f} {t_sph*1000:<16.2f}")
        except ValueError as e:
            print(f"   {pressure:<16.1f} {'Limit exceeded':<16} {'Limit exceeded':<16}")


def head_thickness_examples():
    """Demonstrate head thickness calculations."""
    print("\n" + "=" * 60)
    print("HEAD THICKNESS EXAMPLES")
    print("=" * 60)

    # Design conditions
    P = 1.5e6   # 1.5 MPa
    D = 1.5     # 1500 mm diameter
    S = 137e6   # MPa
    E = 0.85
    CA = 0.003

    print("\n1. Comparison of Head Types")
    print("-" * 50)
    print(f"   Design Pressure: {P/1e6:.1f} MPa")
    print(f"   Inside Diameter: {D*1000:.0f} mm")
    print()

    # Hemispherical
    t_hemi = hemispherical_head_thickness(P, D/2, S, E, CA)
    print(f"   Hemispherical head:    {t_hemi*1000:.2f} mm")

    # 2:1 Ellipsoidal
    t_ellip = ellipsoidal_head_thickness(P, D, S, E, CA)
    print(f"   2:1 Ellipsoidal head:  {t_ellip*1000:.2f} mm")

    # Torispherical (ASME F&D)
    t_toris = torispherical_head_thickness(P, D, S, E, CA)
    print(f"   Torispherical (F&D):   {t_toris*1000:.2f} mm")

    # Flat head
    t_flat = flat_head_thickness(P, D, S, 0.33, E, CA)
    print(f"   Flat head (C=0.33):    {t_flat*1000:.2f} mm")

    print()
    print("   Relative thicknesses (normalized to hemispherical):")
    print(f"     Hemispherical:  1.00 (baseline - most efficient)")
    print(f"     Ellipsoidal:    {t_ellip/t_hemi:.2f}")
    print(f"     Torispherical:  {t_toris/t_hemi:.2f}")
    print(f"     Flat:           {t_flat/t_hemi:.2f}")

    print("\n2. Effect of Pressure on Head Thickness")
    print("-" * 50)
    print(f"   {'Pressure':<12} {'Hemi':<12} {'Ellip':<12} {'Toris':<12}")
    print(f"   {'(MPa)':<12} {'(mm)':<12} {'(mm)':<12} {'(mm)':<12}")
    print("   " + "-" * 48)

    for pressure in [0.5, 1.0, 1.5, 2.0, 3.0]:
        P_test = pressure * 1e6
        t_h = hemispherical_head_thickness(P_test, D/2, S, E, CA)
        t_e = ellipsoidal_head_thickness(P_test, D, S, E, CA)
        t_t = torispherical_head_thickness(P_test, D, S, E, CA)
        print(f"   {pressure:<12.1f} {t_h*1000:<12.2f} {t_e*1000:<12.2f} {t_t*1000:<12.2f}")


def mawp_examples():
    """Demonstrate MAWP and test pressure calculations."""
    print("\n" + "=" * 60)
    print("MAWP AND TEST PRESSURE EXAMPLES")
    print("=" * 60)

    print("\n1. Maximum Allowable Working Pressure")
    print("-" * 50)
    # Given vessel
    t_actual = 0.012  # 12 mm actual thickness
    R = 0.5           # 500 mm inside radius
    S = 137e6         # Allowable stress
    E = 0.85          # Joint efficiency
    CA = 0.003        # 3 mm corrosion allowance

    MAWP = maximum_allowable_working_pressure(t_actual, R, S, E, CA)

    print(f"   Vessel parameters:")
    print(f"     Actual thickness: {t_actual*1000:.0f} mm")
    print(f"     Inside radius: {R*1000:.0f} mm")
    print(f"     Allowable stress: {S/1e6:.0f} MPa")
    print(f"     Joint efficiency: {E}")
    print(f"     Corrosion allowance: {CA*1000:.0f} mm")
    print(f"   Result:")
    print(f"     MAWP (new): {MAWP/1e6:.3f} MPa")

    # After 5mm corrosion
    CA_corroded = 0.005
    MAWP_corroded = maximum_allowable_working_pressure(t_actual, R, S, E, CA_corroded)
    print(f"     MAWP (after corrosion): {MAWP_corroded/1e6:.3f} MPa")
    print(f"     Capacity reduction: {(1-MAWP_corroded/MAWP)*100:.1f}%")

    print("\n2. Hydrostatic Test Pressure")
    print("-" * 50)
    P_design = 2.0e6  # 2.0 MPa design
    S_ambient = 137e6  # Stress at ambient temperature
    S_design = 120e6   # Stress at design temperature (elevated)

    P_test = hydrostatic_test_pressure(P_design, S_ambient, S_design)

    print(f"   Design pressure: {P_design/1e6:.1f} MPa")
    print(f"   Allowable stress (ambient): {S_ambient/1e6:.0f} MPa")
    print(f"   Allowable stress (design temp): {S_design/1e6:.0f} MPa")
    print(f"   Required test pressure: {P_test/1e6:.2f} MPa")
    print(f"   Test/Design ratio: {P_test/P_design:.2f}")


def complete_design_example():
    """Complete pressure vessel design example."""
    print("\n" + "=" * 60)
    print("COMPLETE VESSEL DESIGN EXAMPLE")
    print("=" * 60)

    print("\n1. Design Parameters")
    print("-" * 50)

    vessel = PressureVesselDesign(
        design_pressure=2.5e6,      # 2.5 MPa
        design_temperature=175,      # 175°C
        inner_diameter=1.2,          # 1200 mm ID
        allowable_stress=124e6,      # 124 MPa at temperature
        joint_efficiency=0.85,
        corrosion_allowance=0.003,   # 3 mm
        head_type=HeadType.ELLIPSOIDAL_2_1,
    )

    print(f"   Service: Process vessel")
    print(f"   Design Pressure: {vessel.design_pressure/1e6:.1f} MPa")
    print(f"   Design Temperature: {vessel.design_temperature}°C")
    print(f"   Inside Diameter: {vessel.inner_diameter*1000:.0f} mm")
    print(f"   Material: SA-516 Grade 70")
    print(f"   Allowable Stress: {vessel.allowable_stress/1e6:.0f} MPa")
    print(f"   Joint Efficiency: {vessel.joint_efficiency}")
    print(f"   Corrosion Allowance: {vessel.corrosion_allowance*1000:.0f} mm")
    print(f"   Head Type: {vessel.head_type.value}")

    print("\n2. Required Thicknesses")
    print("-" * 50)

    thicknesses = vessel.calculate_thicknesses()
    t_shell = thicknesses['shell']
    t_head = thicknesses['head']

    print(f"   Shell thickness: {t_shell*1000:.2f} mm")
    print(f"   Head thickness: {t_head*1000:.2f} mm")
    print(f"   Governing stress: {thicknesses['governing_stress']}")

    # Round up to standard plate thickness
    t_shell_nom = ((t_shell * 1000) // 2 + 1) * 2 / 1000
    t_head_nom = ((t_head * 1000) // 2 + 1) * 2 / 1000

    print(f"   Nominal shell: {t_shell_nom*1000:.0f} mm")
    print(f"   Nominal head: {t_head_nom*1000:.0f} mm")

    print("\n3. MAWP Verification")
    print("-" * 50)

    MAWP = vessel.calculate_mawp(t_shell_nom)
    print(f"   MAWP with nominal thickness: {MAWP/1e6:.3f} MPa")
    print(f"   Design pressure: {vessel.design_pressure/1e6:.3f} MPa")
    print(f"   Margin: {(MAWP/vessel.design_pressure - 1)*100:.1f}%")

    print("\n4. Weight Estimate")
    print("-" * 50)

    shell_length = 3.0  # 3m cylindrical section
    weights = vessel.weight_estimate(shell_length)

    print(f"   Shell length: {shell_length} m")
    print(f"   Shell weight: {weights['shell_weight']:.0f} kg")
    print(f"   Heads weight: {weights['heads_weight']:.0f} kg")
    print(f"   Total weight: {weights['total_weight']:.0f} kg")

    print("\n5. Summary")
    print("-" * 50)
    print(f"   Vessel: {vessel.inner_diameter*1000:.0f}mm ID x {shell_length}m T/T")
    print(f"   Shell: {t_shell_nom*1000:.0f} mm thick")
    print(f"   Heads: 2:1 Ellipsoidal, {t_head_nom*1000:.0f} mm thick")
    print(f"   MAWP: {MAWP/1e6:.2f} MPa at {vessel.design_temperature}°C")
    print(f"   Empty weight: ~{weights['total_weight']:.0f} kg")


def unit_examples():
    """Show unit conversions for pressure vessel work."""
    print("\n" + "=" * 60)
    print("UNIT CONVERSIONS FOR PRESSURE VESSELS")
    print("=" * 60)

    uc = UnitConverter()

    print("\n   Common Pressure Conversions:")
    print("   " + "-" * 40)
    print(f"   1 MPa = {uc.pressure(1, 'MPa', 'psi'):.1f} psi")
    print(f"   100 psi = {uc.pressure(100, 'psi', 'MPa'):.3f} MPa")
    print(f"   1 bar = 0.1 MPa = {uc.pressure(0.1, 'MPa', 'psi'):.1f} psi")

    print("\n   Stress Conversions:")
    print("   " + "-" * 40)
    print(f"   20 ksi = {uc.pressure(20, 'ksi', 'MPa'):.1f} MPa")
    print(f"   250 MPa = {uc.pressure(250, 'MPa', 'ksi'):.1f} ksi")


def main():
    """Run all pressure vessel examples."""
    print("\n" + "#" * 60)
    print("# ASME PRESSURE VESSEL CALCULATIONS - EXAMPLES")
    print("#" * 60)

    shell_thickness_examples()
    head_thickness_examples()
    mawp_examples()
    complete_design_example()
    unit_examples()

    print("\n" + "=" * 60)
    print("EXAMPLES COMPLETE")
    print("=" * 60 + "\n")


if __name__ == "__main__":
    main()
