# Engineering Calculations Library

A Python library providing validated engineering calculations for structural, marine, and pressure vessel applications. All formulas are derived from authoritative sources including ASME BPVC, DNV standards, Roark's Formulas, and classical mechanics theory.

## Features

- **Structural Analysis**
  - Beam bending, shear, and deflection calculations
  - Euler column buckling analysis
  - Plate buckling per DNV methodology
  - Section property calculations

- **Marine Engineering**
  - Wave loading using Morison equation
  - Linear wave theory kinematics
  - Hydrostatic calculations
  - Vessel stability analysis

- **Pressure Vessels**
  - ASME BPVC Section VIII Division 1 calculations
  - Shell and head thickness design
  - MAWP calculations
  - Hydrostatic test pressure

- **Unit Conversions**
  - SI/Imperial conversion utilities
  - Length, force, pressure, mass, moment

## Installation

### From Source

```bash
git clone https://github.com/aceengineer/engineering-calcs.git
cd engineering-calcs
pip install -e .
```

### Development Installation

```bash
pip install -e ".[dev]"
```

## Quick Start

### Beam Analysis

```python
from eng_calcs.structural import simply_supported_uniform_load

# Simply supported beam with uniform load
# 6m span, 10 kN/m uniform load, steel beam
result = simply_supported_uniform_load(
    length=6.0,           # meters
    load_intensity=10000, # N/m
    E=200e9,              # Pa (steel)
    I=222e-6,             # m^4 (W310x97 approx)
)

print(f"Max Moment: {result.max_moment/1000:.1f} kN-m")
print(f"Max Deflection: {result.max_deflection*1000:.2f} mm")
```

### Column Buckling

```python
from eng_calcs.structural import euler_buckling_load, ColumnSection, EndCondition

# Steel column buckling analysis
section = ColumnSection.w_section(
    flange_width=0.25,
    flange_thickness=0.015,
    web_height=0.30,
    web_thickness=0.010,
)

P_cr = euler_buckling_load(
    length=5.0,           # meters
    E=200e9,              # Pa
    I=section.I_min,
    end_condition=EndCondition.PINNED_PINNED,
)

print(f"Critical Load: {P_cr/1000:.1f} kN")
```

### Wave Loading

```python
from eng_calcs.marine import WaveParameters, morison_distributed

# Define wave conditions
wave = WaveParameters(
    height=8.0,   # meters
    period=12.0,  # seconds
    depth=80.0,   # meters
)

# Calculate force on vertical pile
F_total, V_base, M_base = morison_distributed(
    wave=wave,
    diameter=2.0,          # meters
    bottom_elevation=-80,  # at seabed
    top_elevation=5.0,     # above SWL
)

print(f"Total Force: {F_total/1000:.1f} kN")
print(f"Base Moment: {M_base/1000:.1f} kN-m")
```

### Pressure Vessel Design

```python
from eng_calcs.pressure_vessel import PressureVesselDesign, HeadType

# Design a pressure vessel
vessel = PressureVesselDesign(
    design_pressure=2.5e6,      # Pa (2.5 MPa)
    design_temperature=175,      # degrees C
    inner_diameter=1.2,          # meters
    allowable_stress=124e6,      # Pa
    joint_efficiency=0.85,
    corrosion_allowance=0.003,   # meters (3mm)
    head_type=HeadType.ELLIPSOIDAL_2_1,
)

thicknesses = vessel.calculate_thicknesses()
print(f"Shell: {thicknesses['shell']*1000:.2f} mm")
print(f"Head: {thicknesses['head']*1000:.2f} mm")
```

### Unit Conversion

```python
from eng_calcs.units import UnitConverter

uc = UnitConverter()

# Convert stress
stress_mpa = 250
stress_ksi = uc.pressure(stress_mpa, "MPa", "ksi")
print(f"{stress_mpa} MPa = {stress_ksi:.2f} ksi")

# Convert length
length_m = 3.5
length_ft = uc.length(length_m, "m", "ft")
print(f"{length_m} m = {length_ft:.2f} ft")
```

## Examples

Complete examples are provided in the `examples/` directory:

- `structural_example.py` - Beam, column, and plate analysis
- `marine_example.py` - Wave loading and hydrostatics
- `pressure_vessel_example.py` - ASME vessel design

Run examples:

```bash
python examples/structural_example.py
python examples/marine_example.py
python examples/pressure_vessel_example.py
```

## Testing

Run the test suite:

```bash
pytest
```

With coverage:

```bash
pytest --cov=eng_calcs --cov-report=term-missing
```

## Module Reference

### Structural (`eng_calcs.structural`)

| Function/Class | Description |
|---------------|-------------|
| `simply_supported_point_load()` | Beam with point load |
| `simply_supported_uniform_load()` | Beam with uniform load |
| `cantilever_point_load()` | Cantilever with point load |
| `cantilever_uniform_load()` | Cantilever with uniform load |
| `BeamAnalysis` | Multiple load analysis |
| `BeamSection` | Section properties |
| `euler_buckling_load()` | Critical buckling load |
| `euler_buckling_stress()` | Critical buckling stress |
| `slenderness_ratio()` | Column slenderness |
| `ColumnSection` | Column section properties |
| `plate_buckling_stress()` | Plate buckling stress |
| `dnv_plate_buckling()` | DNV plate assessment |

### Marine (`eng_calcs.marine`)

| Function/Class | Description |
|---------------|-------------|
| `WaveParameters` | Wave definition |
| `wave_kinematics()` | Velocity and acceleration |
| `regular_wave_profile()` | Surface elevation |
| `morison_force()` | Force per unit length |
| `morison_distributed()` | Integrated wave force |
| `keulegan_carpenter_number()` | KC number |
| `buoyancy_force()` | Archimedes buoyancy |
| `hydrostatic_pressure()` | Pressure at depth |
| `vessel_displacement()` | Ship displacement |
| `metacentric_height()` | Stability GM |
| `spar_hydrostatics()` | Spar platform properties |

### Pressure Vessel (`eng_calcs.pressure_vessel`)

| Function/Class | Description |
|---------------|-------------|
| `cylindrical_shell_thickness()` | UG-27 cylinder |
| `spherical_shell_thickness()` | UG-27 sphere |
| `ellipsoidal_head_thickness()` | UG-32(d) 2:1 head |
| `hemispherical_head_thickness()` | Hemisphere head |
| `torispherical_head_thickness()` | UG-32(e) F&D head |
| `flat_head_thickness()` | UG-34 flat head |
| `maximum_allowable_working_pressure()` | MAWP |
| `hydrostatic_test_pressure()` | UG-99 test pressure |
| `PressureVesselDesign` | Complete design class |

### Units (`eng_calcs.units`)

| Method | Description |
|--------|-------------|
| `length()` | m, mm, ft, in |
| `force()` | N, kN, lbf, kip |
| `pressure()` | Pa, kPa, MPa, psi, ksi |
| `mass()` | kg, tonne, lb, ton |
| `moment()` | Nm, kNm, lbft, kipft |

## Technical References

- ASME BPVC Section VIII, Division 1
- DNV-RP-C201 Buckling Strength of Plated Structures
- DNV-RP-C205 Environmental Conditions and Environmental Loads
- Roark's Formulas for Stress and Strain, 8th Edition
- Timoshenko & Gere, Theory of Elastic Stability
- Dean & Dalrymple, Water Wave Mechanics for Engineers and Scientists
- Rawson & Tupper, Basic Ship Theory

## License

MIT License - see LICENSE file for details.

## Contributing

Contributions welcome. Please ensure:

1. All calculations include formula documentation in docstrings
2. Unit tests validate against known analytical solutions
3. Type hints are provided for all public functions
4. Examples demonstrate typical usage

## Disclaimer

These calculations are provided for educational and preliminary design purposes. All engineering designs must be verified by qualified engineers and comply with applicable codes and standards. The authors assume no liability for the use of these calculations.
