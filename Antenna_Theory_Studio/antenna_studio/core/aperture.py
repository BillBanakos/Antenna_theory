"""
core/aperture.py — Ανοίγματα (Κεφ. 12), χοάνες (Κεφ. 13), ανακλαστήρες (Κεφ. 15).
Καθαρές συναρτήσεις numpy/scipy (χωρίς GUI) ώστε να ελέγχονται με pytest.
"""

import numpy as np
from scipy.special import fresnel, j1
from scipy.optimize import brentq
from scipy.integrate import quad

C0 = 2.99792458e8
_trapz = getattr(np, "trapezoid", None) or getattr(np, "trapz")


def sinc(x):
    """sin(x)/x (όχι το κανονικοποιημένο np.sinc)."""
    x = np.asarray(x, dtype=float)
    return np.where(np.abs(x) < 1e-9, 1.0, np.sin(x) / np.where(np.abs(x) < 1e-9, 1, x))


# ============================================================================
#  Κεφ. 12 — Ορθογώνιο / κυκλικό άνοιγμα
# ============================================================================

def rect_aperture_patterns(theta, a, b, dist="uniform", mount="ground"):
    """Κανονικοποιημένα |E| στο E- (φ=90°) και H-επίπεδο (φ=0°).

    a, b σε λ (a κατά x: H-επίπεδο, b κατά y: E-επίπεδο).
    dist : "uniform" | "TE10" (cos κατά x)
    mount: "ground" (σε άπειρο επίπεδο γείωσης) | "free" (Huygens, (1+cosθ)/2)
    """
    th = np.asarray(theta, dtype=float)
    k = 2 * np.pi
    X = k * a / 2 * np.sin(th)
    Y = k * b / 2 * np.sin(th)
    if dist == "TE10":
        den = X ** 2 - (np.pi / 2) ** 2
        safe = np.where(np.abs(den) < 1e-9, 1e-9, den)
        fx = np.where(np.abs(den) < 1e-9, np.pi / 4 / (np.pi / 2), -np.cos(X) / safe)
        fx = fx / (-np.cos(0) / (0 - (np.pi / 2) ** 2))
    else:
        fx = sinc(X)
    fy = sinc(Y)
    if mount == "ground":
        E_e = np.abs(fy)                     # E-plane: E_θ ∝ sinc(Y)
        E_h = np.abs(np.cos(th) * fx)        # H-plane: E_φ ∝ cosθ · f(X)
    else:
        ob = (1 + np.cos(th)) / 2
        E_e = np.abs(ob * fy)
        E_h = np.abs(ob * fx)
    return E_e / max(E_e.max(), 1e-12), E_h / max(E_h.max(), 1e-12)


def rect_aperture_directivity(a, b, dist="uniform"):
    """D0 = 4π A_eff/λ²: ομοιόμορφο 4πab/λ², TE10 (8/π²)·4πab/λ²."""
    d = 4 * np.pi * a * b
    return d * (8 / np.pi ** 2 if dist == "TE10" else 1.0)


def circular_aperture_pattern(theta, radius, taper="uniform"):
    """Κυκλικό άνοιγμα ακτίνας radius (λ): ομοιόμορφο 2J1(Z)/Z ή παραβολικό (1−ρ²)."""
    th = np.asarray(theta, dtype=float)
    Z = 2 * np.pi * radius * np.sin(th)
    Zs = np.where(np.abs(Z) < 1e-9, 1e-9, Z)
    if taper == "parabolic":
        from scipy.special import jv
        F = np.where(np.abs(Z) < 1e-9, 1.0, 8 * jv(2, Zs) / Zs ** 2)
    else:
        F = np.where(np.abs(Z) < 1e-9, 1.0, 2 * j1(Zs) / Zs)
    return np.abs(F)


def circular_aperture_directivity(radius, taper="uniform"):
    D = (2 * np.pi * radius) ** 2
    return D * (0.75 if taper == "parabolic" else 1.0)


def aperture_phase_error_pattern(theta, size, rho, dist="uniform", n=801):
    """Διάγραμμα ανοίγματος μεγέθους size (λ) με τετραγωνική φάση −k x²/(2ρ).

    Χρησιμοποιείται για τα E/H-επίπεδα χοάνης (ρ1/ρ2 σε λ). ρ=inf => χωρίς σφάλμα.
    """
    th = np.asarray(theta, dtype=float)
    x = np.linspace(-size / 2, size / 2, n)
    k = 2 * np.pi
    amp = np.cos(np.pi * x / size) if dist == "TE10" else np.ones_like(x)
    ph = np.zeros_like(x) if not np.isfinite(rho) else -k * x ** 2 / (2 * rho)
    src = amp * np.exp(1j * ph)
    kern = np.exp(1j * k * np.outer(np.sin(th), x))
    F = _trapz(src[None, :] * kern, x, axis=1)
    return np.abs(F) / np.max(np.abs(F))


# ============================================================================
#  Κεφ. 13 — Χοάνες (Balanis §13.2–13.4)
# ============================================================================

def _CS(x):
    S, C = fresnel(x)          # scipy: (S, C) με ορισμό ∫cos(πt²/2)
    return C, S


def directivity_E_sectoral(a, b1, rho1):
    """§13.2 D_E = 64aρ1/(πλb1)·[C²(q)+S²(q)],  q = b1/√(2λρ1)  (μήκη σε λ)."""
    C, S = _CS(b1 / np.sqrt(2 * rho1))
    return 64 * a * rho1 / (np.pi * b1) * (C ** 2 + S ** 2)


def directivity_H_sectoral(b, a1, rho2):
    """§13.3 D_H = 4πbρ2/(a1λ)·{[C(u)−C(v)]² + [S(u)−S(v)]²}."""
    s = np.sqrt(rho2)
    u = (s / a1 + a1 / s) / np.sqrt(2)
    v = (s / a1 - a1 / s) / np.sqrt(2)
    Cu, Su = _CS(u)
    Cv, Sv = _CS(v)
    return 4 * np.pi * b * rho2 / a1 * ((Cu - Cv) ** 2 + (Su - Sv) ** 2)


def directivity_pyramidal(a, b, a1, b1, rho1, rho2):
    """§13.4 D_p = πλ²/(32ab)·D_E·D_H  (λ=1)."""
    return np.pi / (32 * a * b) * directivity_E_sectoral(a, b1, rho1) * directivity_H_sectoral(b, a1, rho2)


def horn_phase_error_params(a1, b1, rho1, rho2):
    """Μέγιστα σφάλματα φάσης s = b1²/(8λρ1), t = a1²/(8λρ2) (σε κύκλους)."""
    return b1 ** 2 / (8 * rho1), a1 ** 2 / (8 * rho2)


def optimum_horn_design(G0_dB, a, b):
    """§13.4.3 Σχεδίαση πυραμιδικής χοάνης βέλτιστου κέρδους (μήκη σε λ).

    Λύνει (√(2χ) − b)²(2χ − 1) = (G0/(2π)·√(3/(2π))·1/√χ − a)²·(G0²/(6π³)·1/χ − 1)
    και επιστρέφει dict με χ, a1, b1, ρe, ρh, pe, ph, ρ1, ρ2.
    """
    G0 = 10 ** (G0_dB / 10)

    def f(chi):
        lhs = (np.sqrt(2 * chi) - b) ** 2 * (2 * chi - 1)
        rhs = (G0 / (2 * np.pi) * np.sqrt(3 / (2 * np.pi)) / np.sqrt(chi) - a) ** 2 * \
              (G0 ** 2 / (6 * np.pi ** 3) / chi - 1)
        return lhs - rhs
    chi1 = G0 / (2 * np.pi * np.sqrt(2 * np.pi))       # αρχική εκτίμηση (Balanis)
    grid = np.linspace(0.6, 4 * chi1 + 5, 4000)
    vals = np.array([f(c) for c in grid])
    idx = np.where(np.sign(vals[:-1]) != np.sign(vals[1:]))[0]
    if len(idx) == 0:
        raise ValueError("no solution for these inputs")
    # ρίζα πλησιέστερη στην αρχική εκτίμηση
    roots = [brentq(f, grid[i], grid[i + 1]) for i in idx]
    chi = min(roots, key=lambda r: abs(r - chi1))
    rho_e = chi
    rho_h = G0 ** 2 / (8 * np.pi ** 3) / chi
    a1 = np.sqrt(3 * rho_h)
    b1 = np.sqrt(2 * rho_e)
    pe = (b1 - b) * np.sqrt((rho_e / b1) ** 2 - 0.25)
    ph = (a1 - a) * np.sqrt((rho_h / a1) ** 2 - 0.25)
    rho1 = np.sqrt(rho_e ** 2 - (b1 / 2) ** 2)
    rho2 = np.sqrt(rho_h ** 2 - (a1 / 2) ** 2)
    return dict(chi=chi, chi1=chi1, a1=a1, b1=b1, rho_e=rho_e, rho_h=rho_h,
                pe=pe, ph=ph, rho1=rho1, rho2=rho2, G0=G0)


# ============================================================================
#  Κεφ. 15 — Παραβολικός ανακλαστήρας (Balanis §15.4)
# ============================================================================

def reflector_half_angle(f_over_D):
    """θ0 = 2·arctan(D/(4f))."""
    return 2 * np.arctan(1 / (4 * f_over_D))


def reflector_efficiencies(theta0, n):
    """Αποδόσεις για τροφοδότη G_f = 2(n+1)cosⁿθ' (θ' ≤ π/2).

    ε_ap = cot²(θ0/2)·|∫0^θ0 √G_f tan(θ'/2) dθ'|²
    ε_s  = 1 − cos^{n+1}θ0 (spillover),  ε_t = ε_ap/ε_s (taper).
    """
    th0 = min(theta0, np.pi / 2)
    I = quad(lambda t: np.sqrt(2 * (n + 1) * np.cos(t) ** n) * np.tan(t / 2), 0, th0)[0]
    e_ap = (1 / np.tan(theta0 / 2)) ** 2 * I ** 2
    e_s = 1 - np.cos(th0) ** (n + 1)
    return dict(aperture=e_ap, spillover=e_s, taper=e_ap / max(e_s, 1e-12))


def reflector_edge_taper_dB(theta0, n):
    """Φωτισμός ακμής: διάγραμμα τροφοδότη + απόσβεση διαδρομής cos²(θ0/2)."""
    feed = 10 * np.log10(max(np.cos(min(theta0, np.pi / 2 - 1e-6)) ** n, 1e-12))
    space = 20 * np.log10(np.cos(theta0 / 2) ** 2)
    return feed + space, feed, space


def reflector_gain_dB(D_m, f_hz, e_ap):
    lam = C0 / f_hz
    return 10 * np.log10(e_ap * (np.pi * D_m / lam) ** 2)
