"""Offline route reference for the two JetHexa lab geometries."""
from math import dist, isclose


def reference(length, width):
    if min(length, width) <= 0:
        raise ValueError("Side lengths must be positive")
    # Counterclockwise from the lower right, in metres.
    return [(length, 0.), (length, width), (0., width), (0., 0.), (length, 0.)]


def errors(observed, target):
    """Compare five corresponding corners in the same coordinate frame."""
    if len(target) != 5 or len(observed) != 5:
        raise ValueError("Supply the start and four measured endpoints")
    return [dist(a, b) for a, b in zip(observed, target)]


if __name__ == "__main__":
    for sides in [(0.50, 0.50), (0.80, 0.40)]:
        path = reference(*sides)
        length = sum(dist(a, b) for a, b in zip(path, path[1:]))
        assert isclose(length, 2*sum(sides))
        assert not any(errors(path, path))
        print(f"{sides}: {length:.2f} m planned", path)
