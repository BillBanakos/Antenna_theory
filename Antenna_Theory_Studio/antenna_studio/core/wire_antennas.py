"""
core/wire_antennas.py — Βρόχοι (Κεφ. 5) και log-periodic δίπολα (Κεφ. 11).

Η ανάλυση LPDA γίνεται ΠΛΗΡΩΣ: πίνακας εμπεδήσεων στοιχείων από MoM (core/mom)
+ δίκτυο γραμμής τροφοδοσίας με διασταύρωση (Carrel/Kyle). Έτσι φαίνεται
η «ενεργός περιοχή» και η σταθερότητα κέρδους/εμπέδησης με τη συχνότητα.
"""

import numpy as np
from scipy.integrate import quad
from scipy.special import j1, jv

from . import mom

C0 = 2.99792458e8
ETA0 = 119.9169832 * np.pi
MU0 = 4e-7 * np.pi
_trapz = getattr(np, "trapezoid", None) or getattr(np, "trapz")


# ============================================================================
#  Κεφ. 5 — Βρόχοι
# ============================================================================

def loop_pattern(theta, ka):
    """Κανονικοποιημένο |E_φ| βρόχου σταθερού ρεύματος: J1(ka·sinθ).

    Για ka → 0 τείνει στο sinθ (μικρός βρόχος ≡ μαγνητικό δίπολο).
    """
    th = np.asarray(theta, dtype=float)
    F = j1(ka * np.sin(th))
    m = np.max(np.abs(F))
    return np.abs(F) / m if m > 0 else np.abs(np.sin(th))


def loop_radiation_resistance(ka):
    """§5.3 Rr = η(π/2)·ka·∫₀^{2ka} J2(y) dy  (σταθερό ρεύμα, κάθε ka)."""
    integral = quad(lambda y: jv(2, y), 0, 2 * ka, limit=200)[0]
    return ETA0 * np.pi / 2 * ka * integral


def small_loop_Rr(C_over_lambda, turns=1, mu_ce=1.0):
    """§5.2 Rr = 20π²(C/λ)⁴ · N² · μ_ce²  (μικρός βρόχος, ferrite μ_ce)."""
    return 20 * np.pi ** 2 * C_over_lambda ** 4 * turns ** 2 * mu_ce ** 2


def loop_directivity(ka, n=4001):
    th = np.linspace(1e-6, np.pi - 1e-6, n)
    U = j1(ka * np.sin(th)) ** 2
    return 2 * U.max() / _trapz(U * np.sin(th), th)


def loop_loss_resistance(radius_m, wire_radius_m, f_hz, sigma=5.8e7, turns=1):
    """Ωμικές απώλειες (επιδερμικό φαινόμενο): R_L = N·(a/b)·Rs, Rs=√(ωμ0/2σ)."""
    Rs = np.sqrt(2 * np.pi * f_hz * MU0 / (2 * sigma))
    return turns * radius_m / wire_radius_m * Rs


# ============================================================================
#  Κεφ. 11 — Log-periodic dipole array (Carrel, Balanis §11.4.2)
# ============================================================================

def lpda_design(tau, sigma, f_min, f_max, L_over_d=125.0):
    """Σχεδιαστικές εξισώσεις Carrel.

    α = arctan[(1−τ)/(4σ)],  Bar = 1.1 + 7.7(1−τ)²·cot α,
    Bs = B·Bar (B = f_max/f_min),  N = 1 + ln(Bs)/ln(1/τ),
    L_max = λ_max/2, L_n+1 = τ L_n,  R_n+1 = τ R_n,  d_n = 2σ L_n.
    Επιστρέφει dict με όλα + λίστες μηκών/θέσεων (m).
    """
    alpha = np.arctan((1 - tau) / (4 * sigma))
    B = f_max / f_min
    Bar = 1.1 + 7.7 * (1 - tau) ** 2 / np.tan(alpha)
    Bs = B * Bar
    N = int(np.ceil(1 + np.log(Bs) / np.log(1 / tau)))
    lam_max = C0 / f_min
    L1 = lam_max / 2                                       # μακρύτερο στοιχείο = λ_max/2
    lengths = L1 * tau ** np.arange(N)
    R1 = L1 / (2 * np.tan(alpha))                          # απόσταση από την κορυφή
    apex_dist = R1 * tau ** np.arange(N)
    spacing = -np.diff(apex_dist)
    boom = apex_dist[0] - apex_dist[-1]
    sigma_opt = 0.243 * tau - 0.051
    radii = lengths / (2 * L_over_d)
    return dict(alpha=alpha, alpha_deg=np.degrees(alpha), B=B, Bar=Bar, Bs=Bs, N=N,
                lengths=lengths, apex=apex_dist, spacing=spacing, boom=boom,
                sigma_opt=sigma_opt, radii=radii, lam_max=lam_max)


def _tl_y(Z0, beta_l, crossed):
    """Πίνακας Y δίθυρης γραμμής μεταφοράς (με διασταύρωση: αντιστροφή πολικότητας)."""
    s = np.sin(beta_l)
    c = np.cos(beta_l)
    s = s if abs(s) > 1e-9 else 1e-9
    y = 1 / (1j * Z0 * s)
    off = -y if not crossed else y
    return np.array([[c * y, off], [off, c * y]], dtype=complex)


def lpda_analyze(design, f_hz, Z0_feed=100.0, Z_term=None, radius_lam=None, nseg=10):
    """Ανάλυση LPDA σε μία συχνότητα: MoM για τα στοιχεία + δίκτυο τροφοδοσίας.

    Θύρα τροφοδοσίας στο ΜΙΚΡΟΤΕΡΟ στοιχείο (κορυφή). Z_term: τερματισμός πίσω
    από το μεγαλύτερο (None = ανοιχτό). Επιστρέφει dict(Zin, res, Vports, Iports).
    """
    lam = C0 / f_hz
    L = design["lengths"] / lam
    x = (design["apex"][0] - design["apex"]) / lam          # μεγαλύτερο στο x=0
    N = len(L)
    a = radius_lam if radius_lam else float(np.min(design["radii"]) / lam)
    a = min(a, float(np.min(L)) / 20)
    wires = [dict(L=float(L[n]), x=float(x[n]), V=0.0) for n in range(N)]
    # αντίστροφα για να είναι το μικρότερο πρώτο (θύρα 1 = κορυφή)
    order = np.argsort(L)
    wires = [wires[i] for i in order]
    xs = np.array([w["x"] for w in wires])
    # --- πίνακας αγωγιμοτήτων στοιχείων από MoM (μία λύση ανά θύρα) ---
    Zmat, nb, nodes, delta = mom.build_matrix(wires, a, nseg)
    rhs = np.zeros((N * nb, N), dtype=complex)
    for p in range(N):
        rhs[p * nb + nb // 2, p] = 1.0
    sol = np.linalg.solve(Zmat, rhs)                         # (N*nb, N)
    Yant = np.array([[sol[q * nb + nb // 2, p] for p in range(N)] for q in range(N)])
    # --- δίκτυο γραμμής: τμήματα μεταξύ διαδοχικών στοιχείων, διασταυρωμένα ---
    Ytl = np.zeros((N, N), dtype=complex)
    k = 2 * np.pi
    for n in range(N - 1):
        dl = abs(xs[n + 1] - xs[n])
        y2 = _tl_y(Z0_feed, k * dl, crossed=True)
        idx = [n, n + 1]
        Ytl[np.ix_(idx, idx)] += y2
    if Z_term is not None and Z_term != 0:
        Ytl[N - 1, N - 1] += 1 / Z_term
    Ytot = Yant + Ytl
    Isrc = np.zeros(N, dtype=complex); Isrc[0] = 1.0
    V = np.linalg.solve(Ytot, Isrc)
    Zin = V[0] / Isrc[0]
    # ρεύματα βάσεων από υπέρθεση λύσεων θυρών
    c = sol @ V
    coeffs = [c[j * nb:(j + 1) * nb] for j in range(N)]
    res = mom.WireResult(wires, nodes, coeffs, delta, Zin, 0, a)
    Iports = Yant @ V
    return dict(Zin=Zin, res=res, V=V, I=Iports, wires=wires, lam=lam)
