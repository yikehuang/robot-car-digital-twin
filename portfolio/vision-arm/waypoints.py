"""Replay the recorded MEC303 waypoint order offline. No motion commands."""
from math import dist

WAYPOINTS = [(0, 15, 15), (-15, 15, 15), (15, 15, 15),
             (0, 25, 15), (0, 10, 15), (0, 15, 25), (0, 15, 5)]


def segments(points):
    for start, end in zip(points, points[1:]):
        yield start, end, dist(start, end)


if __name__ == "__main__":
    moves = list(segments(WAYPOINTS))
    assert len(moves) == 6 and moves[1][2] == 30
    for start, end, length in moves:
        print(f"{start} -> {end}  straight-line separation {length:.2f}")
