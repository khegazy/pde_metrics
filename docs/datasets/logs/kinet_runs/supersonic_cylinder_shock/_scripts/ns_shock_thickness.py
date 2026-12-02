"""Navier-Stokes shock thickness at the cylinder run's viscosity (prototype).

Integrates the steady one-dimensional Navier-Stokes shock-structure equations of an ideal gas,
Johnson (2014), J. Fluid Mech. 745, R1 (arXiv:1403.6754), Eqs. (2.1)-(2.2):
  mu_L/m0 * v dv/dx = v^2 + (g-1)/g h - (g+1)/(2g) (v0+v1) v
  kappa/(m0 Cp) dh/dx = h/g - v^2/2 + (g+1)/(2g) (v0+v1) v - (g+1)/(g-1) v0 v1/2
with h = Cp T, m0 = rho v. Johnson writes mu_L = 4 mu/3 (Stokes, three dimensions); for a
two-dimensional gas with no bulk viscosity the longitudinal coefficient is mu (2 - 2/D) = mu.
Both are computed (the kinet D2Q9 model's own bulk viscosity is not established here).
The orbit arrives at the downstream saddle along its stable direction; it is integrated from there toward upstream.
Prints the max-slope thickness of pressure and of density, (jump)/max|d/dx|, in lattice cells.
"""
import numpy as np
from scipy.integrate import solve_ivp

g, Pr, R = 1.4, 0.71, 1.0
Cp = g * R / (g - 1)
T1, M = 0.2, 1.8
u1 = M * np.sqrt(g * R * T1)
rho1 = 1.0
m0 = rho1 * u1
u2 = u1 * ((g - 1) * M**2 + 2) / ((g + 1) * M**2)
h1 = Cp * T1


def thickness(mu, muL):
    kap = mu * Cp / Pr
    def rhs(x, s):
        v, h = s
        f1 = v**2 + (g - 1) / g * h - (g + 1) / (2 * g) * (u1 + u2) * v
        f2 = h / g - v**2 / 2 + (g + 1) / (2 * g) * (u1 + u2) * v - (g + 1) / (g - 1) * u1 * u2 / 2
        return [f1 * m0 / (muL * v), f2 * m0 * Cp / kap]
    # downstream state
    h2 = h1 + 0.5 * (u1**2 - u2**2)       # total enthalpy conserved
    s2 = np.array([u2, h2])
    eps = 1e-7
    J = np.zeros((2, 2))
    for k in range(2):
        d = np.zeros(2); d[k] = eps
        J[:, k] = (np.array(rhs(0, s2 + d)) - np.array(rhs(0, s2 - d))) / (2 * eps)
    w, V = np.linalg.eig(J)
    vec = np.real(V[:, np.argmin(np.real(w))])   # the saddle's stable direction in +x: the orbit arrives along it
    if vec[0] < 0: vec = -vec                     # toward larger v (upstream)
    ev = lambda x, s: s[0] - (u1 - 1e-6 * (u1 - u2))
    ev.terminal = True
    sol = solve_ivp(lambda x, s: [-c for c in rhs(x, s)], [0, 200], s2 + 1e-6 * vec,
                    max_step=0.002, rtol=1e-10, atol=1e-13,
                    events=ev)
    v, h = sol.y
    x = -sol.t
    T = h / Cp; rho = m0 / v; p = rho * R * T
    dp = np.abs(np.gradient(p, x)); dr = np.abs(np.gradient(rho, x))
    return ((p.max() - p.min()) / dp.max(), (rho.max() - rho.min()) / dr.max(),
            p.max() / p.min(), x, p)

for D_label, factor in (("4/3 mu (Johnson, 3D Stokes)", 4 / 3), ("mu (2D, no bulk viscosity)", 1.0)):
    for diam, Re in ((40, 300), (80, 600), (160, 1200), (40, 1200)):
        mu = rho1 * u1 * diam / Re
        dp, dr, jump, x, p = thickness(mu, factor * mu)
        print(f"{D_label:30s} D={diam:3d} Re={Re:5d} mu={mu:.4f}: max-slope thickness p {dp:.3f} rho {dr:.3f} "
              f"cells = {dp * 40 / diam:.3f} cells of the 500x300 grid; jump {jump:.3f}")
