"""
core/arrays.py — Προχωρημένες στοιχειοκεραίες (Κεφ. 6–8):
Taylor n̄, Woodward–Lawson, κβάντιση φάσης, βλάβες στοιχείων,
αμοιβαία σύζευξη / εμπέδηση σάρωσης, χώρος u–v για επίπεδες διατάξεις.
"""

import numpy as np
from math import factorial

from . import formulas as F

_trapz = getattr(np, "trapezoid", None) or getattr(np, "trapz")


def array_factor(theta, weights, positions):
    """Γενικό AF(θ) = Σ w_n e^{jk z_n cosθ}  (positions σε λ, γραμμή κατά z)."""
    th = np.asarray(theta, dtype=float)
    w = np.asarray(weights, dtype=complex)
    z = np.asarray(positions, dtype=float)
    return np.exp(1j * 2 * np.pi * np.outer(np.cos(th), z)) @ w


def positions(N, d):
    return (np.arange(N) - (N - 1) / 2) * d


def steering(N, d, theta0_deg):
    """Βάρη φάσης για στροφή δέσμης στο θ0 (από τον άξονα της γραμμής)."""
    return np.exp(-1j * 2 * np.pi * positions(N, d) * np.cos(np.radians(theta0_deg)))


def directivity_from_af(theta, AF):
    """D0 αξονοσυμμετρικού διαγράμματος από |AF|² (ισοτροπικά στοιχεία)."""
    U = np.abs(AF) ** 2
    return 2 * U.max() / max(_trapz(U * np.sin(theta), theta), 1e-30)


# ---- Taylor n̄ (Balanis §7.6) ---------------------------------------------

def taylor_coeffs(N, sll_db, nbar):
    """Πλάτη Taylor n̄ δειγματοληπτημένα στις θέσεις των N στοιχείων.

    A = acosh(R0)/π, σ = n̄/√(A² + (n̄−½)²),
    F(m) = [(n̄−1)!]²/[(n̄−1+m)!(n̄−1−m)!] Π_{n=1}^{n̄−1}[1 − m²/(σ²(A²+(n−½)²))]
    I(p) = 1 + 2 Σ_{m=1}^{n̄−1} F(m) cos(2πm p/(N)),  p = θέση στοιχείου σε βήματα.
    """
    nbar = int(max(2, nbar))
    R0 = 10 ** (abs(sll_db) / 20)
    A = np.arccosh(R0) / np.pi
    sig2 = nbar ** 2 / (A ** 2 + (nbar - 0.5) ** 2)
    Fm = []
    for m in range(1, nbar):
        num = factorial(nbar - 1) ** 2
        den = factorial(nbar - 1 + m) * factorial(nbar - 1 - m)
        prod = 1.0
        for n in range(1, nbar):
            prod *= 1 - m ** 2 / (sig2 * (A ** 2 + (n - 0.5) ** 2))
        Fm.append(num / den * prod)
    p = positions(N, 1.0)
    I = np.ones(N)
    for m, f in enumerate(Fm, start=1):
        I = I + 2 * f * np.cos(2 * np.pi * m * p / N)
    I = np.abs(I)
    return I / I.max()


# ---- Woodward–Lawson (Balanis §7.4) ---------------------------------------

def desired_pattern(theta, kind="sector", th1=60, th2=120):
    th = np.degrees(np.asarray(theta, dtype=float))
    if kind == "sector":
        return ((th >= th1) & (th <= th2)).astype(float)
    if kind == "cosec2":
        # cosec² κάλυψη ραντάρ μεταξύ th1..th2 (μέγιστο στο th1)
        out = np.zeros_like(th)
        m = (th >= th1) & (th <= th2)
        x = np.radians(th[m] - th1 + 5)
        out[m] = np.sin(np.radians(5)) / np.sin(x)
        return out
    return np.abs(np.cos(np.radians(th)))


def woodward_lawson(N, d, desired_fn):
    """Δείγματα στα cosθ_m = m·λ/(N d). Επιστρέφει (weights, samples, cos_m)."""
    M = np.arange(-(N - 1) / 2, (N - 1) / 2 + 1)
    cos_m = M / (N * d)
    keep = np.abs(cos_m) <= 1
    cos_m = cos_m[keep]
    b = np.array([desired_fn(np.arccos(c)) for c in cos_m], dtype=float)
    z = positions(N, d)
    w = np.zeros(N, dtype=complex)
    for bm, cm in zip(b, cos_m):
        w += bm / N * np.exp(-1j * 2 * np.pi * z * cm)
    return w, b, cos_m


# ---- Ατέλειες ---------------------------------------------------------------

def quantize_phase(weights, bits):
    """Κβάντιση φάσης σε 2^bits στάθμες (ψηφιακοί ολισθητές φάσης)."""
    if bits <= 0:
        return np.asarray(weights, dtype=complex)
    w = np.asarray(weights, dtype=complex)
    step = 2 * np.pi / 2 ** bits
    ph = np.round(np.angle(w) / step) * step
    return np.abs(w) * np.exp(1j * ph)


def fail_elements(weights, n_fail, seed=0, mode="off"):
    """Βλάβες: n_fail τυχαία στοιχεία 'off' (0) ή 'stuck' (φάση 0)."""
    w = np.array(weights, dtype=complex)
    rng = np.random.default_rng(seed)
    idx = rng.choice(len(w), size=min(n_fail, len(w)), replace=False) if n_fail else []
    for i in idx:
        w[i] = 0 if mode == "off" else np.abs(w[i])
    return w, np.array(sorted(idx), dtype=int)


def random_errors(weights, amp_db_rms=0.0, phase_deg_rms=0.0, seed=0):
    rng = np.random.default_rng(seed)
    w = np.asarray(weights, dtype=complex)
    a = 10 ** (rng.normal(0, amp_db_rms, len(w)) / 20)
    p = np.radians(rng.normal(0, phase_deg_rms, len(w)))
    return w * a * np.exp(1j * p)


# ---- Αμοιβαία σύζευξη & εμπέδηση σάρωσης (Balanis §8.6) ------------------

def coupling_matrix(N, d, h_ground=None, L=0.5, Z_self=None):
    """Z_mn για N παράλληλα λ/2 δίπολα side-by-side (induced EMF).

    h_ground: ύψος πάνω από PEC (οριζόντια δίπολα ⇒ είδωλα −1), None = ελεύθερος χώρος.
    """
    Zs = F.mutual_impedance_side_by_side(1e-5, L) if Z_self is None else Z_self
    Z = np.zeros((N, N), dtype=complex)
    for m in range(N):
        for n in range(N):
            dist = abs(m - n) * d
            Z[m, n] = Zs if m == n else F.mutual_impedance_side_by_side(dist, L)
            if h_ground:
                Z[m, n] -= F.mutual_impedance_side_by_side(np.hypot(dist, 2 * h_ground), L)
    return Z


def active_impedance(Z, weights):
    """Z_act,m = Σ_n Z_mn a_n / a_m."""
    a = np.asarray(weights, dtype=complex)
    return (Z @ a) / np.where(np.abs(a) < 1e-12, 1e-12, a)


def scan_impedance_curve(N, d, scan_deg, h_ground=None, element=None):
    """Z σάρωσης του element (προεπιλογή: κεντρικό) για γωνίες σάρωσης από broadside."""
    Z = coupling_matrix(N, d, h_ground)
    m = N // 2 if element is None else element
    out = []
    for s in np.atleast_1d(scan_deg):
        # σάρωση στο επίπεδο κάθετα στα δίπολα, γωνία από broadside
        w = np.exp(-1j * 2 * np.pi * positions(N, d) * np.sin(np.radians(s)))
        out.append(active_impedance(Z, w)[m])
    return np.array(out)


# ---- Επίπεδη διάταξη στον χώρο u–v ----------------------------------------

def planar_af_uv(u, v, M, N, dx, dy, u0=0.0, v0=0.0, lattice="rect", taper=None):
    """|AF|(u,v) επίπεδης M×N διάταξης (u = sinθcosφ, v = sinθsinφ)."""
    xs = (np.arange(M) - (M - 1) / 2) * dx
    ys = (np.arange(N) - (N - 1) / 2) * dy
    X, Y = np.meshgrid(xs, ys, indexing="ij")
    if lattice == "tri":
        X = X + (np.arange(N)[None, :] % 2) * dx / 2
    W = np.ones_like(X) if taper is None else taper
    k = 2 * np.pi
    U = np.asarray(u)[..., None]
    V = np.asarray(v)[..., None]
    ph = k * ((U - u0) * X.ravel() + (V - v0) * Y.ravel())
    AF = np.abs(np.exp(1j * ph) @ W.ravel())
    return AF / max(np.abs(W).sum(), 1e-12)


def grating_lobes_uv(u0, v0, dx, dy, lattice="rect", order=3):
    """Θέσεις grating lobes: (u0 + p/dx, v0 + q/dy) (ορθογώνιο) — εντός |r|≤1 ορατές."""
    pts = []
    for p in range(-order, order + 1):
        for q in range(-order, order + 1):
            if p == 0 and q == 0:
                continue
            if lattice == "tri":
                # τριγωνικό πλέγμα (μετατόπιση dx/2 σε εναλλασσόμενες γραμμές)
                u = u0 + (p + q / 2) / dx
                v = v0 + q / dy
            else:
                u = u0 + p / dx
                v = v0 + q / dy
            pts.append((u, v))
    return np.array(pts)
