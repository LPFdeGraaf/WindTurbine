"""Basic rotor quantities. A small example module to show the package, tests and CI working.

Replace or extend this as you build the BEM model.
"""

import numpy as np

AIR_DENSITY = 1.225  # kg/m^3, ISA sea level


def tip_speed_ratio(rotor_speed_rpm: float, rotor_radius_m: float, wind_speed_ms: float) -> float:
    """Ratio of blade-tip speed to free-stream wind speed."""
    if wind_speed_ms <= 0:
        raise ValueError("wind speed must be positive")
    omega = rotor_speed_rpm * 2 * np.pi / 60
    return omega * rotor_radius_m / wind_speed_ms


def available_power(wind_speed_ms: float, rotor_radius_m: float, rho: float = AIR_DENSITY) -> float:
    """Kinetic power in the wind through the rotor disc, in watts."""
    area = np.pi * rotor_radius_m**2
    return 0.5 * rho * area * wind_speed_ms**3


def power_coefficient(power_w: float, wind_speed_ms: float, rotor_radius_m: float) -> float:
    """Fraction of the available wind power that the rotor extracts."""
    return power_w / available_power(wind_speed_ms, rotor_radius_m)
