# ABOUTME: Unit tests for ASME pressure vessel calculations.
# ABOUTME: Validates shell and head thickness formulas.

"""
Pressure Vessel Tests
=====================

Tests for eng_calcs.pressure_vessel.asme module.
"""

import pytest
import math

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


class TestCylindricalShell:
    """Tests for cylindrical shell thickness calculations."""

    def test_basic_calculation(self):
        """Test basic shell thickness calculation."""
        P = 1.5e6   # 1.5 MPa
        R = 0.5     # 500 mm
        S = 137e6   # 137 MPa
        E = 1.0

        t, governing = cylindrical_shell_thickness(P, R, S, E)

        assert t > 0
        assert governing in ["circumferential", "longitudinal"]

    def test_circumferential_governs(self):
        """Test that circumferential stress typically governs."""
        # For typical vessels, circumferential (hoop) stress governs
        t, governing = cylindrical_shell_thickness(1e6, 0.5, 137e6, 1.0)

        assert governing == "circumferential"

    def test_corrosion_allowance_added(self):
        """Test that corrosion allowance is added to thickness."""
        P, R, S, E = 1e6, 0.5, 137e6, 1.0
        CA = 0.003  # 3 mm

        t_no_ca, _ = cylindrical_shell_thickness(P, R, S, E, 0.0)
        t_with_ca, _ = cylindrical_shell_thickness(P, R, S, E, CA)

        assert abs(t_with_ca - t_no_ca - CA) < 1e-6

    def test_joint_efficiency_effect(self):
        """Test that lower joint efficiency increases thickness."""
        P, R, S = 1e6, 0.5, 137e6

        t_full, _ = cylindrical_shell_thickness(P, R, S, 1.0)
        t_85, _ = cylindrical_shell_thickness(P, R, S, 0.85)

        assert t_85 > t_full

    def test_high_pressure_limit(self):
        """Test that high pressure raises ValueError."""
        # Very high pressure exceeds thin-wall limit
        with pytest.raises(ValueError, match="exceeds limit"):
            cylindrical_shell_thickness(100e6, 0.5, 137e6, 0.85)


class TestSphericalShell:
    """Tests for spherical shell thickness calculations."""

    def test_sphere_thinner_than_cylinder(self):
        """Test that sphere is thinner than cylinder for same conditions."""
        P, R, S, E = 2e6, 0.5, 137e6, 0.85

        t_cyl, _ = cylindrical_shell_thickness(P, R, S, E)
        t_sph = spherical_shell_thickness(P, R, S, E)

        assert t_sph < t_cyl

    def test_sphere_half_of_cylinder(self):
        """Test sphere is approximately half cylinder thickness."""
        # At low pressure (thin wall), sphere ~= cylinder / 2
        P, R, S, E = 0.5e6, 0.5, 137e6, 1.0

        t_cyl, _ = cylindrical_shell_thickness(P, R, S, E)
        t_sph = spherical_shell_thickness(P, R, S, E)

        ratio = t_sph / t_cyl
        assert 0.45 < ratio < 0.55


class TestHeadThickness:
    """Tests for pressure vessel head thickness calculations."""

    def test_hemispherical_equals_sphere(self):
        """Test hemispherical head equals spherical shell."""
        P, R, S, E, CA = 1.5e6, 0.5, 137e6, 0.85, 0.003

        t_hemi = hemispherical_head_thickness(P, R, S, E, CA)
        t_sphere = spherical_shell_thickness(P, R, S, E, CA)

        assert abs(t_hemi - t_sphere) < 1e-10

    def test_ellipsoidal_thicker_than_hemisphere(self):
        """Test 2:1 ellipsoidal is thicker than hemisphere."""
        P, D, S, E, CA = 1.5e6, 1.0, 137e6, 0.85, 0.003

        t_hemi = hemispherical_head_thickness(P, D/2, S, E, CA)
        t_ellip = ellipsoidal_head_thickness(P, D, S, E, CA)

        assert t_ellip > t_hemi

    def test_torispherical_thicker_than_ellipsoidal(self):
        """Test torispherical is thicker than ellipsoidal."""
        P, D, S, E, CA = 1.5e6, 1.0, 137e6, 0.85, 0.003

        t_ellip = ellipsoidal_head_thickness(P, D, S, E, CA)
        t_toris = torispherical_head_thickness(P, D, S, E, CA)

        assert t_toris > t_ellip

    def test_flat_head_thickest(self):
        """Test flat head is thickest of all types."""
        P, D, S, E, CA = 1.5e6, 1.0, 137e6, 0.85, 0.003

        t_hemi = hemispherical_head_thickness(P, D/2, S, E, CA)
        t_flat = flat_head_thickness(P, D, S, 0.33, E, CA)

        assert t_flat > t_hemi

    def test_head_ranking(self):
        """Test complete ranking of head thicknesses."""
        P, D, S, E, CA = 2.0e6, 1.2, 137e6, 0.85, 0.003

        t_hemi = hemispherical_head_thickness(P, D/2, S, E, CA)
        t_ellip = ellipsoidal_head_thickness(P, D, S, E, CA)
        t_toris = torispherical_head_thickness(P, D, S, E, CA)
        t_flat = flat_head_thickness(P, D, S, 0.33, E, CA)

        # Ranking: hemisphere < ellipsoidal < torispherical < flat
        assert t_hemi < t_ellip < t_toris < t_flat


class TestMAWP:
    """Tests for maximum allowable working pressure calculations."""

    def test_mawp_inverse_of_thickness(self):
        """Test MAWP calculation is inverse of thickness calculation."""
        P_design = 2.0e6
        R = 0.5
        S = 137e6
        E = 0.85

        # Calculate required thickness
        t_req, _ = cylindrical_shell_thickness(P_design, R, S, E)

        # Calculate MAWP for that thickness
        MAWP = maximum_allowable_working_pressure(t_req, R, S, E)

        # MAWP should equal design pressure
        assert abs(MAWP - P_design) / P_design < 0.01

    def test_corrosion_reduces_mawp(self):
        """Test that corrosion reduces MAWP."""
        t = 0.012
        R = 0.5
        S = 137e6
        E = 0.85

        MAWP_new = maximum_allowable_working_pressure(t, R, S, E, 0.0)
        MAWP_corroded = maximum_allowable_working_pressure(t, R, S, E, 0.003)

        assert MAWP_corroded < MAWP_new

    def test_spherical_higher_mawp(self):
        """Test spherical vessel has higher MAWP for same thickness."""
        t = 0.010
        R = 0.5
        S = 137e6
        E = 0.85

        MAWP_cyl = maximum_allowable_working_pressure(t, R, S, E, vessel_type="cylindrical")
        MAWP_sph = maximum_allowable_working_pressure(t, R, S, E, vessel_type="spherical")

        assert MAWP_sph > MAWP_cyl


class TestHydrostaticTest:
    """Tests for hydrostatic test pressure calculations."""

    def test_minimum_ratio(self):
        """Test minimum 1.3x design pressure."""
        P_design = 2.0e6
        S_ambient = 137e6
        S_design = 137e6  # Same stress ratio

        P_test = hydrostatic_test_pressure(P_design, S_ambient, S_design)

        assert P_test >= 1.3 * P_design

    def test_temperature_adjustment(self):
        """Test temperature adjustment increases test pressure."""
        P_design = 2.0e6
        S_ambient = 137e6
        S_design = 120e6  # Lower stress at elevated temp

        P_test = hydrostatic_test_pressure(P_design, S_ambient, S_design)

        # Should be higher than 1.3x due to stress ratio
        expected = 1.3 * P_design * (S_ambient / S_design)
        assert abs(P_test - expected) < 1.0


class TestPressureVesselDesign:
    """Tests for PressureVesselDesign class."""

    def test_design_creation(self):
        """Test vessel design object creation."""
        vessel = PressureVesselDesign(
            design_pressure=1.5e6,
            design_temperature=150,
            inner_diameter=1.0,
            allowable_stress=137e6,
            joint_efficiency=0.85,
            corrosion_allowance=0.003,
        )

        assert vessel.design_pressure == 1.5e6
        assert vessel.inner_diameter == 1.0

    def test_thickness_calculation(self):
        """Test thickness calculation method."""
        vessel = PressureVesselDesign(
            design_pressure=2.0e6,
            design_temperature=175,
            inner_diameter=1.2,
            allowable_stress=124e6,
            joint_efficiency=0.85,
            corrosion_allowance=0.003,
            head_type=HeadType.ELLIPSOIDAL_2_1,
        )

        thicknesses = vessel.calculate_thicknesses()

        assert 'shell' in thicknesses
        assert 'head' in thicknesses
        assert thicknesses['shell'] > 0
        assert thicknesses['head'] > 0

    def test_mawp_calculation(self):
        """Test MAWP calculation from actual thickness."""
        vessel = PressureVesselDesign(
            design_pressure=1.5e6,
            design_temperature=100,
            inner_diameter=1.0,
            allowable_stress=137e6,
        )

        MAWP = vessel.calculate_mawp(0.015)  # 15mm actual thickness

        assert MAWP > vessel.design_pressure

    def test_weight_estimate(self):
        """Test weight estimation method."""
        vessel = PressureVesselDesign(
            design_pressure=1.5e6,
            design_temperature=100,
            inner_diameter=1.0,
            allowable_stress=137e6,
            head_type=HeadType.HEMISPHERICAL,
        )

        weights = vessel.weight_estimate(shell_length=2.0)

        assert 'shell_weight' in weights
        assert 'heads_weight' in weights
        assert 'total_weight' in weights
        assert weights['total_weight'] > 0

    def test_different_head_types(self):
        """Test different head types give different thicknesses."""
        base_params = {
            'design_pressure': 2.0e6,
            'design_temperature': 150,
            'inner_diameter': 1.5,
            'allowable_stress': 137e6,
            'joint_efficiency': 0.85,
        }

        thicknesses = {}
        for head_type in HeadType:
            vessel = PressureVesselDesign(**base_params, head_type=head_type)
            result = vessel.calculate_thicknesses()
            thicknesses[head_type] = result['head']

        # All should be different
        values = list(thicknesses.values())
        assert len(set([round(v, 6) for v in values])) > 1


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
