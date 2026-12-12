"""Python reproduction of the MEC305 team report's MATLAB model."""
import numpy as np
from scipy.linalg import solve_continuous_are
from scipy.integrate import solve_ivp

m, l, g = 0.90, 0.09, 9.81
Ip, Iw = 0.006 + m*l**2, 0.00018
c = m*g*l/Ip
A = np.array([[0, 1, 0, 0], [c, 0, 0, 0], [0, 0, 0, 1], [-c, 0, 0, 0]])
B = np.array([[0], [-1/Ip], [0], [1/Iw + 1/Ip]])
Q, R = np.diag([250, 10, 0.5, 0.02]), np.array([[100.]])
P = solve_continuous_are(A, B, Q, R)
K = np.linalg.solve(R, B.T @ P)


def nonlinear(t, x):
    theta, rate, _, spin = x
    u = -(K @ x).item()
    acceleration = c*np.sin(theta) - u/Ip
    return [rate, acceleration, spin, u/Iw - acceleration]


if __name__ == "__main__":
    poles = np.linalg.eigvals(A - B @ K)
    assert np.all(poles.real < 0)
    print("Gain", K, "poles", poles)
    for model in (lambda t, x: (A - B @ K) @ x, nonlinear):
        sol = solve_ivp(model, (0, 4), [np.deg2rad(8), 0, 0, 0],
                        t_eval=[0, 1, 4], rtol=1e-9, atol=1e-11)
        assert sol.success and abs(sol.y[0, -1]) < 1e-5
        print("Lean in degrees at 0, 1, 4 seconds:", np.rad2deg(sol.y[0]))
