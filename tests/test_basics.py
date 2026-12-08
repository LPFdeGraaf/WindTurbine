import numpy as np
import pytest

from mm92_twin.basics import available_power, power_coefficient, tip_speed_ratio

MM92_RADIUS = 46.0  # m, rotor diameter 92 m


def test_tip_speed_ratio_known_value():
    # 60 rpm = 2*pi rad/s; tip speed = 2*pi*46 m/s; at 10 m/s TSR = 2*pi*4.6
    assert tip_speed_ratio(60, MM92_RADIUS, 10) == pytest.approx(2 * np.pi * 4.6)


def test_tip_speed_ratio_rejects_zero_wind():
    with pytest.raises(ValueError):
        tip_speed_ratio(15, MM92_RADIUS, 0)


def test_available_power_scales_with_cube_of_wind_speed():
    ratio = available_power(10, MM92_RADIUS) / available_power(5, MM92_RADIUS)
    assert ratio == pytest.approx(8)


def test_power_coefficient_below_betz_limit_at_rated():
    # 2050 kW rated at roughly 12.5 m/s must give Cp below the Betz limit 16/27
    cp = power_coefficient(2.05e6, 12.5, MM92_RADIUS)
    assert 0 < cp < 16 / 27
