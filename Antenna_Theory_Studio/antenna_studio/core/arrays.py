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


# ---- Σύνθεση Schelkunoff (μοναδιαίος κύκλος z-επιπέδου, Balanis §6.7) ------

def schelkunoff_weights(zeros):
    """Βάρη στοιχείων a_n από τις ρίζες z_k στον μοναδιαίο κύκλο: Π(z − z_k) = Σ a_n z^n."""
    z = np.asarray(zeros, dtype=complex)
    # np.poly επιστρέφει συντελεστές από ανώτερη δύναμη προς σταθερό όρο
    coeffs = np.poly(z)[::-1]
    return coeffs / max(np.max(np.abs(coeffs)), 1e-12)


def schelkunoff_af(theta, zeros, d=0.5, beta=0.0):
    """|AF(θ)| = |Π (e^{jψ} − z_k)| με ψ = kd cosθ + β."""
    th = np.asarray(theta, dtype=float)
    psi = 2 * np.pi * d * np.cos(th) + beta
    z = np.exp(1j * psi)
    af = np.ones_like(z, dtype=complex)
    for zk in zeros:
        af *= (z - zk)
    return np.abs(af) / max(np.max(np.abs(af)), 1e-12)


# ---- Ευρυζωνική σάρωση: Phase Shifters vs True-Time Delay (Beam Squint) ----

def beam_squint_factor(theta_broadside, N, d_f0, scan_deg, f_ratio, mode="phase"):
    """Παράγοντας διάταξης σε συχνότητα f = f_ratio · f0 (γωνία από broadside).

    mode='phase': σταθερή φάση β₀ = −k₀ d sin(θ₀) ⇒ η δέσμη ολισθαίνει (beam squint).
    mode='ttd'  : πραγματική χρονική καθυστέρηση τ_n = x_n sin(θ₀)/c ⇒ μηδενικό squint!
    """
    th = np.asarray(theta_broadside, dtype=float)
    n = np.arange(N) - (N - 1) / 2.0
    if mode == "ttd":
        psi = 2 * np.pi * d_f0 * f_ratio * (np.sin(th) - np.sin(np.radians(scan_deg)))
    else:
        psi = 2 * np.pi * d_f0 * (f_ratio * np.sin(th) - np.sin(np.radians(scan_deg)))
    af = np.exp(1j * np.outer(psi, n)) @ np.ones(N)
    return np.abs(af) / N


def squint_angle_deg(scan_deg, f_ratio):
    """Θεωρητική γωνία δέσμης με σταθερούς phase shifters: sinθ(f) = (f0/f)·sinθ0."""
    s = np.sin(np.radians(scan_deg)) / max(f_ratio, 1e-6)
    return float(np.degrees(np.arcsin(np.clip(s, -1.0, 1.0))))


# ---- Έξυπνες Κεραίες, DOA & MIMO (Balanis Κεφ. 16 / 5G) ---------------------

def _ula_steering(N, d, theta_deg):
    """Διάνυσμα οδήγησης ULA για γωνία από broadside (μοίρες)."""
    n = np.arange(N)
    return np.exp(1j * 2 * np.pi * d * n * np.sin(np.radians(theta_deg)))


def mvdr_weights(N, d, theta_sig_deg, theta_int_degs, snr_db=20.0, inr_db=30.0):
    """Προσαρμοστικός διαμορφωτής δέσμης MVDR / Capon: w = R⁻¹a / (aᴴR⁻¹a)."""
    a_s = _ula_steering(N, d, theta_sig_deg)
    R = np.eye(N, dtype=complex)  # ισχύς θορύβου = 1
    p_s = 10 ** (snr_db / 10.0)
    p_i = 10 ** (inr_db / 10.0)
    R = R + 0.0 * p_s * np.outer(a_s, a_s.conj())
    for ti in theta_int_degs:
        ai = _ula_steering(N, d, ti)
        R = R + p_i * np.outer(ai, ai.conj())
    Rinv_a = np.linalg.solve(R, a_s)
    w = Rinv_a / (a_s.conj() @ Rinv_a)
    # Υπολογισμός SINR εξόδου
    sig_pow = p_s * abs(w.conj() @ a_s) ** 2
    in_pow = float(np.real(w.conj() @ R @ w))
    sinr_db = 10 * np.log10(max(sig_pow, 1e-18) / max(in_pow, 1e-18))
    return w, sinr_db


def doa_spectra(N, d, thetas_deg, snr_db=15.0, n_snapshots=250, seed=0):
    """Εκτίμηση γωνίας άφιξης (DOA): Bartlett, Capon (MVDR) και MUSIC."""
    rng = np.random.default_rng(seed)
    M = len(thetas_deg)
    A = np.column_stack([_ula_steering(N, d, th) for th in thetas_deg]) if M else np.zeros((N, 0), complex)
    amp = 10 ** (snr_db / 20.0)
    S = (rng.normal(size=(M, n_snapshots)) + 1j * rng.normal(size=(M, n_snapshots))) / np.sqrt(2) * amp
    noise = (rng.normal(size=(N, n_snapshots)) + 1j * rng.normal(size=(N, n_snapshots))) / np.sqrt(2)
    X = A @ S + noise
    R = (X @ X.conj().T) / n_snapshots + 1e-6 * np.eye(N)
    Rinv = np.linalg.inv(R)
    eigvals, eigvecs = np.linalg.eigh(R)
    # Υποχώρος θορύβου: τα N − M μικρότερα ιδιοδιανύσματα
    En = eigvecs[:, :max(1, N - M)]
    Pn = En @ En.conj().T

    grid = np.linspace(-90, 90, 721)
    n = np.arange(N)[:, None]
    Steer = np.exp(1j * 2 * np.pi * d * n * np.sin(np.radians(grid))[None, :])  # (N, G)
    bart = np.real(np.sum(Steer.conj() * (R @ Steer), axis=0))
    capon = 1.0 / np.maximum(np.real(np.sum(Steer.conj() * (Rinv @ Steer), axis=0)), 1e-12)
    music = 1.0 / np.maximum(np.real(np.sum(Steer.conj() * (Pn @ Steer), axis=0)), 1e-12)

    def _norm_db(x):
        return 10 * np.log10(np.maximum(x / max(np.max(x), 1e-18), 1e-6))

    return grid, _norm_db(bart), _norm_db(capon), _norm_db(music)


def mimo_ecc_sparams(s11, s21, s12, s22):
    """Envelope Correlation Coefficient (ECC) 2×2 MIMO από S-παραμέτρους (Blanch 2003)."""
    num = np.abs(np.conj(s11) * s12 + np.conj(s21) * s22) ** 2
    den = (1.0 - np.abs(s11) ** 2 - np.abs(s21) ** 2) * (1.0 - np.abs(s22) ** 2 - np.abs(s12) ** 2)
    return np.clip(num / np.maximum(den, 1e-12), 0.0, 1.0)


def mimo_diversity_gain(ecc):
    """Κέρδος ποικιλομορφίας (dB): DG = 10·√(1 − |ρ|²)."""
    return 10.0 * np.sqrt(np.maximum(1.0 - np.asarray(ecc), 0.0))


def mimo_capacity_bps_hz(Nt, Nr, snr_db, rho=0.0, trials=2000, seed=0):
    """Εργοδική χωρητικότητα MIMO (bits/s/Hz): E[log2 det(I + SNR/Nt · H Hᴴ)].

    Κανάλι Rayleigh με συσχέτιση Kronecker R = ρ^|i−j| σε πομπό ΚΑΙ δέκτη
    (H = Rr^½ · Hw · Rt^½). Monte Carlo με σταθερό seed ⇒ ίδιο αποτέλεσμα κάθε φορά.
    Αναφορές: 1×1 @20 dB ≈ 5.9, 4×4 @20 dB ≈ 22.2 b/s/Hz (i.i.d.).
    """
    snr = 10 ** (snr_db / 10.0)
    rng = np.random.default_rng(seed)

    def corr_sqrt(n):
        R = rho ** np.abs(np.subtract.outer(np.arange(n), np.arange(n)))
        w, V = np.linalg.eigh(R)
        return V @ np.diag(np.sqrt(np.maximum(w, 0.0))) @ V.conj().T

    Rt, Rr = corr_sqrt(int(Nt)), corr_sqrt(int(Nr))
    shape = (int(trials), int(Nr), int(Nt))
    Hw = (rng.standard_normal(shape) + 1j * rng.standard_normal(shape)) / np.sqrt(2.0)
    H = Rr @ Hw @ Rt
    M = np.eye(int(Nr)) + (snr / Nt) * (H @ np.conj(np.swapaxes(H, 1, 2)))
    _, logdet = np.linalg.slogdet(M)
    return float(np.mean(logdet) / np.log(2.0))
