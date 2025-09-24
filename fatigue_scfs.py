# fatigue_scfs.py
import numpy as np

def surface_factor_from_finish(finish='machined'):
    mapping = {'ground': 1.0, 'machined': 0.9, 'hot-rolled': 0.8, 'as-forged': 0.7}
    return mapping.get(finish, 0.9)

def size_factor_diameter(d_mm):
    d = d_mm
    if d <= 8:
        return 1.0
    elif d <= 250:
        return 1.189 * d**(-0.097)
    else:
        return 0.6

def reliability_factor(reliability=0.9):
    if reliability >= 0.99: return 0.814
    if reliability >= 0.95: return 0.9
    if reliability >= 0.9: return 0.95
    return 1.0

def compute_Se_modified(Se_prime, finish='machined', d_mm=20, reliability=0.9, load_factor=1.0):
    ks = surface_factor_from_finish(finish)
    kd = size_factor_diameter(d_mm)
    kr = reliability_factor(reliability)
    return Se_prime * ks * kd * load_factor * kr

def kt_to_kf(Kt, q):
    return 1.0 + q * (Kt - 1.0)

def notch_sensitivity(material, r_mm, d_mm):
    Sut = material.get('sigma_uts', 600e6)
    a = max(0.01, 1.0e3 / (Sut/1e6))
    q = 1.0 / (1.0 + a/np.sqrt(max(r_mm, 1e-6)))
    return float(np.clip(q, 0.0, 1.0))
