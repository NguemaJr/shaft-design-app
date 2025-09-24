# shaft_sim.py
"""
Core shaft simulation engine.
Supports:
- simply-supported shaft reaction solver (2 bearings)
- shear & moment diagrams (point loads)
- constant or callable torque distribution
- bending, torsion, von Mises stress computations
- numerical deflection (double trapezoidal integration)
- diameter search for static + simple fatigue (Goodman) checks
"""

import numpy as np

def compute_reactions_simply_supported(L, point_loads):
    """Compute R1 (at x=0) and R2 (at x=L) for point loads."""
    sumF = sum([F for _,F in point_loads])
    sumM_about0 = sum([pos * F for pos, F in point_loads])
    R2 = sumM_about0 / L
    R1 = sumF - R2
    return float(R1), float(R2)

def shear_and_moment(x, L, point_loads, R1, R2):
    x = np.asarray(x)
    V = np.zeros_like(x)
    M = np.zeros_like(x)
    for i, xi in enumerate(x):
        Vxi = 0.0
        if xi >= 0:
            Vxi += R1
        for pos, F in point_loads:
            if xi >= pos:
                Vxi -= F
        if xi >= L:
            Vxi += R2
        V[i] = Vxi

        Mxi = 0.0
        if xi >= 0:
            Mxi += R1 * xi
        for pos, F in point_loads:
            if xi >= pos:
                Mxi -= F * (xi - pos)
        M[i] = Mxi
    return V, M

def torque_distribution(x, torque):
    x = np.asarray(x)
    if callable(torque):
        return np.array([torque(xi) for xi in x])
    else:
        return np.ones_like(x) * float(torque)

def stresses_for_diameter(d, M, T):
    """Return (sigma_b, tau_t, sigma_vm) arrays for diameter d (meters)."""
    r = d / 2.0
    I = np.pi * (d**4) / 64.0
    J = np.pi * (d**4) / 32.0
    sigma_b = np.abs(M) * r / I
    tau_t = np.abs(T) * r / J
    sigma_vm = np.sqrt(sigma_b**2 + 3.0 * (tau_t**2))
    return sigma_b, tau_t, sigma_vm

def cumulative_trapz(y, x):
    y = np.asarray(y)
    x = np.asarray(x)
    cum = np.zeros_like(y)
    for i in range(1, len(y)):
        dx = x[i] - x[i-1]
        cum[i] = cum[i-1] + 0.5 * (y[i] + y[i-1]) * dx
    return cum

def deflection_numerical(d, M, E, x):
    I = np.pi * (d**4) / 64.0
    EI = E * I
    theta = cumulative_trapz(M / EI, x)
    y = cumulative_trapz(theta, x)
    # enforce simple BCs y(0)=0 and y(L)=0 by subtracting linear correction
    L = x[-1] - x[0]
    if L == 0:
        return y
    correction = (y[-1] / L) * (x - x[0])
    y_corr = y - correction
    return y_corr

def fatigue_goodman_check(sigma_vm_max, Se, Sut, safety_factor_fatigue=1.0):
    # Very simple decomposition (replace later with real mean/alt decomposition)
    sigma_a = sigma_vm_max / 2.0
    sigma_m = sigma_vm_max / 2.0
    lhs = sigma_a / Se + sigma_m / Sut
    ok = lhs <= 1.0 / safety_factor_fatigue
    return bool(ok), float(lhs)

def find_min_diameter(d_range, M, T, material, safety_factor_static=2.0, safety_factor_fatigue=1.0, Se=None):
    feasible = []
    d_range = np.asarray(d_range)
    for d in d_range:
        _, _, sigma_vm = stresses_for_diameter(d, M, T)
        sigma_vm_max = sigma_vm.max()
        static_ok = sigma_vm_max <= material["sigma_y"] / safety_factor_static
        Se_use = material.get("Se_rotating", None) if Se is None else Se
        if Se_use is None:
            fat_ok = True
        else:
            fat_ok, lhs = fatigue_goodman_check(sigma_vm_max, Se_use, material["sigma_uts"], safety_factor_fatigue)
        if static_ok and fat_ok:
            feasible.append(d)
    return float(feasible[0]) if len(feasible)>0 else None

# small material DB helper
def material_db():
    return {
        "AISI_1045": {"E": 210e9, "sigma_y": 530e6, "sigma_uts": 620e6, "Se_rotating": 275e6},
        "AISI_1040": {"E": 210e9, "sigma_y": 370e6, "sigma_uts": 620e6, "Se_rotating": 240e6},
        "AISI_4140": {"E": 210e9, "sigma_y": 655e6, "sigma_uts": 850e6, "Se_rotating": 300e6},
    }
