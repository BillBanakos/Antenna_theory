"""
core/mom.py — Μέθοδος Ροπών (MoM) για λεπτά σύρματα (2D παράλληλα + 3D γενικά).

1. Παράλληλα z-προσανατολισμένα σύρματα (δίπολα, Yagi–Uda, LPDA):
   Galerkin με τμηματικά-ημιτονοειδείς (PWS) βάσεις (μέθοδος Richmond, όπως NEC),
   με επιλογή προσαρμοστικής κατάτμησης ανά μήκος σύρματος (build_matrix_adaptive).

2. Γενική 3D γεωμετρία λεπτών συρμάτων (solve_wires_3d):
   EFIE Galerkin με τριγωνικές (rooftop/PWL) βάσεις και μειωμένο πυρήνα —
   υποστηρίζει V-δίπολα, μονόπολα πάνω από PEC (είδωλο), αναδιπλωμένα δίπολα,
   μεγάλους κυκλικούς/τετραγωνικούς βρόχους και εξαγωγή σε NEC2 (.nec).

Όλα τα μήκη σε μήκη κύματος (λ = 1).
"""

import numpy as np

ETA0 = 119.9169832 * np.pi
K0 = 2 * np.pi                      # k για λ = 1
_GX, _GW = np.polynomial.legendre.leggauss(24)
_GX4, _GW4 = np.polynomial.legendre.leggauss(4)
_trapz = getattr(np, "trapezoid", None) or getattr(np, "trapz")


class WireResult:
    """Αποτέλεσμα επίλυσης παράλληλων συρμάτων: ρεύματα, εμπέδηση, διαγράμματα."""

    def __init__(self, wires, nodes, coeffs, delta, Zin, feed_wire, radius):
        self.wires = wires          # λίστα dict(L, x, V)
        self.nodes = nodes          # λίστα θέσεων εσωτερικών κόμβων (κέντρα βάσεων)
        self.coeffs = coeffs        # λίστα μιγαδικών ρευμάτων κόμβων [A] για V=1 V
        self.delta = delta          # λίστα μηκών τμημάτων Δ
        self.Zin = Zin
        self.feed_wire = feed_wire
        self.radius = radius
        self.z, self.I, self.dz = [], [], []
        for w, zn, c, d in zip(wires, nodes, coeffs, delta):
            zz = np.linspace(-w["L"] / 2, w["L"] / 2, 8 * (len(zn) + 1) + 1)
            self.z.append(zz)
            self.I.append(current_on_grid(zz, zn, c, d))
            self.dz.append(zz[1] - zz[0])

    # ---- μακρινό πεδίο -----------------------------------------------------
    def radiation_vector(self, theta, phi):
        """S(θ,φ) = sinθ Σ ∫ I(z) e^{jk(z cosθ + x sinθ cosφ)} dz  (σύρματα στο y=0)."""
        th = np.asarray(theta, dtype=float)
        ph = np.asarray(phi, dtype=float)
        shape = np.broadcast(th, ph).shape
        thf = np.broadcast_to(th, shape).ravel()
        phf = np.broadcast_to(ph, shape).ravel()
        S = np.zeros(thf.shape, dtype=complex)
        ct = np.cos(thf)
        for w, z, I, dz in zip(self.wires, self.z, self.I, self.dz):
            wgt = np.full(z.shape, dz); wgt[0] = wgt[-1] = dz / 2
            ez = np.exp(1j * K0 * np.outer(ct, z))
            acc = ez @ (I * wgt)
            S += acc * np.exp(1j * K0 * w["x"] * np.sin(thf) * np.cos(phf))
        return (np.sin(thf) * S).reshape(shape)

    def intensity(self, theta, phi):
        """U(θ,φ) σε W/sr για V = 1 V:  η k²/(32π²) |S|²."""
        return ETA0 * K0 ** 2 / (32 * np.pi ** 2) * np.abs(self.radiation_vector(theta, phi)) ** 2

    def _grid(self, n):
        th = np.linspace(0, np.pi, n)
        ph = np.linspace(0, 2 * np.pi, 2 * n - 1)
        T, P = np.meshgrid(th, ph, indexing="ij")
        return th, ph, T, P

    def radiated_power(self, n=61):
        th, ph, T, P = self._grid(n)
        U = self.intensity(T, P)
        return float(_trapz(_trapz(U * np.sin(T), ph, axis=1), th))

    def feed_current(self):
        c = self.coeffs[self.feed_wire]
        return c[len(c) // 2]

    def input_power(self):
        return 0.5 * float(np.real(np.conj(self.feed_current())))

    def max_directivity(self, n=61):
        th, ph, T, P = self._grid(n)
        U = self.intensity(T, P)
        Prad = float(_trapz(_trapz(U * np.sin(T), ph, axis=1), th))
        i = np.unravel_index(np.argmax(U), U.shape)
        return 4 * np.pi * U[i] / Prad, th[i[0]], ph[i[1]]

    def to_nec_segments(self, lam_m=1.0):
        """Επιστρέφει λίστα τμημάτων ((x1,y1,z1), (x2,y2,z2), nseg) σε μέτρα για εξαγωγή NEC2."""
        segs = []
        for w, zn in zip(self.wires, self.nodes):
            x = w["x"] * lam_m
            L = w["L"] * lam_m
            segs.append(((x, 0.0, -L / 2), (x, 0.0, L / 2), len(zn) + 1))
        return segs


def current_on_grid(z, nodes, coeffs, delta):
    """Ανασύνθεση I(z) = Σ c_n · sin k(Δ−|z−z_n|)/sin kΔ."""
    z = np.asarray(z, dtype=float)
    u = np.abs(z[:, None] - nodes[None, :])
    f = np.where(u < delta, np.sin(K0 * (delta - u)) / np.sin(K0 * delta), 0.0)
    return f @ coeffs


def _ez_pws(zt, rho, zn, delta):
    """E_z (για ρεύμα κόμβου 1 A) της PWS βάσης με κέντρο zn, σε σημεία zt."""
    R0 = np.sqrt(rho ** 2 + (zt - zn) ** 2)
    R1 = np.sqrt(rho ** 2 + (zt - zn + delta) ** 2)
    R2 = np.sqrt(rho ** 2 + (zt - zn - delta) ** 2)
    g = lambda R: np.exp(-1j * K0 * R) / R
    return (-1j * ETA0 / (4 * np.pi * np.sin(K0 * delta))
            * (g(R1) + g(R2) - 2 * np.cos(K0 * delta) * g(R0)))


def _test_points(zm, delta):
    """Σημεία/βάρη Gauss για ∫ f_m(z)(·)dz σε δύο μισά (×2 υποδιαιρέσεις)."""
    pts, wts = [], []
    for a, b in ((zm - delta, zm - delta / 2), (zm - delta / 2, zm),
                 (zm, zm + delta / 2), (zm + delta / 2, zm + delta)):
        h = (b - a) / 2
        x = (a + b) / 2 + h * _GX
        pts.append(x); wts.append(h * _GW)
    zt = np.concatenate(pts); wt = np.concatenate(wts)
    ft = np.sin(K0 * (delta - np.abs(zt - zm))) / np.sin(K0 * delta)
    return zt, wt * ft


def build_matrix(wires, radius, nseg):
    """Πίνακας Galerkin PWS με ομοιόμορφο nseg. Επιστρέφει (Z, nb, nodes, delta)."""
    nseg = max(4, int(nseg) + (int(nseg) % 2))
    nmax = int(min(w["L"] for w in wires) / (4 * radius))
    nseg = max(4, min(nseg, nmax - nmax % 2))
    nodes, delta, tests = [], [], []
    for w in wires:
        d = w["L"] / nseg
        zn = -w["L"] / 2 + d * np.arange(1, nseg)
        nodes.append(zn); delta.append(d)
        tp = [_test_points(z, d) for z in zn]
        tests.append((np.array([t[0] for t in tp]), np.array([t[1] for t in tp])))
    nb = nseg - 1
    nw = len(wires)
    Z = np.zeros((nw * nb, nw * nb), dtype=complex)
    for i, wi in enumerate(wires):
        for j, wj in enumerate(wires):
            rho = radius if i == j else max(abs(wi["x"] - wj["x"]), radius)
            ZT, WT = tests[i]
            E = _ez_pws(ZT[:, :, None], rho, nodes[j][None, None, :], delta[j])
            Z[i * nb:(i + 1) * nb, j * nb:(j + 1) * nb] = -np.einsum("mp,mpn->mn", WT, E)
    return Z, nb, nodes, delta


def build_matrix_adaptive(wires, radius, segs_per_lam=20, min_seg=6, max_seg=44):
    """Προσαρμοστική κατάτμηση ανά μήκος σύρματος (ιδανικό για LPDA / ευρυζωνικά).

    Κάθε σύρμα παίρνει άρτιο πλήθος τμημάτων ανάλογο του L/λ, τηρώντας Δ ≥ 4a.
    Επιστρέφει (Z, offsets, nbs, nodes, delta).
    """
    nodes, delta, tests, nbs = [], [], [], []
    for w in wires:
        ns = int(round(w["L"] * segs_per_lam))
        ns = max(min_seg, min(max_seg, ns))
        ns += ns % 2
        nmax = max(4, int(w["L"] / (4 * radius)))
        nmax -= nmax % 2
        ns = max(4, min(ns, nmax))
        d = w["L"] / ns
        zn = -w["L"] / 2 + d * np.arange(1, ns)
        nodes.append(zn); delta.append(d); nbs.append(ns - 1)
        tp = [_test_points(z, d) for z in zn]
        tests.append((np.array([t[0] for t in tp]), np.array([t[1] for t in tp])))
    offsets = np.cumsum([0] + nbs[:-1]).tolist()
    ntot = sum(nbs)
    Z = np.zeros((ntot, ntot), dtype=complex)
    for i, wi in enumerate(wires):
        oi, ni = offsets[i], nbs[i]
        ZT, WT = tests[i]
        for j, wj in enumerate(wires):
            oj, nj = offsets[j], nbs[j]
            rho = radius if i == j else max(abs(wi["x"] - wj["x"]), radius)
            E = _ez_pws(ZT[:, :, None], rho, nodes[j][None, None, :], delta[j])
            Z[oi:oi + ni, oj:oj + nj] = -np.einsum("mp,mpn->mn", WT, E)
    return Z, offsets, nbs, nodes, delta


def solve_wires(wires, radius=0.005, nseg=40, adaptive=False):
    """Λύνει σύστημα παράλληλων συρμάτων (Galerkin PWS)."""
    nw = len(wires)
    if adaptive:
        Z, offsets, nbs, nodes, delta = build_matrix_adaptive(wires, radius, segs_per_lam=max(12, nseg))
        V = np.zeros(sum(nbs), dtype=complex)
        for i, wi in enumerate(wires):
            V[offsets[i] + nbs[i] // 2] = wi.get("V", 0.0)
        c = np.linalg.solve(Z, V)
        coeffs = [c[offsets[j]:offsets[j] + nbs[j]] for j in range(nw)]
    else:
        Z, nb, nodes, delta = build_matrix(wires, radius, nseg)
        V = np.zeros(nw * nb, dtype=complex)
        for i, wi in enumerate(wires):
            V[i * nb + nb // 2] = wi.get("V", 0.0)
        c = np.linalg.solve(Z, V)
        coeffs = [c[j * nb:(j + 1) * nb] for j in range(nw)]
    feed = next((k for k, w in enumerate(wires) if w.get("V", 0) != 0), 0)
    Iin = coeffs[feed][len(coeffs[feed]) // 2]
    Zin = wires[feed].get("V", 1.0) / Iin if abs(Iin) > 0 else complex(np.inf)
    return WireResult(wires, nodes, coeffs, delta, Zin, feed, radius)


def solve_dipole(L, radius=0.005, nseg=40):
    return solve_wires([dict(L=L, x=0.0, V=1.0)], radius, nseg)


def sinusoidal_current(z, L):
    """Υπόθεση ημιτονοειδούς ρεύματος (κανονικοποίηση στο μέγιστο)."""
    return np.sin(K0 * (L / 2 - np.abs(z)))


# --------------------------------------------------------------------------
#  Yagi–Uda
# --------------------------------------------------------------------------

def yagi_geometry(n_dir=1, L_ref=0.482, L_drv=0.47, L_dir=0.442,
                  s_ref=0.2, s_dir=0.2):
    """Ανακλαστήρας στο x=−s_ref, οδηγούμενο στο 0, κατευθυντήρες στο +x."""
    wires = [dict(L=L_ref, x=-s_ref, V=0.0, role="R"),
             dict(L=L_drv, x=0.0, V=1.0, role="D")]
    for k in range(n_dir):
        wires.append(dict(L=L_dir, x=s_dir * (k + 1), V=0.0, role=f"D{k + 1}"))
    return wires


def yagi_metrics(res, n=61):
    """Κέρδος (dBi), λόγος εμπρός/πίσω (dB), Zin, ισοζύγιο ισχύος."""
    D, th, ph = res.max_directivity(n)
    U_f = res.intensity(np.pi / 2, 0.0)
    U_b = res.intensity(np.pi / 2, np.pi)
    fb = 10 * np.log10(max(U_f, 1e-30) / max(U_b, 1e-30))
    eff = res.radiated_power(n) / max(res.input_power(), 1e-30)
    return dict(D=D, D_dBi=10 * np.log10(D), FB_dB=fb, Zin=res.Zin,
                theta_max=np.degrees(th), phi_max=np.degrees(ph), power_balance=eff)


# ==========================================================================
#  Γενικός 3D Thin-Wire EFIE MoM (τριγωνικές βάσεις σε αυθαίρετα 3D τμήματα)
# ==========================================================================

class Wire3DResult:
    """Αποτέλεσμα 3D MoM: κόμβοι, τμήματα, μιγαδικά ρεύματα, Zin, 3D μακρινό πεδίο."""

    def __init__(self, pts, segs, seg_mid, seg_vec, seg_len, basis_pairs, coeffs,
                 Zin, feed_idx, radius, ground_half=False):
        self.pts = pts                  # (Nv, 3)
        self.segs = segs                # (Ns, 2) δείκτες άκρων
        self.seg_mid = seg_mid          # (Ns, 3)
        self.seg_vec = seg_vec          # (Ns, 3) διάνυσμα τμήματος (p2 - p1)
        self.seg_len = seg_len          # (Ns,)
        self.basis_pairs = basis_pairs  # [(s_minus, s_plus), ...]
        self.coeffs = coeffs            # (Nb,) ρεύματα βάσεων [A]
        self.Zin = Zin
        self.feed_idx = feed_idx
        self.radius = radius
        self.ground_half = ground_half  # True για μονόπολο (ακτινοβολία μόνο z ≥ 0)
        # Μέσο ρεύμα σε κάθε τμήμα για οπτικοποίηση και μακρινό πεδίο
        self.I_seg = np.zeros(len(segs), dtype=complex)
        for c, (sm, sp) in zip(coeffs, basis_pairs):
            self.I_seg[sm] += 0.5 * c
            self.I_seg[sp] += 0.5 * c

    def far_field_components(self, theta, phi):
        """Διανυσματικό μακρινό πεδίο (N_theta, N_phi) ανάλογο του ∫ I(r') e^{jk r̂·r'} dl'."""
        th = np.asarray(theta, dtype=float)
        ph = np.asarray(phi, dtype=float)
        shape = np.broadcast(th, ph).shape
        thf = np.broadcast_to(th, shape).ravel()
        phf = np.broadcast_to(ph, shape).ravel()
        st, ct = np.sin(thf), np.cos(thf)
        sp, cp = np.sin(phf), np.cos(phf)
        # Μοναδιαία διανύσματα r̂, θ̂, φ̂: (M, 3)
        r_hat = np.column_stack([st * cp, st * sp, ct])
        th_hat = np.column_stack([ct * cp, ct * sp, -st])
        ph_hat = np.column_stack([-sp, cp, np.zeros_like(st)])
        # Φάση e^{jk r̂·r_m} για κάθε τμήμα: (M, Ns)
        phase = np.exp(1j * K0 * (r_hat @ self.seg_mid.T))
        # Ροπή ρεύματος ανά τμήμα: (Ns, 3)
        Jdl = self.I_seg[:, None] * self.seg_vec
        # Διάνυσμα N = Σ (I dl) e^{jk r̂·r_m}: (M, 3)
        Nvec = phase @ Jdl
        Nth = np.sum(Nvec * th_hat, axis=1)
        Nph = np.sum(Nvec * ph_hat, axis=1)
        if self.ground_half:
            mask = thf <= np.pi / 2 + 1e-9
            Nth = np.where(mask, Nth, 0.0)
            Nph = np.where(mask, Nph, 0.0)
        return Nth.reshape(shape), Nph.reshape(shape)

    def intensity(self, theta, phi):
        """Ένταση ακτινοβολίας U(θ,φ) σε W/sr (V = 1 V)."""
        Nth, Nph = self.far_field_components(theta, phi)
        return ETA0 * K0 ** 2 / (32 * np.pi ** 2) * (np.abs(Nth) ** 2 + np.abs(Nph) ** 2)

    def radiated_power(self, n=49):
        th = np.linspace(0, np.pi / 2 if self.ground_half else np.pi, n)
        ph = np.linspace(0, 2 * np.pi, 2 * n - 1)
        T, P = np.meshgrid(th, ph, indexing="ij")
        U = self.intensity(T, P)
        return float(_trapz(_trapz(U * np.sin(T), ph, axis=1), th))

    def input_power(self):
        Iin = self.coeffs[self.feed_idx]
        # Για μονόπολο με εικόνα, το διπλό σύστημα έχει V_total=2V (1V πάνω + 1V κάτω),
        # αλλά το φυσικό μονόπολο στο z≥0 έχει τη μισή τάση και τη μισή Zin
        scale = 0.25 if self.ground_half else 0.5
        return scale * float(np.real(np.conj(Iin)))

    def max_directivity(self, n=49):
        th = np.linspace(0, np.pi / 2 if self.ground_half else np.pi, n)
        ph = np.linspace(0, 2 * np.pi, 2 * n - 1)
        T, P = np.meshgrid(th, ph, indexing="ij")
        U = self.intensity(T, P)
        Prad = float(_trapz(_trapz(U * np.sin(T), ph, axis=1), th))
        i = np.unravel_index(np.argmax(U), U.shape)
        return 4 * np.pi * U[i] / max(Prad, 1e-30), th[i[0]], ph[i[1]]


def _seg_integral_green(r_obs, p1, p2, a):
    """Αριθμητικό ∫ G(R) dl' σε ευθύγραμμο τμήμα [p1, p2] με 4-σημείων Gauss (×2 υποδιαιρ.)."""
    L = np.linalg.norm(p2 - p1)
    # 8 σημεία Gauss σε 2 υποδιαστήματα για ακρίβεια κοντά στη διαγώνιο
    t1 = 0.25 + 0.25 * _GX4
    t2 = 0.75 + 0.25 * _GX4
    ts = np.concatenate([t1, t2])
    ws = np.concatenate([0.25 * _GW4, 0.25 * _GW4]) * L
    pts = p1[None, :] + ts[:, None] * (p2 - p1)[None, :]      # (8, 3)
    diff = r_obs[:, None, :] - pts[None, :, :]                # (M, 8, 3)
    R = np.sqrt(np.sum(diff ** 2, axis=-1) + a ** 2)          # (M, 8)
    G = np.exp(-1j * K0 * R) / (4 * np.pi * R)
    return G @ ws                                             # (M,)


def solve_wires_3d(polylines, radius=0.002, closed=False, feed_point=(0.0, 0.0, 0.0),
                   ground_half=False):
    """Επιλύει αυθαίρετη 3D γεωμετρία λεπτών συρμάτων με τριγωνικές βάσεις (EFIE Galerkin).

    polylines : λίστα από πίνακες (K_i, 3) κορυφών κάθε σύρματος (σε μήκη κύματος).
    closed    : bool ή λίστα bool ανά polyline (True για κλειστούς βρόχους).
    feed_point: 3D σημείο κοντά στον κόμβο τροφοδοσίας (delta-gap 1 V).
    """
    if isinstance(closed, bool):
        closed_list = [closed] * len(polylines)
    else:
        closed_list = list(closed)

    pts_list, segs_list, basis_pairs = [], [], []
    pt_offset = 0
    for poly, is_closed in zip(polylines, closed_list):
        poly = np.asarray(poly, dtype=float)
        K = len(poly)
        pts_list.append(poly)
        s0 = len(segs_list)
        n_segs = K if is_closed else K - 1
        for i in range(n_segs):
            segs_list.append((pt_offset + i, pt_offset + ((i + 1) % K)))
        # Βάσεις σε κάθε εσωτερικό κόμβο (ή όλους τους κόμβους αν είναι κλειστός)
        if is_closed:
            for i in range(n_segs):
                basis_pairs.append((s0 + (i - 1) % n_segs, s0 + i))
        else:
            for i in range(n_segs - 1):
                basis_pairs.append((s0 + i, s0 + i + 1))
        pt_offset += K

    pts = np.vstack(pts_list)
    segs = np.array(segs_list, dtype=int)
    p1 = pts[segs[:, 0]]
    p2 = pts[segs[:, 1]]
    seg_vec = p2 - p1
    seg_len = np.linalg.norm(seg_vec, axis=1)
    seg_mid = 0.5 * (p1 + p2)
    seg_hat = seg_vec / seg_len[:, None]
    Ns = len(segs)

    # Προϋπολογισμός πίνακα πράσινου ψ_pq = ∫_{seg q} G(r_mid_p, r') dl'  (Ns × Ns)
    psi = np.zeros((Ns, Ns), dtype=complex)
    for q in range(Ns):
        psi[:, q] = _seg_integral_green(seg_mid, p1[q], p2[q], radius)
    # Αυτο-όρος ακριβής για ευθύγραμμο τμήμα: (1/(4π)) [2 asinh(L/(2a)) - j k L]
    for q in range(Ns):
        Lq = seg_len[q]
        psi[q, q] = (2.0 * np.arcsinh(Lq / (2.0 * radius)) - 1j * K0 * Lq) / (4.0 * np.pi)

    # Πίνακας EFIE (Galerkin σε τριγωνικές βάσεις με προσέγγιση κέντρου ημι-τμήματος):
    # Z_mn = j k η (l_m/2 · l_n/2) (t̂_m · t̂_n) ψ + (η/(jk)) (∇·f_m)(∇·f_n) ψ
    Nb = len(basis_pairs)
    Z = np.zeros((Nb, Nb), dtype=complex)
    c_ind = 1j * K0 * ETA0
    c_cap = ETA0 / (1j * K0)
    sm = np.array([bp[0] for bp in basis_pairs])
    sp = np.array([bp[1] for bp in basis_pairs])

    # Αποτελεσματικός διανυσματικός υπολογισμός όλων των συνδυασμών (m±, n±)
    for idx_m, sgn_m in ((sm, +1.0), (sp, -1.0)):
        lm = seg_len[idx_m]
        hm = seg_hat[idx_m]
        for idx_n, sgn_n in ((sm, +1.0), (sp, -1.0)):
            ln = seg_len[idx_n]
            hn = seg_hat[idx_n]
            dot_hat = hm @ hn.T                                  # (Nb, Nb)
            psi_sub = psi[np.ix_(idx_m, idx_n)]                  # (Nb, Nb)
            # Τριγωνική βάση: ∫ f = L/2, ∫ ∇·f = ±1 (διαίρεση με L και πολλαπλασιασμός με L)
            # Το psi είναι ∫_{seg} G dl' (= L * μέση G) ⇒ διαιρούμε με L_n για τη φόρτιση!
            ind_term = c_ind * (0.25 * lm[:, None] * dot_hat) * psi_sub
            cap_term = c_cap * (sgn_m * sgn_n) * (psi_sub / ln[None, :])
            Z += ind_term + cap_term

    # Επιλογή βάσης τροφοδοσίας πιο κοντά στο feed_point
    fp = np.asarray(feed_point, dtype=float)
    node_pos = np.array([pts[segs[bp[0], 1]] for bp in basis_pairs])
    feed_idx = int(np.argmin(np.linalg.norm(node_pos - fp[None, :], axis=1)))

    V = np.zeros(Nb, dtype=complex)
    V[feed_idx] = 1.0
    coeffs = np.linalg.solve(Z, V)
    Iin = coeffs[feed_idx]
    Zin = (1.0 / Iin) if abs(Iin) > 0 else complex(np.inf)
    if ground_half:
        # Μονόπολο πάνω από άπειρο PEC = μισή εμπέδηση του αντίστοιχου διπόλου
        Zin = 0.5 * Zin
    return Wire3DResult(pts, segs, seg_mid, seg_vec, seg_len, basis_pairs,
                        coeffs, Zin, feed_idx, radius, ground_half=ground_half)


# ---- Έτοιμες 3D γεωμετρίες κεραιών ----------------------------------------

def v_dipole_3d(L=0.5, apex_deg=120.0, nseg=24, radius=0.002):
    """V-δίπολο / Inverted-V με γωνία κορυφής apex_deg (180° = ευθύ δίπολο)."""
    n_arm = max(4, nseg // 2)
    half_ang = np.radians(apex_deg / 2.0)
    t = np.linspace(0, L / 2.0, n_arm + 1)
    # Αριστερό σκέλος → κορυφή (0,0,0) → δεξί σκέλος (επίπεδο x–z)
    arm1 = np.column_stack([t[::-1] * np.cos(half_ang), np.zeros_like(t), -t[::-1] * np.sin(half_ang)])
    arm2 = np.column_stack([t[1:] * np.cos(half_ang), np.zeros(n_arm), t[1:] * np.sin(half_ang)])
    poly = np.vstack([arm1, arm2])
    return solve_wires_3d([poly], radius=radius, closed=False, feed_point=(0, 0, 0))


def monopole_ground_3d(H=0.25, nseg=24, radius=0.002):
    """Κατακόρυφο μονόπολο ύψους H πάνω από άπειρο PEC (επίλυση μέσω ειδώλου)."""
    n_tot = max(8, nseg + (nseg % 2))
    z = np.linspace(-H, H, n_tot + 1)
    poly = np.column_stack([np.zeros_like(z), np.zeros_like(z), z])
    return solve_wires_3d([poly], radius=radius, closed=False, feed_point=(0, 0, 0), ground_half=True)


def circular_loop_3d(circumference=1.0, nseg=32, radius=0.002):
    """Κυκλικός βρόχος περιμέτρου C (σε λ) στο επίπεδο x–y — ακριβής για μεγάλους βρόχους!"""
    R = circumference / (2 * np.pi)
    ang = np.linspace(0, 2 * np.pi, nseg, endpoint=False)
    poly = np.column_stack([R * np.cos(ang), R * np.sin(ang), np.zeros_like(ang)])
    return solve_wires_3d([poly], radius=radius, closed=True, feed_point=(R, 0, 0))


def folded_dipole_3d(L=0.475, spacing=0.02, nseg=20, radius=0.002):
    """Αναδιπλωμένο δίπολο μήκους L και απόστασης s (κλειστός ορθογώνιος βρόχος, Zin ≈ 4×)."""
    n_long = max(8, nseg + (nseg % 2))
    n_short = 2
    # Διαδρομή: (0,0,0) → (0,0,L/2) → (s,0,L/2) → (s,0,-L/2) → (0,0,-L/2) → (0,0,0)
    z_up = np.linspace(-L / 2, L / 2, n_long + 1)
    x_top = np.linspace(0, spacing, n_short + 1)[1:]
    z_dn = np.linspace(L / 2, -L / 2, n_long + 1)[1:]
    x_bot = np.linspace(spacing, 0, n_short + 1)[1:-1]
    pts = np.vstack([
        np.column_stack([np.zeros_like(z_up), np.zeros_like(z_up), z_up]),
        np.column_stack([x_top, np.zeros_like(x_top), np.full_like(x_top, L / 2)]),
        np.column_stack([np.full_like(z_dn, spacing), np.zeros_like(z_dn), z_dn]),
        np.column_stack([x_bot, np.zeros_like(x_bot), np.full_like(x_bot, -L / 2)]),
    ])
    return solve_wires_3d([pts], radius=radius, closed=True, feed_point=(0.0, 0.0, 0.0))
