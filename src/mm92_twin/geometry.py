"""Blade section geometry: chord, twist and thickness from a scanned 2D profile.

Conventions (match the SMV blade scan, Braud et al. 2025):
- Points are (x, y) in the section plane, in millimetres.
- The y-axis is the blade reference axis (parallel to the chord of the largest-chord section).
- Twist is the angle of the chord line (leading edge -> trailing edge) measured from the +y axis,
  in degrees, positive counter-clockwise (towards -x).

Your task: replace each `raise NotImplementedError` with an implementation that makes
tests/test_geometry.py pass. Run `pytest tests/test_geometry.py -v` as you go.
"""

from dataclasses import dataclass

import numpy as np
import math


@dataclass(frozen=True)
class SectionProperties:
    chord: float  # mm
    twist_deg: float  # deg, see module docstring
    thickness_ratio: float  # max thickness / chord, dimensionless
    leading_edge: np.ndarray  # (x, y) in mm
    trailing_edge: np.ndarray  # (x, y) in mm


def find_chord_endpoints(points: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Return the two points of the profile that lie furthest apart.

    `points` has shape (n, 2). For an airfoil these are (approximately) the leading and
    trailing edge, in no particular order yet.

    Hint: scipy.spatial.distance.pdist / squareform, or a convex hull first for speed.
    """

    # profile['Yb'],profile['Xb'],profile['Zb']
    # 1. create a convex hull of the points
    import numpy as np
    from scipy.spatial import ConvexHull

    hull = ConvexHull(points)
    print(hull.vertices)     # indices of hull vertices
    print(hull.simplices)    # edges of the hul

    # 1.b Plot the points and the convex hull
    import matplotlib.pyplot as plt

    plt.plot(points[:,0], points[:,1], 'o')
    for simplex in hull.simplices:
        plt.plot(points[simplex, 0], points[simplex, 1], 'k-')
    plt.show()

    #2. compute the pairwise distances between the hull vertices -> rotating calipers algorithm
    diameter, pair = rotating_calipers(hull)

    print("Diameter:", diameter)
    print("Antipodal pair:", pair)

    #raise NotImplementedError
    return np.array(pair[0]), np.array(pair[1])


def identify_trailing_edge(points: np.ndarray, end_a: np.ndarray, end_b: np.ndarray) -> np.ndarray:
    """Decide which of the two chord endpoints is the trailing edge.

    The trailing edge is the sharp end: close to it, the profile is thinner than close to
    the rounded leading edge. Return the trailing-edge point (either end_a or end_b).

    Hint: project all points on the chord direction, take the points within ~5% of chord
    from each end, and compare their spread perpendicular to the chord.
    """

    # 1. Project all points onto the chord direction
    chord_vector = end_b - end_a # u
    chord_length = np.linalg.norm(chord_vector) # |u|
    chord_unit = chord_vector / chord_length if chord_length > 0 else np.array([1, 0]) # u / |u|

    # Projection factor t
    projections = np.dot(points - end_a, chord_unit) # t = w . u / |u| 

    # projected points along the chord direction
    projected_points = end_a + np.outer(projections, chord_vector) # p = a + t * u

    # Take the points within ~5% of the chord from each end
    threshold = 0.05 * chord_length
    leading_points = points[np.abs(projected_points) <= threshold]
    trailing_points = points[np.abs(projected_points - chord_length) <= threshold]

    # Compare their spread perpendicular to the chord
    if len(leading_points) > 1:
        leading_spread = np.max(leading_points[:, 1]) - np.min(leading_points[:, 1])
    else:
        leading_spread = np.inf

    if len(trailing_points) > 1:
        trailing_spread = np.max(trailing_points[:, 1]) - np.min(trailing_points[:, 1])
    else:
        trailing_spread = np.inf

    # Return the trailing edge point (the one with the smaller spread)
    return end_b if trailing_spread < leading_spread else end_a


def max_thickness(points: np.ndarray, leading_edge: np.ndarray, trailing_edge: np.ndarray) -> float:
    """Largest distance between upper and lower surface, measured perpendicular to the chord.

    Hint: rotate the points into a frame with the chord along one axis, bin them along the
    chord, and take the largest (max - min) of the perpendicular coordinate over the bins.
    """
    raise NotImplementedError


def section_properties(points: np.ndarray) -> SectionProperties:
    """Combine the functions above into the properties of one blade section."""
    raise NotImplementedError



def rotating_calipers(hull):
    n = len(hull)

    if n == 0:
        return 0, None

    if n == 1:
        return 0, (hull[0], hull[0])

    if n == 2:
        dx = hull[0][0] - hull[1][0]
        dy = hull[0][1] - hull[1][1]
        return math.hypot(dx, dy), (hull[0], hull[1])

    def cross(a, b, c):
        return (
            (b[0] - a[0]) * (c[1] - a[1])
            - (b[1] - a[1]) * (c[0] - a[0])
        )

    def distance(p1, p2):
        return math.hypot(
            p1[0] - p2[0],
            p1[1] - p2[1]
        )

    max_dist = 0
    best_pair = None

    j = 1

    for i in range(n):

        ni = (i + 1) % n

        # Find the vertex furthest from edge (i, ni)
        while True:
            nj = (j + 1) % n

            current = abs(cross(hull[i], hull[ni], hull[j]))
            next_dist = abs(cross(hull[i], hull[ni], hull[nj]))

            if next_dist > current:
                j = nj
            else:
                break

        # Check both antipodal candidates
        for p, q in [(i, j), (ni, j)]:
            d = distance(hull[p], hull[q])

            if d > max_dist:
                max_dist = d
                best_pair = (hull[p], hull[q])

    return max_dist, best_pair


