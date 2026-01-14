# ABOUTME: Unit tests for beam analysis calculations.
# ABOUTME: Validates beam bending, shear, and deflection formulas.

"""
Beam Analysis Tests
===================

Tests for eng_calcs.structural.beam module.
Validates calculations against known analytical solutions.
"""

import pytest
import math

from eng_calcs.structural.beam import (
    simply_supported_point_load,
    simply_supported_uniform_load,
    cantilever_point_load,
    cantilever_uniform_load,
    BeamSection,
    BeamAnalysis,
    SupportType,
)


class TestSimplySupportedPointLoad:
    """Tests for simply supported beam with point load."""

    def test_central_load_moment(self):
        """Test maximum moment for central point load."""
        # M_max = P*L/4 for central load
        L = 6.0
        P = 10000.0
        E = 200e9
        I = 1e-5

        result = simply_supported_point_load(L, P, L/2, E, I)

        expected_moment = P * L / 4
        assert abs(result.max_moment - expected_moment) < 1.0

    def test_central_load_reactions(self):
        """Test reactions are equal for central load."""
        result = simply_supported_point_load(10.0, 20000.0, 5.0, 200e9, 1e-5)

        assert abs(result.reaction_left - result.reaction_right) < 0.01
        assert abs(result.reaction_left - 10000.0) < 1.0

    def test_off_center_load_reactions(self):
        """Test reactions for off-center load sum to total load."""
        L = 8.0
        P = 15000.0
        a = 3.0  # Load at 3m from left

        result = simply_supported_point_load(L, P, a, 200e9, 1e-5)

        # R_A + R_B = P
        assert abs(result.reaction_left + result.reaction_right - P) < 1.0

        # R_A = P*b/L where b = L - a
        expected_R_A = P * (L - a) / L
        assert abs(result.reaction_left - expected_R_A) < 1.0

    def test_central_load_deflection(self):
        """Test deflection for central point load."""
        # delta = P*L^3 / (48*E*I)
        L = 4.0
        P = 5000.0
        E = 200e9
        I = 8e-6

        result = simply_supported_point_load(L, P, L/2, E, I)

        expected_deflection = P * L**3 / (48 * E * I)
        assert abs(result.max_deflection - expected_deflection) < 1e-6

    def test_invalid_position_raises_error(self):
        """Test that load position outside beam raises error."""
        with pytest.raises(ValueError):
            simply_supported_point_load(5.0, 1000.0, 6.0, 200e9, 1e-5)

        with pytest.raises(ValueError):
            simply_supported_point_load(5.0, 1000.0, -1.0, 200e9, 1e-5)


class TestSimplySupportedUniformLoad:
    """Tests for simply supported beam with uniform load."""

    def test_uniform_load_moment(self):
        """Test maximum moment for uniform load."""
        # M_max = w*L^2/8
        L = 6.0
        w = 5000.0  # N/m
        E = 200e9
        I = 1e-5

        result = simply_supported_uniform_load(L, w, E, I)

        expected_moment = w * L**2 / 8
        assert abs(result.max_moment - expected_moment) < 1.0

    def test_uniform_load_shear(self):
        """Test maximum shear for uniform load."""
        # V_max = w*L/2
        L = 8.0
        w = 3000.0

        result = simply_supported_uniform_load(L, w, 200e9, 1e-5)

        expected_shear = w * L / 2
        assert abs(result.max_shear - expected_shear) < 1.0

    def test_uniform_load_deflection(self):
        """Test maximum deflection for uniform load."""
        # delta = 5*w*L^4 / (384*E*I)
        L = 5.0
        w = 4000.0
        E = 200e9
        I = 5e-6

        result = simply_supported_uniform_load(L, w, E, I)

        expected_deflection = 5 * w * L**4 / (384 * E * I)
        assert abs(result.max_deflection - expected_deflection) < 1e-6

    def test_reactions_symmetric(self):
        """Test reactions are equal for uniform load."""
        L = 10.0
        w = 2000.0

        result = simply_supported_uniform_load(L, w, 200e9, 1e-5)

        expected_reaction = w * L / 2
        assert abs(result.reaction_left - expected_reaction) < 1.0
        assert abs(result.reaction_right - expected_reaction) < 1.0


class TestCantileverPointLoad:
    """Tests for cantilever beam with point load."""

    def test_end_load_moment(self):
        """Test maximum moment for end point load."""
        # M_max = P*L at fixed end
        L = 3.0
        P = 8000.0

        result = cantilever_point_load(L, P, L, 200e9, 1e-5)

        expected_moment = P * L
        assert abs(result.max_moment - expected_moment) < 1.0

    def test_end_load_deflection(self):
        """Test deflection for end point load."""
        # delta = P*L^3 / (3*E*I)
        L = 2.5
        P = 6000.0
        E = 200e9
        I = 3e-6

        result = cantilever_point_load(L, P, L, E, I)

        expected_deflection = P * L**3 / (3 * E * I)
        assert abs(result.max_deflection - expected_deflection) < 1e-6

    def test_reaction_equals_load(self):
        """Test reaction at fixed end equals applied load."""
        P = 12000.0
        result = cantilever_point_load(4.0, P, 4.0, 200e9, 1e-5)

        assert abs(result.reaction_left - P) < 1.0


class TestCantileverUniformLoad:
    """Tests for cantilever beam with uniform load."""

    def test_uniform_load_moment(self):
        """Test maximum moment for uniform load on cantilever."""
        # M_max = w*L^2/2 at fixed end
        L = 4.0
        w = 3000.0

        result = cantilever_uniform_load(L, w, 200e9, 1e-5)

        expected_moment = w * L**2 / 2
        assert abs(result.max_moment - expected_moment) < 1.0

    def test_uniform_load_deflection(self):
        """Test deflection for uniform load on cantilever."""
        # delta = w*L^4 / (8*E*I)
        L = 3.0
        w = 4000.0
        E = 200e9
        I = 4e-6

        result = cantilever_uniform_load(L, w, E, I)

        expected_deflection = w * L**4 / (8 * E * I)
        assert abs(result.max_deflection - expected_deflection) < 1e-6


class TestBeamSection:
    """Tests for beam section property calculations."""

    def test_rectangular_section_area(self):
        """Test area calculation for rectangular section."""
        width = 0.1   # 100 mm
        height = 0.2  # 200 mm

        section = BeamSection.rectangular(width, height)

        expected_area = width * height
        assert abs(section.area - expected_area) < 1e-10

    def test_rectangular_section_inertia(self):
        """Test I_xx for rectangular section."""
        width = 0.1
        height = 0.2

        section = BeamSection.rectangular(width, height)

        expected_I = width * height**3 / 12
        assert abs(section.I_xx - expected_I) < 1e-12

    def test_circular_section_area(self):
        """Test area for circular section."""
        d = 0.1  # 100 mm diameter

        section = BeamSection.circular(d)

        expected_area = math.pi * (d/2)**2
        assert abs(section.area - expected_area) < 1e-10

    def test_i_section_symmetry(self):
        """Test I-section has correct y_max."""
        section = BeamSection.i_section(
            flange_width=0.15,
            flange_thickness=0.01,
            web_height=0.18,
            web_thickness=0.008,
        )

        total_height = 0.18 + 2 * 0.01
        assert abs(section.y_max - total_height/2) < 1e-10


class TestBeamAnalysis:
    """Tests for BeamAnalysis class with multiple loads."""

    def test_superposition(self):
        """Test that multiple loads use superposition correctly."""
        E = 200e9
        I = 1e-5
        L = 6.0

        # Two equal point loads at L/3 and 2L/3
        beam = BeamAnalysis(L, E, I, SupportType.SIMPLY_SUPPORTED)
        beam.add_point_load(10000, 2.0)
        beam.add_point_load(10000, 4.0)

        result = beam.analyze()

        # Total reactions should equal total load
        total_load = 20000.0
        assert abs(result.reaction_left + result.reaction_right - total_load) < 1.0

    def test_no_loads_raises_error(self):
        """Test that analyzing without loads raises error."""
        beam = BeamAnalysis(5.0, 200e9, 1e-5)

        with pytest.raises(ValueError, match="No loads applied"):
            beam.analyze()


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
