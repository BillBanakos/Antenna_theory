"""
core/touchstone.py — Ανάγνωση/εγγραφή Touchstone (.s1p/.s2p), διαγραμμάτων CSV,
προσαρμογή συντονιστή RLC, Time-Domain Reflectometry / Gating (IFFT) και εξαγωγή
κέρδους 2 κεραιών από S21.
"""

import numpy as np

C0 = 2.99792458e8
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


def write_s2p(path, freq_hz, S, z0=50.0, comment=""):
    """Εγγραφή 2-port Touchstone (.s2p) με σειρά S11 S21 S12 S22."""
    with open(path, "w", encoding="utf-8") as fh:
        if comment:
            for c in comment.splitlines():
                fh.write(f"! {c}\n")
        fh.write(f"# HZ S RI R {z0:g}\n")
        for f, mat in zip(freq_hz, S):
            s11, s21, s12, s22 = mat[0, 0], mat[1, 0], mat[0, 1], mat[1, 1]
            fh.write(f"{f:.6e} {s11.real:.7f} {s11.imag:.7f} {s21.real:.7f} {s21.imag:.7f} "
                     f"{s12.real:.7f} {s12.imag:.7f} {s22.real:.7f} {s22.imag:.7f}\n")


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


# ---- Time-Domain Reflectometry & Gating (IFFT) -----------------------------

def time_domain_s11(freq, s11, pad=4):
    """Μετασχηματισμός S11(f) στο πεδίο χρόνου (IFFT με παράθυρο Hann).

    Επιστρέφει (t_ns, mag_db, td_complex). Η χρονική ανάλυση είναι Δt = 1/BW.
    """
    f = np.asarray(freq, dtype=float)
    s = np.asarray(s11, dtype=complex)
    n = len(f)
    df = float(np.median(np.diff(f)))
    nfft = int(2 ** np.ceil(np.log2(max(n * pad, 64))))
    win = np.hanning(n)
    sw = s * win / max(np.mean(win), 1e-12)
    td = np.fft.ifft(sw, n=nfft)
    # Προσαρμογή κλίμακας για zero-padding
    td = td * (nfft / n)
    t = np.arange(nfft) / (nfft * df)
    # Κεντράρισμα γύρω από 0 για να φαίνονται και αρνητικές καθυστερήσεις
    t = np.fft.fftshift(np.fft.fftfreq(nfft, d=df))
    td = np.fft.fftshift(td)
    mag_db = 20 * np.log10(np.maximum(np.abs(td), 1e-6))
    return t * 1e9, mag_db, td


def time_domain_gate(freq, s11, t_start_ns, t_end_ns, pad=4):
    """Εφαρμόζει χρονική πύλη [t_start_ns, t_end_ns] (π.χ. αφαίρεση ανακλάσεων δωματίου)."""
    f = np.asarray(freq, dtype=float)
    s = np.asarray(s11, dtype=complex)
    n = len(f)
    df = float(np.median(np.diff(f)))
    nfft = int(2 ** np.ceil(np.log2(max(n * pad, 64))))
    t_ns = np.fft.fftfreq(nfft, d=df) * 1e9
    td = np.fft.ifft(s, n=nfft)
    # Ομαλή πύλη (raised-cosine άκρα)
    width = max(t_end_ns - t_start_ns, 1e-12)
    edge = 0.15 * width                                   # 15% ομαλά άκρα
    x = np.clip(np.minimum(t_ns - t_start_ns, t_end_ns - t_ns) / edge, 0.0, 1.0)
    gate = 0.5 - 0.5 * np.cos(np.pi * x)                  # raised cosine (0 εκτός πύλης)
    s_gated = np.fft.fft(td * gate)[:n]
    return s_gated


def two_antenna_gain_db(freq, s21, distance_m):
    """Μέθοδος 2 όμοιων κεραιών (Friis): |S21|² = G² (λ/(4πR))² ⇒ G_dBi."""
    f = np.asarray(freq, dtype=float)
    s21 = np.asarray(s21, dtype=complex)
    lam = C0 / f
    fsl_db = 20 * np.log10(4 * np.pi * distance_m / lam)
    s21_db = 20 * np.log10(np.maximum(np.abs(s21), 1e-12))
    return 0.5 * (s21_db + fsl_db)


# ---- Προσαρμογή συντονιστή RLC ---------------------------------------------

def fit_parallel_rlc(freq, Z):
    w = 2 * np.pi * np.asarray(freq)
    Y = 1 / np.asarray(Z)
    G = np.mean(Y.real)
    wr = np.sqrt(w.min() * w.max())
    A = np.column_stack([w / wr, -wr / w])
    (c1, c2), *_ = np.linalg.lstsq(A, Y.imag, rcond=None)
    C, invL = c1 / wr, c2 * wr
    L = 1 / invL if invL != 0 else np.inf
    f0 = 1 / (2 * np.pi * np.sqrt(abs(L * C)))
    R = 1 / G if G != 0 else np.inf
    Q = R * np.sqrt(abs(C / L))
    return dict(R=R, L=L, C=C, f0=f0, Q=Q)


def fit_resonator(freq, G, z0=50.0):
    """Μη-γραμμική προσαρμογή μετρημένου Γ(f) σε R∥L∥C + jωL_s + καθυστέρηση καλωδίου τ."""
    from scipy.optimize import least_squares
    f = np.asarray(freq, float)
    G = np.asarray(G, complex)
    i0 = int(np.argmin(np.abs(G)))
    ph = np.unwrap(np.angle(G))
    edge = np.r_[0:max(len(f) // 10, 3), len(f) - max(len(f) // 10, 3):len(f)]
    tau0 = -np.polyfit(f[edge], ph[edge], 1)[0] / (2 * np.pi)
    g0 = abs(G[i0])
    R0 = z0 * (1 + g0) / max(1 - g0, 1e-4)

    def model(p, ff):
        R, f0, Q, Ls, tau = p
        Z = R / (1 + 1j * Q * (ff / f0 - f0 / ff)) + 1j * 2 * np.pi * ff * Ls
        return (Z - z0) / (Z + z0) * np.exp(-1j * 2 * np.pi * ff * tau)

    def res(p):
        p = [p[0], p[1] * f[i0], p[2], p[3] * 1e-9, p[4] * 1e-9]
        d = model(p, f) - G
        return np.r_[d.real, d.imag]

    span = 1.0 / max(f[-1] - f[0], 1.0)
    taus = np.unique(np.r_[np.linspace(-0.5, 3.0, 15) * span, tau0, 0.0]) * 1e9
    best = None
    for t0 in taus:
        for Rs in (R0, z0 * (1 - g0) / (1 + g0)):
            x0 = [np.clip(Rs, 2, 1e4), 1.0, 20.0, 0.0, np.clip(t0, -49, 49)]
            r = least_squares(res, x0, bounds=([1, 0.8, 0.5, -20, -50], [1e5, 1.2, 1e4, 20, 50]),
                              max_nfev=400)
            if best is None or r.cost < best.cost:
                best = r
    R, f0r, Q, Ls, tau = best.x
    p = [R, f0r * f[i0], Q, Ls * 1e-9, tau * 1e-9]
    return dict(R=R, f0=p[1], Q=Q, Ls=p[3], tau=p[4], model=lambda ff: model(p, np.asarray(ff, float)),
                rms=float(np.sqrt(best.cost * 2 / (2 * len(f)))))
