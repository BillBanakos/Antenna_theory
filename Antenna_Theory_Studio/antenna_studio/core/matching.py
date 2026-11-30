"""
core/matching.py — Smith chart & προσαρμογή εμπέδησης (Pozar κεφ. 5 / Balanis κεφ. 9).

L-δίκτυο (2 λύσεις + πεπερασμένο Q απωλειών), μονό παράλληλο stub, διπλό stub
(με απαγορευμένη περιοχή), μετασχηματιστής λ/4, πολυβάθμιοι μετασχηματιστές
(Binomial & Chebyshev), μοντέλα φορτίου κεραίας, σάρωση συχνότητας, και
πλέγμα Smith (εμπέδηση + προαιρετική αγωγιμότητα).
"""

import numpy as np
from math import comb

from . import formulas as F


def gamma(Z, Z0=50.0):
    Z = np.asarray(Z, dtype=complex)
    return (Z - Z0) / (Z + Z0)


def z_from_gamma(G, Z0=50.0):
    G = np.asarray(G, dtype=complex)
    return Z0 * (1 + G) / (1 - G)


def vswr(G):
    g = np.abs(G)
    return np.where(g < 1, (1 + g) / (1 - np.minimum(g, 0.999999)), np.inf)


def return_loss_db(G):
    return -20 * np.log10(np.maximum(np.abs(G), 1e-12))


def zin_line(ZL, Z0, beta_l, alpha_l=0.0):
    """Εμπέδηση εισόδου γραμμής (προαιρετικά με απώλειες α·l σε Np)."""
    if alpha_l == 0.0:
        t = np.tan(beta_l)
        return Z0 * (ZL + 1j * Z0 * t) / (Z0 + 1j * ZL * t)
    th = np.tanh(alpha_l + 1j * beta_l)
    return Z0 * (ZL + Z0 * th) / (Z0 + ZL * th)


# ---- L-δίκτυο (Pozar §5.1) -------------------------------------------------

def l_network(ZL, Z0=50.0):
    """Όλες οι λύσεις L-δικτύου χωρίς απώλειες."""
    RL, XL = ZL.real, ZL.imag
    sols = []
    if RL > Z0:
        root = np.sqrt(RL / Z0) * np.sqrt(max(RL ** 2 + XL ** 2 - Z0 * RL, 0.0))
        for sgn in (+1, -1):
            B = (XL + sgn * root) / (RL ** 2 + XL ** 2)
            X = 1 / B + XL * Z0 / RL - Z0 / (B * RL)
            sols.append(dict(topology="shunt-first", B=B, X=X))
    if RL < Z0:
        root = np.sqrt(max(RL * (Z0 - RL), 0.0))
        for sgn in (+1, -1):
            X = sgn * root - XL
            B = sgn * np.sqrt(max((Z0 - RL) / RL, 0.0)) / Z0
            sols.append(dict(topology="series-first", B=B, X=X))
    if np.isclose(RL, Z0):
        sols.append(dict(topology="series-first", B=0.0, X=-XL))
    return sols


def l_network_input(ZL, sol, Q_L=np.inf, Q_C=np.inf):
    """Εμπέδηση εισόδου μετά το L-δίκτυο (υποστηρίζει πεπερασμένο Q πηνίων/πυκνωτών)."""
    X = sol["X"]
    B = sol["B"]
    # Σειριακό στοιχείο με απώλειες: Z_ser = |X|/Q + jX
    Qs = Q_L if X > 0 else Q_C
    Z_ser = (abs(X) / Qs if np.isfinite(Qs) and Qs > 0 else 0.0) + 1j * X
    # Παράλληλο στοιχείο με απώλειες: Y_sh = |B|/Q + jB
    Qp = Q_C if B > 0 else Q_L
    Y_sh = (abs(B) / Qp if np.isfinite(Qp) and Qp > 0 else 0.0) + 1j * B

    if sol["topology"] == "shunt-first":
        Yp = 1 / ZL + Y_sh
        return 1 / Yp + Z_ser
    Zs = ZL + Z_ser
    return 1 / (1 / Zs + Y_sh)


def lumped_values(X=None, B=None, f_hz=1e9):
    """Μετατροπή αντίδρασης/επιδεκτικότητας σε L ή C στη συχνότητα f."""
    w = 2 * np.pi * f_hz
    out = {}
    if X is not None:
        out["series"] = ("L", X / w) if X > 0 else ("C", -1 / (w * X)) if X < 0 else ("—", 0)
    if B is not None:
        out["shunt"] = ("C", B / w) if B > 0 else ("L", -1 / (w * B)) if B < 0 else ("—", 0)
    return out


def l_network_sweep(ZL_fn, sol, f0, freqs, Z0=50.0, Q_L=np.inf, Q_C=np.inf):
    """Γ(f) για L-δίκτυο με διακριτά L/C (με προαιρετικές απώλειες Q_L, Q_C)."""
    out = []
    for f in freqs:
        r = f / f0
        X = sol["X"] * r if sol["X"] > 0 else sol["X"] / r
        B = sol["B"] * r if sol["B"] > 0 else sol["B"] / r
        Zin = l_network_input(ZL_fn(f), dict(sol, X=X, B=B), Q_L=Q_L, Q_C=Q_C)
        out.append(gamma(Zin, Z0))
    return np.array(out)


# ---- Μονό παράλληλο stub (Pozar §5.2) ---------------------------------------

def single_stub_shunt(ZL, Z0=50.0, stub="short"):
    """Επιστρέφει λίστα dict(d, l) σε μήκη κύματος (απόσταση από φορτίο, μήκος stub)."""
    RL, XL = ZL.real, ZL.imag
    sols = []
    if np.isclose(RL, Z0):
        ts = [-XL / (2 * Z0)]
    else:
        root = np.sqrt(RL * ((Z0 - RL) ** 2 + XL ** 2) / Z0)
        ts = [(XL + root) / (RL - Z0), (XL - root) / (RL - Z0)]
    for t in ts:
        d = np.arctan(t) / (2 * np.pi)
        if d < 0:
            d += 0.5
        G = RL * (1 + t ** 2) / (RL ** 2 + (XL + Z0 * t) ** 2)
        B = (RL ** 2 * t - (Z0 - XL * t) * (XL + Z0 * t)) / (Z0 * (RL ** 2 + (XL + Z0 * t) ** 2))
        if stub == "open":
            l = np.arctan(-B * Z0) / (2 * np.pi)
        else:
            l = np.arctan(1 / (B * Z0)) / (2 * np.pi) if B != 0 else 0.25
        if l < 0:
            l += 0.5
        sols.append(dict(d=d, l=l, G=G, B=B))
    return sols


def stub_input(ZL, Z0, d, l, stub="short"):
    Zd = zin_line(ZL, Z0, 2 * np.pi * d)
    Zs = 1j * Z0 * np.tan(2 * np.pi * l) if stub == "short" else -1j * Z0 / np.tan(2 * np.pi * l)
    return 1 / (1 / Zd + 1 / Zs)


def stub_sweep(ZL_fn, sol, f0, freqs, Z0=50.0, stub="short"):
    out = []
    for f in freqs:
        r = f / f0
        out.append(gamma(stub_input(ZL_fn(f), Z0, sol["d"] * r, sol["l"] * r, stub), Z0))
    return np.array(out)


# ---- Διπλό παράλληλο stub (Pozar §5.3) --------------------------------------

def double_stub_shunt(ZL, Z0=50.0, sep=0.125, stub="short"):
    """Διπλό παράλληλο stub με σταθερή απόσταση sep (συνήθως λ/8 ή 3λ/8).

    Επιστρέφει λίστα λύσεων dict(l1, l2, B1, B2, sep, forbidden=False) ή κενή λίστα
    αν το φορτίο πέφτει στην απαγορευμένη περιοχή (G_L > Y0 / sin²(βd)).
    """
    Y0 = 1.0 / Z0
    YL = 1.0 / ZL
    GL, BL = YL.real, YL.imag
    t = np.tan(2 * np.pi * sep)
    g_max = Y0 * (1.0 + t * t) / max(t * t, 1e-12)
    if GL > g_max + 1e-9:
        return []
    disc = max(0.0, GL * (1.0 + t * t) / (Y0 * t * t) - (GL / (Y0 * t)) ** 2)
    sols = []
    for sgn in (+1.0, -1.0):
        B1 = -BL + (Y0 + sgn * np.sqrt(max(0.0, (1.0 + t * t) * GL * Y0 - GL ** 2 * t * t))) / t
        # Μεταφορά Y1 = YL + jB1 κατά απόσταση sep
        Y1 = YL + 1j * B1
        Y2 = Y0 * (Y1 + 1j * Y0 * t) / (Y0 + 1j * Y1 * t)
        B2 = -Y2.imag
        if stub == "open":
            l1 = (np.arctan(B1 / Y0) / (2 * np.pi)) % 0.5
            l2 = (np.arctan(B2 / Y0) / (2 * np.pi)) % 0.5
        else:
            l1 = (np.arctan(-Y0 / B1) / (2 * np.pi)) % 0.5 if abs(B1) > 1e-12 else 0.25
            l2 = (np.arctan(-Y0 / B2) / (2 * np.pi)) % 0.5 if abs(B2) > 1e-12 else 0.25
        sols.append(dict(l1=l1, l2=l2, B1=B1, B2=B2, sep=sep, g_max=g_max))
    _ = disc
    return sols


def double_stub_input(ZL, Z0, sep, l1, l2, stub="short"):
    def _ys(l):
        return (-1j / (Z0 * np.tan(2 * np.pi * l))) if stub == "short" else (1j * np.tan(2 * np.pi * l) / Z0)
    Y1 = 1.0 / ZL + _ys(l1)
    Z2 = zin_line(1.0 / Y1, Z0, 2 * np.pi * sep)
    Ytot = 1.0 / Z2 + _ys(l2)
    return 1.0 / Ytot


def double_stub_sweep(ZL_fn, sol, f0, freqs, Z0=50.0, stub="short"):
    out = []
    for f in freqs:
        r = f / f0
        out.append(gamma(double_stub_input(ZL_fn(f), Z0, sol["sep"] * r, sol["l1"] * r, sol["l2"] * r, stub), Z0))
    return np.array(out)


def double_stub_forbidden_circle(sep=0.125, n=200):
    """Κύκλος απαγορευμένης περιοχής στον χάρτη Smith (επίπεδο Γ) για διπλό stub."""
    g_lim = 1.0 / max(np.sin(2 * np.pi * sep) ** 2, 1e-6)
    # Κύκλος σταθερού g = g_lim στο επίπεδο αγωγιμότητας (= κατοπτρισμός ως προς 0)
    c = -g_lim / (1.0 + g_lim)
    r = 1.0 / (1.0 + g_lim)
    t = np.linspace(0, 2 * np.pi, n)
    return c + r * np.cos(t), r * np.sin(t)


# ---- Μετασχηματιστής λ/4 & Πολυβάθμιοι (Binomial / Chebyshev, Pozar §5.5-5.6) --

def quarter_wave(ZL, Z0=50.0):
    G = gamma(ZL, Z0)
    ang = np.angle(G)
    d = (ang / (4 * np.pi)) % 0.5
    Rd = zin_line(ZL, Z0, 2 * np.pi * d).real
    return dict(d=d, Z1=np.sqrt(Z0 * Rd), Rd=Rd)


def quarter_wave_sweep(ZL_fn, sol, f0, freqs, Z0=50.0):
    out = []
    for f in freqs:
        r = f / f0
        Zd = zin_line(ZL_fn(f), Z0, 2 * np.pi * sol["d"] * r)
        Zin = zin_line(Zd, sol["Z1"], 2 * np.pi * 0.25 * r)
        out.append(gamma(Zin, Z0))
    return np.array(out)


def multisection_binomial(RL, Z0=50.0, N=3):
    """Πολυβάθμιος μετασχηματιστής N τμημάτων λ/4 (Binomial — μέγιστα επίπεδος, Pozar §5.5)."""
    N = max(1, int(N))
    # ln(Z_{n+1}/Z_n) = 2^{-N} C(N, n) ln(RL/Z0)
    ratio = np.log(RL / Z0)
    Zs = [float(Z0)]
    for n in range(N):
        ln_step = (2.0 ** (-N)) * comb(N, n) * ratio
        Zs.append(Zs[-1] * np.exp(ln_step))
    return np.array(Zs[1:])  # χαρακτηριστικές εμπεδήσεις Z_1 .. Z_N (από πηγή → φορτίο)


def multisection_chebyshev(RL, Z0=50.0, N=3, gamma_m=0.05):
    """Πολυβάθμιος μετασχηματιστής Chebyshev N τμημάτων με μέγιστη κυμάτωση |Γ| ≤ gamma_m."""
    N = max(1, int(N))
    A = 0.5 * abs(np.log(RL / Z0))
    if A <= gamma_m or N == 1:
        return multisection_binomial(RL, Z0, N)
    sec_thm = np.cosh(np.arccosh(A / gamma_m) / N)
    # Ανάπτυγμα T_N(sec_thm cosθ) σε cos((N-2k)θ) με αριθμητικό DFT
    th = np.linspace(0, 2 * np.pi, 512, endpoint=False)
    x = sec_thm * np.cos(th)
    # Πολυώνυμο Chebyshev T_N(x) (ισχύει και για |x|>1 μέσω cosh/cos)
    TN = np.where(np.abs(x) <= 1.0,
                  np.cos(N * np.arccos(np.clip(x, -1, 1))),
                  np.cosh(N * np.arccosh(np.maximum(np.abs(x), 1))) * np.where(x < 0, (-1) ** N, 1))
    # Συντελεστές Γ_n από προβολή στις αρμονικές e^{j(N-2n)θ}
    sgn = 1.0 if RL >= Z0 else -1.0
    gammas = []
    for n in range(N + 1):
        m = N - 2 * n
        c = np.mean(TN * np.cos(m * th))
        gammas.append(sgn * gamma_m * c)
    # Κανονικοποίηση ώστε Σ Γ_n = 0.5 ln(RL/Z0)
    gammas = np.array(gammas)
    gammas = gammas * (0.5 * np.log(RL / Z0) / max(abs(np.sum(gammas)), 1e-12)) * (1 if np.sum(gammas) * np.log(RL / Z0) >= 0 else -1)
    Zs = [float(Z0)]
    for n in range(N):
        Zs.append(Zs[-1] * np.exp(2.0 * gammas[n]))
    return np.array(Zs[1:])


def multisection_sweep(ZL_fn, Z_sections, d_lead, f0, freqs, Z0=50.0):
    """Γ(f) για αλυσίδα τμημάτων λ/4 (Z_1..Z_N από πηγή προς φορτίο) + γραμμή d_lead."""
    out = []
    for f in freqs:
        r = f / f0
        Z = zin_line(ZL_fn(f), Z0, 2 * np.pi * d_lead * r)
        for Zk in reversed(Z_sections):
            Z = zin_line(Z, Zk, 2 * np.pi * 0.25 * r)
        out.append(gamma(Z, Z0))
    return np.array(out)


# ---- Μοντέλα φορτίου ----------------------------------------------------------

def series_rlc(f, R, f0, Q):
    return R * (1 + 1j * Q * (f / f0 - f0 / f))


def parallel_rlc(f, R, f0, Q):
    return R / (1 + 1j * Q * (f / f0 - f0 / f))


def dipole_vs_freq(f, f_design, L_over_lambda_at_design=0.5, a_over_lambda=1e-3):
    r = f / f_design
    return F.dipole_input_impedance(L_over_lambda_at_design * r, a_over_lambda * r)


def bandwidth(freqs, G, level_db=-10.0):
    """Κλασματικό εύρος ζώνης όπου |Γ| < level (συνεχές διάστημα γύρω από το ελάχιστο)."""
    g = 20 * np.log10(np.maximum(np.abs(G), 1e-12))
    i = int(np.argmin(g))
    if g[i] > level_db:
        return 0.0, None, None
    lo = i
    while lo > 0 and g[lo - 1] <= level_db:
        lo -= 1
    hi = i
    while hi < len(g) - 1 and g[hi + 1] <= level_db:
        hi += 1
    return (freqs[hi] - freqs[lo]) / freqs[i], freqs[lo], freqs[hi]


# ---- Smith chart (σχεδίαση πλέγματος Z & προαιρετικά Y) ----------------------

def smith_grid(ax, color="#3a3f4b", text_color="#9aa0aa", labels=True,
               admittance=False, y_color="#2a4a6b"):
    """Σχεδιάζει πλέγμα Smith chart (Z-κύκλοι + προαιρετικά Y-κύκλοι αγωγιμότητας)."""
    t = np.linspace(0, 2 * np.pi, 320)
    ax.plot(np.cos(t), np.sin(t), color=text_color, lw=1.2)
    rr = np.logspace(-3, 3, 240)
    if admittance:
        for g in (0.2, 0.5, 1, 2, 5):
            c = -g / (1 + g); rad = 1 / (1 + g)
            ax.plot(c + rad * np.cos(t), rad * np.sin(t), color=y_color, lw=0.65, ls="--", alpha=0.65)
        for b in (0.2, 0.5, 1, 2, 5):
            for s in (1, -1):
                bb = s * b
                y = rr + 1j * bb
                G = -(y - 1) / (y + 1)
                ax.plot(G.real, G.imag, color=y_color, lw=0.65, ls="--", alpha=0.65)
    for r in (0.2, 0.5, 1, 2, 5):
        c = r / (1 + r); rad = 1 / (1 + r)
        ax.plot(c + rad * np.cos(t), rad * np.sin(t), color=color, lw=0.8)
        if labels:
            ax.text(c - rad + 0.01, 0.02, f"{r:g}", color=text_color, fontsize=7)
    for x in (0.2, 0.5, 1, 2, 5):
        for s in (1, -1):
            xx = s * x
            z = rr + 1j * xx
            G = (z - 1) / (z + 1)
            ax.plot(G.real, G.imag, color=color, lw=0.8)
            if labels:
                Ge = (1j * xx - 1) / (1j * xx + 1)
                ax.text(Ge.real * 1.07, Ge.imag * 1.07, f"{xx:+g}", color=text_color,
                        fontsize=7, ha="center", va="center")
    ax.axhline(0, color=color, lw=0.8)
    ax.set_xlim(-1.15, 1.15); ax.set_ylim(-1.15, 1.15)
    ax.set_aspect("equal"); ax.axis("off")
