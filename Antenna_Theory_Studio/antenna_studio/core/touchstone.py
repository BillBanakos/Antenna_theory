"""
core/touchstone.py — Ανάγνωση/εγγραφή Touchstone (.s1p/.s2p) και αρχείων διαγράμματος.

Υποστηρίζει μορφές RI / MA / DB, μονάδες Hz/kHz/MHz/GHz, σχόλια '!'.
Για .s2p επιστρέφεται το S11 (και ο πλήρης πίνακας).
"""

import numpy as np

_UNITS = {"HZ": 1.0, "KHZ": 1e3, "MHZ": 1e6, "GHZ": 1e9}


def read_touchstone(path_or_text):
    """Επιστρέφει dict(freq [Hz], s11 (μιγαδικό), S (Nf×n×n), z0, nports)."""
    if "\n" in str(path_or_text):
        text = path_or_text
        name = ""
    else:
        name = str(path_or_text).lower()
        with open(path_or_text, encoding="utf-8", errors="replace") as fh:
            text = fh.read()
    unit, fmt, z0 = 1e9, "MA", 50.0
    nums = []
    for raw in text.splitlines():
        line = raw.split("!")[0].strip()
        if not line:
            continue
        if line.startswith("#"):
            tok = line[1:].upper().split()
            for i, t in enumerate(tok):
                if t in _UNITS:
                    unit = _UNITS[t]
                elif t in ("RI", "MA", "DB"):
                    fmt = t
                elif t == "R" and i + 1 < len(tok):
                    z0 = float(tok[i + 1])
            continue
        nums.extend(float(x) for x in line.split())
    nums = np.array(nums)
    nports = 2 if name.endswith(".s2p") else 1
    if not name.endswith((".s1p", ".s2p")):
        # μάντεψε από το πλήθος στηλών της πρώτης γραμμής δεδομένων
        first = next(l for l in text.splitlines() if l.strip() and not l.strip().startswith(("!", "#")))
        nports = 2 if len(first.split()) >= 9 else 1
    ncol = 1 + 2 * nports ** 2
    nums = nums[: len(nums) // ncol * ncol].reshape(-1, ncol)
    f = nums[:, 0] * unit
    a, b = nums[:, 1::2], nums[:, 2::2]
    if fmt == "RI":
        s = a + 1j * b
    elif fmt == "DB":
        s = 10 ** (a / 20) * np.exp(1j * np.radians(b))
    else:
        s = a * np.exp(1j * np.radians(b))
    S = s.reshape(-1, nports, nports)
    if nports == 2:
        S = S.transpose(0, 2, 1)       # σειρά Touchstone: S11 S21 S12 S22
    return dict(freq=f, s11=S[:, 0, 0], S=S, z0=z0, nports=nports)


def write_s1p(path, freq_hz, s11, z0=50.0, comment=""):
    with open(path, "w", encoding="utf-8") as fh:
        if comment:
            for c in comment.splitlines():
                fh.write(f"! {c}\n")
        fh.write(f"# HZ S RI R {z0:g}\n")
        for f, s in zip(freq_hz, s11):
            fh.write(f"{f:.6e} {s.real:.8f} {s.imag:.8f}\n")


def read_pattern_csv(path):
    """CSV/TSV με στήλες: γωνία (μοίρες), στάθμη (dB). Επιστρέφει (θ_rad, dB κανονικοπ.)."""
    rows = []
    with open(path, encoding="utf-8", errors="replace") as fh:
        for line in fh:
            line = line.strip().replace(";", ",").replace("\t", ",")
            if not line or line[0] in "#!":
                continue
            parts = [p for p in line.split(",") if p.strip()]
            if len(parts) < 2:
                parts = line.split()
            try:
                rows.append((float(parts[0]), float(parts[1])))
            except (ValueError, IndexError):
                continue
    arr = np.array(rows)
    th = np.radians(arr[:, 0])
    db = arr[:, 1] - arr[:, 1].max()
    return th, db


def fit_parallel_rlc(freq, Z):
    """Προσαρμογή παράλληλου RLC στη Z(f) κοντά στον συντονισμό (ελάχιστα τετράγωνα σε Y).

    Y = G + j(ωC − 1/(ωL)). Επιστρέφει dict(R, L, C, f0, Q).
    """
    w = 2 * np.pi * np.asarray(freq)
    Y = 1 / np.asarray(Z)
    G = np.mean(Y.real)
    wr = np.sqrt(w.min() * w.max())              # κλιμάκωση για καλή κατάσταση πίνακα
    A = np.column_stack([w / wr, -wr / w])
    (c1, c2), *_ = np.linalg.lstsq(A, Y.imag, rcond=None)
    C, invL = c1 / wr, c2 * wr
    L = 1 / invL if invL != 0 else np.inf
    f0 = 1 / (2 * np.pi * np.sqrt(abs(L * C)))
    R = 1 / G if G != 0 else np.inf
    Q = R * np.sqrt(abs(C / L))
    return dict(R=R, L=L, C=C, f0=f0, Q=Q)


def fit_resonator(freq, G, z0=50.0):
    """Μη-γραμμική προσαρμογή μετρημένου Γ(f) σε μοντέλο:

        Γ(f) = Γ_Z( R ∥ L ∥ C  +  jωL_s ) · e^{−j2πf·τ}

    (παράλληλο RLC = ρυθμός patch, L_s = επαγωγή τροφοδοσίας, τ = καθυστέρηση καλωδίου).
    Επιστρέφει dict(R, f0, Q, Ls, tau, model(f)).
    """
    from scipy.optimize import least_squares
    f = np.asarray(freq, float)
    G = np.asarray(G, complex)
    i0 = int(np.argmin(np.abs(G)))
    # καθυστέρηση από την κλίση φάσης μακριά από τον συντονισμό
    ph = np.unwrap(np.angle(G))
    edge = np.r_[0:max(len(f) // 10, 3), len(f) - max(len(f) // 10, 3):len(f)]
    tau0 = -np.polyfit(f[edge], ph[edge], 1)[0] / (2 * np.pi)
    g0 = abs(G[i0])
    R0 = z0 * (1 + g0) / (1 - g0)
    fs = f / f[i0]

    def model(p, ff):
        R, f0, Q, Ls, tau = p
        Z = R / (1 + 1j * Q * (ff / f0 - f0 / ff)) + 1j * 2 * np.pi * ff * Ls
        return (Z - z0) / (Z + z0) * np.exp(-1j * 2 * np.pi * ff * tau)

    def res(p):
        p = [p[0], p[1] * f[i0], p[2], p[3] * 1e-9, p[4] * 1e-9]
        d = model(p, f) - G
        return np.r_[d.real, d.imag]
    # Η κλίση φάσης περιέχει και τη φάση του συντονιστή ⇒ πολλαπλές αρχικές τιμές για τ.
    span = 1.0 / max(f[-1] - f[0], 1.0)               # μία περιστροφή στο εύρος σάρωσης
    taus = np.unique(np.r_[np.linspace(-0.5, 3.0, 15) * span, tau0, 0.0]) * 1e9
    best = None
    for t0 in taus:
        for Rs in (R0, z0 * (1 - g0) / (1 + g0)):
            x0 = [Rs, 1.0, 20.0, 0.0, t0]
            r = least_squares(res, x0, bounds=([1, 0.8, 0.5, -20, -50], [1e5, 1.2, 1e4, 20, 50]),
                              max_nfev=400)
            if best is None or r.cost < best.cost:
                best = r
    R, f0r, Q, Ls, tau = best.x
    p = [R, f0r * f[i0], Q, Ls * 1e-9, tau * 1e-9]
    _ = fs
    return dict(R=R, f0=p[1], Q=Q, Ls=p[3], tau=p[4], model=lambda ff: model(p, np.asarray(ff, float)),
                rms=float(np.sqrt(best.cost * 2 / (2 * len(f)))))
