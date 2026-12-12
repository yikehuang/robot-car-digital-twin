"""Equation 2.3 in the SAT301 thesis, reimplemented for offline testing."""
import numpy as np


def refine(q_seed, residual, jacobian, tolerance=1e-6, max_steps=50):
    """Start at the ANN estimate. Callers provide consistent task-space units."""
    q = np.asarray(q_seed, dtype=float).copy()
    for step in range(max_steps + 1):
        error = np.asarray(residual(q))
        if np.linalg.norm(error) <= tolerance:
            return q, step
        if step == max_steps:
            break
        q += np.linalg.pinv(jacobian(q)) @ error
    raise RuntimeError("Target outside tolerance after local refinement")


if __name__ == "__main__":
    # Unit-length planar links isolate the update from the six-axis scene.
    def tip(q):
        a, b = q[0], q.sum()
        return np.array([np.cos(a) + np.cos(b), np.sin(a) + np.sin(b)])

    def jac(q):
        x, y = tip(q)
        return np.array([[-y, -np.sin(q.sum())], [x, np.cos(q.sum())]])

    target = np.array([1., 1.])
    solution, steps = refine([0.2, 1.2], lambda q: target - tip(q), jac)
    assert np.linalg.norm(target - tip(solution)) < 1e-6
    print(f"{steps} corrections, tip {tip(solution)}")
