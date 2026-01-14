#!/usr/bin/env python3
# ABOUTME: Example usage of marine engineering calculations.
# ABOUTME: Demonstrates wave loading and hydrostatics analysis.

"""
Marine Engineering Examples
===========================

This script demonstrates the usage of the eng_calcs marine module
for wave loading and hydrostatic calculations.
"""

from eng_calcs.marine import (
    WaveParameters,
    MorisonCoefficients,
    wave_kinematics,
    regular_wave_profile,
    morison_force,
    morison_distributed,
    keulegan_carpenter_number,
    drag_inertia_ratio,
    buoyancy_force,
    hydrostatic_pressure,
    vessel_displacement,
    metacentric_height,
    roll_period,
    spar_hydrostatics,
    bm_rectangular_barge,
    tonnes_per_cm_immersion,
)


def wave_loading_examples():
    """Demonstrate wave loading calculations using Morison equation."""
    print("=" * 60)
    print("WAVE LOADING EXAMPLES")
    print("=" * 60)

    # Define wave parameters
    wave = WaveParameters(
        height=8.0,      # 8m wave height
        period=12.0,     # 12s period
        depth=80.0,      # 80m water depth
    )

    print("\n1. Wave Properties")
    print("-" * 50)
    print(f"   Wave Height: {wave.height} m")
    print(f"   Wave Period: {wave.period} s")
    print(f"   Water Depth: {wave.depth} m")
    print(f"   Wavelength: {wave.wavelength:.1f} m")
    print(f"   Wave Number: {wave.wave_number:.4f} rad/m")
    print(f"   Phase Velocity: {wave.phase_velocity:.2f} m/s")
    print(f"   d/L ratio: {wave.depth/wave.wavelength:.3f}")

    if wave.depth / wave.wavelength > 0.5:
        print("   --> Deep water conditions")
    elif wave.depth / wave.wavelength < 0.05:
        print("   --> Shallow water conditions")
    else:
        print("   --> Intermediate depth conditions")

    print("\n2. Wave Kinematics at Surface")
    print("-" * 50)
    # Calculate kinematics at still water level, at wave crest (t=0)
    u, w, ax, az = wave_kinematics(wave, x=0.0, z=0.0, t=0.0)
    print(f"   At SWL, under wave crest:")
    print(f"     Horizontal velocity: {u:.2f} m/s")
    print(f"     Vertical velocity: {w:.2f} m/s")
    print(f"     Horizontal acceleration: {ax:.2f} m/s^2")
    print(f"     Vertical acceleration: {az:.2f} m/s^2")

    # At different depths
    print("\n   Velocity profile with depth:")
    for z in [0, -10, -20, -40, -60, -80]:
        if z >= -wave.depth:
            u, w, ax, az = wave_kinematics(wave, x=0.0, z=float(z), t=0.0)
            print(f"     z = {z:4d}m: u = {u:6.2f} m/s")

    print("\n3. Wave Surface Elevation")
    print("-" * 50)
    print("   Surface profile at t=0:")
    for x in range(0, int(wave.wavelength) + 1, int(wave.wavelength / 8)):
        eta = regular_wave_profile(wave, float(x), 0.0)
        print(f"     x = {x:5.0f}m: eta = {eta:+6.2f} m")

    print("\n4. Morison Force on Vertical Pile")
    print("-" * 50)
    diameter = 2.0  # 2m diameter pile
    coeffs = MorisonCoefficients(Cd=1.0, Cm=2.0)

    # Calculate KC number
    KC = keulegan_carpenter_number(wave, diameter, 0.0)
    DI_ratio = drag_inertia_ratio(wave, diameter, coeffs)

    print(f"   Pile diameter: {diameter} m")
    print(f"   Drag coefficient Cd: {coeffs.Cd}")
    print(f"   Inertia coefficient Cm: {coeffs.Cm}")
    print(f"   Keulegan-Carpenter number: {KC:.1f}")
    print(f"   Drag/Inertia ratio: {DI_ratio:.2f}")

    if KC < 3:
        print("   --> Inertia-dominated regime")
    elif KC < 15:
        print("   --> Intermediate regime")
    else:
        print("   --> Drag-dominated regime")

    print("\n5. Total Wave Force on Pile")
    print("-" * 50)
    # Pile from seabed to +5m above SWL
    F_total, V_base, M_base = morison_distributed(
        wave=wave,
        diameter=diameter,
        bottom_elevation=-wave.depth,
        top_elevation=5.0,
        x=0.0,
        t=0.0,  # At wave crest
        coeffs=coeffs,
    )
    print(f"   Pile extends: seabed to +5m")
    print(f"   At wave crest (maximum load):")
    print(f"     Total horizontal force: {F_total/1000:.1f} kN")
    print(f"     Base shear: {V_base/1000:.1f} kN")
    print(f"     Overturning moment at seabed: {M_base/1000:.1f} kN-m")


def hydrostatics_examples():
    """Demonstrate hydrostatic calculations."""
    print("\n" + "=" * 60)
    print("HYDROSTATICS EXAMPLES")
    print("=" * 60)

    print("\n1. Hydrostatic Pressure")
    print("-" * 50)
    for depth in [10, 50, 100, 500]:
        P = hydrostatic_pressure(float(depth))
        print(f"   At {depth}m depth: {P/1e6:.2f} MPa ({P/101325:.1f} atm)")

    print("\n2. Buoyancy Force")
    print("-" * 50)
    # Example: Subsea structure
    volume = 50.0  # 50 m^3 displaced
    F_buoy = buoyancy_force(volume)
    print(f"   Displaced volume: {volume} m^3")
    print(f"   Buoyancy force: {F_buoy/1000:.1f} kN")
    print(f"   Equivalent mass: {F_buoy/9.81:.1f} kg")

    print("\n3. Vessel Displacement")
    print("-" * 50)
    # Example: Offshore supply vessel
    L = 80.0   # Length 80m
    B = 18.0   # Beam 18m
    T = 5.5    # Draft 5.5m
    Cb = 0.75  # Block coefficient

    V, Delta = vessel_displacement(L, B, T, Cb)
    print(f"   Vessel dimensions: {L} x {B} x {T} m")
    print(f"   Block coefficient: {Cb}")
    print(f"   Displaced volume: {V:.1f} m^3")
    print(f"   Displacement: {Delta/1000:.1f} tonnes")

    print("\n4. Stability - Rectangular Barge")
    print("-" * 50)
    # Flat-bottomed barge
    L_barge = 60.0
    B_barge = 15.0
    T_barge = 3.0
    KG = 4.0  # Center of gravity 4m above keel

    BM_T, BM_L = bm_rectangular_barge(B_barge, L_barge, T_barge)
    KB = T_barge / 2
    KM_T = KB + BM_T
    GM = metacentric_height(KG, KM_T)

    print(f"   Barge: {L_barge} x {B_barge} m, draft {T_barge} m")
    print(f"   KB (center of buoyancy): {KB:.2f} m")
    print(f"   BM (metacentric radius): {BM_T:.2f} m")
    print(f"   KM (height of metacentre): {KM_T:.2f} m")
    print(f"   KG (center of gravity): {KG:.2f} m")
    print(f"   GM (metacentric height): {GM:.2f} m")

    if GM > 0:
        T_roll = roll_period(B_barge, GM)
        print(f"   --> Stable (GM > 0)")
        print(f"   Estimated roll period: {T_roll:.1f} s")
    else:
        print(f"   --> UNSTABLE (GM < 0)")

    # Waterplane properties
    Aw = L_barge * B_barge
    TPC = tonnes_per_cm_immersion(Aw)
    print(f"   Waterplane area: {Aw:.1f} m^2")
    print(f"   TPC (tonnes per cm): {TPC:.2f} t/cm")

    print("\n5. Spar Platform Hydrostatics")
    print("-" * 50)
    # Deep draft spar
    props = spar_hydrostatics(
        diameter=40.0,
        draft=150.0,
        freeboard=20.0,
        KG=70.0,
    )

    print(f"   Spar diameter: 40 m")
    print(f"   Draft: 150 m, Freeboard: 20 m")
    print(f"   KG: 70 m")
    print(f"   Results:")
    print(f"     Displacement: {props['displacement_tonnes']:.0f} tonnes")
    print(f"     KB: {props['KB']:.1f} m")
    print(f"     BM: {props['BM']:.3f} m")
    print(f"     KM: {props['KM']:.2f} m")
    print(f"     GM: {props['GM']:.2f} m")
    print(f"     Stable: {props['stable']}")


def main():
    """Run all marine engineering examples."""
    print("\n" + "#" * 60)
    print("# MARINE ENGINEERING CALCULATIONS - EXAMPLES")
    print("#" * 60)

    wave_loading_examples()
    hydrostatics_examples()

    print("\n" + "=" * 60)
    print("EXAMPLES COMPLETE")
    print("=" * 60 + "\n")


if __name__ == "__main__":
    main()
