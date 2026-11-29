"""
core/matching.py — Smith chart & προσαρμογή εμπέδησης (Pozar κεφ. 5 / Balanis κεφ. 9).

L-δίκτυο (2 λύσεις), μονό παράλληλο stub (open/short, 2 λύσεις), μετασχηματιστής
λ/4, μοντέλα φορτίου κεραίας (σειριακό/παράλληλο RLC, δίπολο induced EMF),
και σάρωση συχνότητας για εύρος ζώνης προσαρμογής.
"""

import numpy as np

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


def zin_line(ZL, Z0, beta_l):
    """Εμπέδηση εισόδου γραμμής: Z0 (ZL + jZ0 tan βl)/(Z0 + jZL tan βl)."""
    t = np.tan(beta_l)
    return Z0 * (ZL + 1j * Z0 * t) / (Z0 + 1j * ZL * t)


# ---- L-δίκτυο (Pozar §5.1) -------------------------------------------------

def l_network(ZL, Z0=50.0):
    """Όλες οι λύσεις L-δικτύου χωρίς απώλειες.

    Επιστρέφει λίστα dict(topology, X (σειριακή αντίδραση), B (παράλληλη επιδεκτικότητα)).
    topology "shunt-first": παράλληλο B δίπλα στο φορτίο (όταν RL > Z0).
    topology "series-first": σειριακό X δίπλα στο φορτίο (όταν RL < Z0).
    """
    RL, XL = ZL.real, ZL.imag
    sols = []
    if RL > Z0:
        root = np.sqrt(RL / Z0) * np.sqrt(RL ** 2 + XL ** 2 - Z0 * RL)
        for sgn in (+1, -1):
            B = (XL + sgn * root) / (RL ** 2 + XL ** 2)
            X = 1 / B + XL * Z0 / RL - Z0 / (B * RL)
            sols.append(dict(topology="shunt-first", B=B, X=X))
    if RL < Z0:
        root = np.sqrt(RL * (Z0 - RL))
        for sgn in (+1, -1):
            X = sgn * root - XL
            B = sgn * np.sqrt((Z0 - RL) / RL) / Z0
            sols.append(dict(topology="series-first", B=B, X=X))
    if np.isclose(RL, Z0):
        sols.append(dict(topology="series-first", B=0.0, X=-XL))
    return sols


def l_network_input(ZL, sol):
    """Εμπέδηση εισόδου μετά το L-δίκτυο (για έλεγχο)."""
    if sol["topology"] == "shunt-first":
        Yp = 1 / ZL + 1j * sol["B"]
        return 1 / Yp + 1j * sol["X"]
    Zs = ZL + 1j * sol["X"]
    return 1 / (1 / Zs + 1j * sol["B"])


def lumped_values(X=None, B=None, f_hz=1e9):
    """Μετατροπή αντίδρασης/επιδεκτικότητας σε L ή C στη συχνότητα f."""
    w = 2 * np.pi * f_hz
    out = {}
    if X is not None:
        out["series"] = ("L", X / w) if X > 0 else ("C", -1 / (w * X)) if X < 0 else ("—", 0)
    if B is not None:
        out["shunt"] = ("C", B / w) if B > 0 else ("L", -1 / (w * B)) if B < 0 else ("—", 0)
    return out


def l_network_sweep(ZL_fn, sol, f0, freqs, Z0=50.0):
    """Γ(f) για L-δίκτυο με διακριτά L/C σχεδιασμένα στη f0 (δείχνει το BW)."""
    w0 = 2 * np.pi * f0
    out = []
    for f in freqs:
        r = f / f0
        X = sol["X"] * r if sol["X"] > 0 else sol["X"] / r     # L ∝ ω, C ∝ 1/ω
        B = sol["B"] * r if sol["B"] > 0 else sol["B"] / r
        Zin = l_network_input(ZL_fn(f), dict(sol, X=X, B=B))
        out.append(gamma(Zin, Z0))
    _ = w0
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
            l = np.arctan(-B * Z0) / (2 * np.pi)      # Bs = −B: tan βl = Bs Z0
        else:
            # short: Bs = −Y0·cot βl = −B  ⇒  tan βl = 1/(B Z0)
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


# ---- Μετασχηματιστής λ/4 ----------------------------------------------------

def quarter_wave(ZL, Z0=50.0):
    """Για πραγματικό φορτίο: Z1 = √(Z0 RL). Για μιγαδικό: πρώτα γραμμή μέχρι
    πραγματική Zin (μέγιστο/ελάχιστο τάσης), μετά λ/4. Επιστρέφει dict(d, Z1, Rd)."""
    G = gamma(ZL, Z0)
    ang = np.angle(G)
    d = (ang / (4 * np.pi)) % 0.5           # απόσταση ώστε φάση Γ → 0 (μέγιστο τάσης)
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


# ---- Μοντέλα φορτίου ----------------------------------------------------------

def series_rlc(f, R, f0, Q):
    """Σειριακό RLC (δίπολο κοντά στον συντονισμό): Z = R(1 + jQ(f/f0 − f0/f))."""
    return R * (1 + 1j * Q * (f / f0 - f0 / f))


def parallel_rlc(f, R, f0, Q):
    """Παράλληλο RLC (patch κοντά στον συντονισμό): Y = (1/R)(1 + jQ(f/f0 − f0/f))."""
    return R / (1 + 1j * Q * (f / f0 - f0 / f))


def dipole_vs_freq(f, f_design, L_over_lambda_at_design=0.5, a_over_lambda=1e-3):
    """Δίπολο σταθερού φυσικού μήκους: Zin(f) από induced EMF."""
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


# ---- Smith chart (σχεδίαση πλέγματος) ----------------------------------------

def smith_grid(ax, color="#3a3f4b", text_color="#9aa0aa", labels=True):
    """Σχεδιάζει πλέγμα Smith chart σε άξονα matplotlib (μοναδιαίος κύκλος)."""
    t = np.linspace(0, 2 * np.pi, 400)
    ax.plot(np.cos(t), np.sin(t), color=text_color, lw=1.2)
    for r in (0.2, 0.5, 1, 2, 5):
        c = r / (1 + r); rad = 1 / (1 + r)
        ax.plot(c + rad * np.cos(t), rad * np.sin(t), color=color, lw=0.8)
        if labels:
            ax.text(c - rad + 0.01, 0.02, f"{r:g}", color=text_color, fontsize=7)
    for x in (0.2, 0.5, 1, 2, 5):
        for s in (1, -1):
            xx = s * x
            # τόξο σταθερής x εντός του μοναδιαίου κύκλου
            rr = np.logspace(-3, 3, 400)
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
