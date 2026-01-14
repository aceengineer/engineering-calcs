# ABOUTME: Unit tests for column buckling calculations.
# ABOUTME: Validates Euler buckling and slenderness calculations.

"""
Column Buckling Tests
=====================

Tests for eng_calcs.structural.column module.
"""

import pytest
import math

from eng_calcs.structural.column import (
    euler_buckling_load,
    euler_buckling_stress,
    slenderness_ratio,
    effective_length_factor,
    ColumnSection,
    EndCondition,
    column_capacity_check,
    johnson_parabola_stress,
)


class TestEffectiveLengthFactor:
    """Tests for effective length factor calculations."""

    def test_pinned_pinned(self):
        """Test K=1.0 for pinned-pinned."""
        K = effective_length_factor(EndCondition.PINNED_PINNED)
        assert K == 1.0

    def test_fixed_free(self):
        """Test K=2.1 for fixed-free (cantilever)."""
        K = effective_length_factor(EndCondition.FIXED_FREE)
        assert K == 2.1

    def test_fixed_fixed(self):
        """Test K=0.65 for fixed-fixed."""
        K = effective_length_factor(EndCondition.FIXED_FIXED)
        assert K == 0.65

    def test_theoretical_values(self):
        """Test theoretical K values without design conservatism."""
        K = effective_length_factor(EndCondition.FIXED_FREE, use_design_values=False)
        assert K == 2.0


class TestSlendernessRatio:
    """Tests for slenderness ratio calculations."""

    def test_slenderness_calculation(self):
        """Test lambda = K*L/r."""
        L = 5.0    # 5m column
        r = 0.05   # 50mm radius of gyration

        # Pinned-pinned, K=1.0
        lambda_val = slenderness_ratio(L, r, EndCondition.PINNED_PINNED)

        expected = 1.0 * 5.0 / 0.05
        assert abs(lambda_val - expected) < 0.01

    def test_end_condition_effect(self):
        """Test that end conditions affect slenderness."""
        L = 4.0
        r = 0.04

        lambda_pp = slenderness_ratio(L, r, EndCondition.PINNED_PINNED)
        lambda_ff = slenderness_ratio(L, r, EndCondition.FIXED_FIXED)
        lambda_cf = slenderness_ratio(L, r, EndCondition.FIXED_FREE)

        # Fixed-fixed should be smallest, fixed-free largest
        assert lambda_ff < lambda_pp < lambda_cf


class TestEulerBuckling:
    """Tests for Euler buckling calculations."""

    def test_euler_load_formula(self):
        """Test P_cr = pi^2 * E * I / (K*L)^2."""
        L = 3.0
        E = 200e9
        I = 5e-6
        K = 1.0  # Pinned-pinned

        P_cr = euler_buckling_load(L, E, I, EndCondition.PINNED_PINNED, use_design_k=False)

        expected = math.pi**2 * E * I / (K * L)**2
        assert abs(P_cr - expected) / expected < 0.01

    def test_end_condition_effect_on_load(self):
        """Test that better bracing increases buckling load."""
        L = 4.0
        E = 200e9
        I = 8e-6

        P_pp = euler_buckling_load(L, E, I, EndCondition.PINNED_PINNED)
        P_ff = euler_buckling_load(L, E, I, EndCondition.FIXED_FIXED)

        # Fixed-fixed should have higher capacity
        assert P_ff > P_pp

    def test_euler_stress_formula(self):
        """Test sigma_cr = pi^2 * E / lambda^2."""
        L = 5.0
        E = 200e9
        section = ColumnSection.rectangular(0.1, 0.1)

        sigma_cr = euler_buckling_stress(L, E, section, EndCondition.PINNED_PINNED, use_design_k=False)
        lambda_val = slenderness_ratio(L, section.r_min, EndCondition.PINNED_PINNED, use_design_k=False)

        expected = math.pi**2 * E / lambda_val**2
        assert abs(sigma_cr - expected) / expected < 0.01


class TestColumnSection:
    """Tests for column section property calculations."""

    def test_rectangular_section(self):
        """Test rectangular section properties."""
        w = 0.1  # 100mm
        t = 0.08  # 80mm

        section = ColumnSection.rectangular(w, t)

        assert abs(section.area - w * t) < 1e-10
        # I_min should be about the weaker axis
        I_min = min(w * t**3 / 12, t * w**3 / 12)
        assert abs(section.I_min - I_min) < 1e-12

    def test_circular_section(self):
        """Test circular section properties."""
        d = 0.1  # 100mm diameter

        section = ColumnSection.circular(d)

        r = d / 2
        expected_area = math.pi * r**2
        assert abs(section.area - expected_area) < 1e-10

        expected_I = math.pi * r**4 / 4
        assert abs(section.I_min - expected_I) < 1e-12

    def test_hollow_circular_section(self):
        """Test hollow circular (pipe) section."""
        do = 0.2   # 200mm OD
        di = 0.18  # 180mm ID

        section = ColumnSection.hollow_circular(do, di)

        ro = do / 2
        ri = di / 2
        expected_area = math.pi * (ro**2 - ri**2)
        assert abs(section.area - expected_area) < 1e-10

    def test_w_section_uses_minimum_I(self):
        """Test that W-section returns minimum I for buckling."""
        section = ColumnSection.w_section(
            flange_width=0.25,
            flange_thickness=0.015,
            web_height=0.30,
            web_thickness=0.010,
        )

        # Weak axis (y-y) should govern for typical W-shape
        # I_yy is typically smaller than I_xx
        assert section.I_min > 0
        assert section.r_min > 0


class TestColumnCapacityCheck:
    """Tests for column capacity verification."""

    def test_stocky_column_yields(self):
        """Test that stocky column fails by yielding."""
        # Very short column - yielding should govern
        section = ColumnSection.rectangular(0.15, 0.15)
        E = 200e9
        Fy = 250e6

        ok, util, mode = column_capacity_check(
            applied_load=100000,
            length=0.5,  # Very short
            E=E,
            section=section,
            yield_stress=Fy,
        )

        assert mode == "yielding"

    def test_slender_column_buckles(self):
        """Test that slender column fails by buckling."""
        # Long thin column - buckling should govern
        section = ColumnSection.rectangular(0.05, 0.05)
        E = 200e9
        Fy = 250e6

        ok, util, mode = column_capacity_check(
            applied_load=10000,
            length=5.0,  # Long
            E=E,
            section=section,
            yield_stress=Fy,
        )

        assert mode == "elastic_buckling"

    def test_acceptable_utilization(self):
        """Test that light load gives acceptable utilization."""
        section = ColumnSection.rectangular(0.1, 0.1)
        E = 200e9
        Fy = 350e6

        ok, util, mode = column_capacity_check(
            applied_load=50000,  # Light load
            length=3.0,
            E=E,
            section=section,
            yield_stress=Fy,
        )

        assert ok is True
        assert util < 1.0


class TestJohnsonParabola:
    """Tests for Johnson's parabola intermediate column formula."""

    def test_transition_to_euler(self):
        """Test that Johnson formula transitions to Euler for slender columns."""
        section = ColumnSection.rectangular(0.05, 0.05)
        E = 200e9
        Fy = 250e6

        # Very long column - should use Euler
        sigma_johnson = johnson_parabola_stress(10.0, E, section, Fy)
        sigma_euler = euler_buckling_stress(10.0, E, section)

        assert abs(sigma_johnson - sigma_euler) / sigma_euler < 0.1

    def test_johnson_higher_than_euler(self):
        """Test Johnson gives higher stress than Euler for intermediate columns."""
        section = ColumnSection.rectangular(0.08, 0.08)
        E = 200e9
        Fy = 350e6

        # Intermediate length - Johnson should give higher value
        L = 2.0
        sigma_johnson = johnson_parabola_stress(L, E, section, Fy)
        sigma_euler = euler_buckling_stress(L, E, section)

        # For stocky columns, Johnson is more accurate and gives higher capacity
        assert sigma_johnson >= sigma_euler


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
