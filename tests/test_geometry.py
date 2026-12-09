"""Tests for blade section geometry, using synthetic profiles with known answers."""

import numpy as np
import pytest

from mm92_twin.geometry import (
    find_chord_endpoints,
    identify_trailing_edge,
    max_thickness,
    section_properties,
)


def naca_symmetric(thickness: float, chord: float = 1.0, n: int = 200) -> np.ndarray:
    """Closed NACA 00xx profile, LE at (0, 0), TE at (0, chord): chord along +y.

    Uses the closed-trailing-edge coefficient (-0.1036) so the TE is a sharp point.
    """
    beta = np.linspace(0, np.pi, n)
    s = 0.5 * (1 - np.cos(beta))  # cosine spacing, dense at LE and TE
    half = (
        5
        * thickness
        * (0.2969 * np.sqrt(s) - 0.1260 * s - 0.3516 * s**2 + 0.2843 * s**3 - 0.1036 * s**4)
    )
    upper = np.column_stack([-half, s])
    lower = np.column_stack([half, s])[::-1][1:]
    return np.vstack([upper, lower]) * chord


def rotate(points: np.ndarray, angle_deg: float) -> np.ndarray:
    """Rotate counter-clockwise about the origin."""
    a = np.radians(angle_deg)
    rot = np.array([[np.cos(a), -np.sin(a)], [np.sin(a), np.cos(a)]])
    return points @ rot.T


@pytest.fixture
def naca0012_2m():
    return naca_symmetric(0.12, chord=2000.0)


def test_chord_endpoints_are_le_and_te(naca0012_2m):
    a, b = find_chord_endpoints(naca0012_2m)
    ends = sorted([tuple(np.round(a, 3)), tuple(np.round(b, 3))], key=lambda p: p[1])
    assert ends[0] == pytest.approx((0.0, 0.0), abs=1.0)
    assert ends[1] == pytest.approx((0.0, 2000.0), abs=1.0)


def test_trailing_edge_is_the_sharp_end(naca0012_2m):
    le, te = np.array([0.0, 0.0]), np.array([0.0, 2000.0])
    assert identify_trailing_edge(naca0012_2m, le, te) == pytest.approx(te)
    assert identify_trailing_edge(naca0012_2m, te, le) == pytest.approx(te)


def test_max_thickness_naca0012(naca0012_2m):
    t = max_thickness(naca0012_2m, np.array([0.0, 0.0]), np.array([0.0, 2000.0]))
    assert t == pytest.approx(0.12 * 2000.0, rel=0.01)


@pytest.mark.parametrize("twist", [-5.0, 0.0, 3.5, 12.0, 25.0])
def test_section_properties_recovers_twist_and_chord(twist):
    pts = rotate(naca_symmetric(0.18, chord=1500.0), twist) + np.array([120.0, -40.0])
    props = section_properties(pts)
    assert props.chord == pytest.approx(1500.0, rel=0.005)
    assert props.twist_deg == pytest.approx(twist, abs=0.2)
    assert props.thickness_ratio == pytest.approx(0.18, rel=0.02)


def test_result_does_not_depend_on_point_order():
    pts = rotate(naca_symmetric(0.21, chord=1800.0), 8.0)
    shuffled = np.random.default_rng(0).permutation(pts)
    assert section_properties(shuffled).twist_deg == pytest.approx(8.0, abs=0.2)


def test_round_root_section():
    # Blade root is a circle: chord = diameter, thickness ratio = 1.
    theta = np.linspace(0, 2 * np.pi, 360, endpoint=False)
    circle = 1000.0 * np.column_stack([np.cos(theta), np.sin(theta)])
    props = section_properties(circle)
    assert props.chord == pytest.approx(2000.0, rel=0.001)
    assert props.thickness_ratio == pytest.approx(1.0, rel=0.02)
