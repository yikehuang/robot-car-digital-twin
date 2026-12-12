"""Offline reconstruction using the recorded path parameters. No hardware I/O."""
import numpy as np
from scipy.optimize import minimize


def targets():
    t = np.linspace(0., 1., 500)
    return np.column_stack((0.7 + 0.5*t, 0.1*np.sin(4*np.pi*t), np.ones_like(t)))


def track(points, forward, initial, bounds, tolerance=1e-4):
    """Warm-start each bounded IK solve from the last solution."""
    q = np.array(initial, dtype=float)
    for i, point in enumerate(points):
        def objective(angles):
            error = np.asarray(forward(angles)) - point
            return error @ error

        if objective(q) <= tolerance**2:
            yield q.copy()
            continue
        result = minimize(objective, q, method="L-BFGS-B", bounds=bounds,
                          options={"gtol": 1e-8, "ftol": 1e-14})
        if not result.success or not np.isfinite(result.fun) or result.fun > tolerance**2:
            raise RuntimeError(f"IK failed at sample {i}: {result.message}")
        q = result.x
        yield q.copy()


if __name__ == "__main__":
    # Analytic three-axis test fixture, separate from the AUBO robot.
    points = targets()
    solutions = list(track(points, lambda q: q, points[0], [(-2, 2)] * 3))
    assert np.allclose(solutions, points, atol=1e-4)
    print(len(points), "targets checked with a Cartesian test fixture")
