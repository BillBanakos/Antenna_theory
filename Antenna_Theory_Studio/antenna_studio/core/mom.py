"""
core/mom.py — Μέθοδος Ροπών (MoM) για λεπτά σύρματα.

Παράλληλα z-προσανατολισμένα σύρματα κεντραρισμένα στο z=0 (δίπολα, Yagi–Uda).
Galerkin με τμηματικά-ημιτονοειδείς (PWS) συναρτήσεις βάσης/δοκιμής
(μέθοδος Richmond, όπως στον NEC). Το πεδίο κάθε PWS βάσης δίνεται ΑΚΡΙΒΩΣ
(Balanis §8.2, πεδίο ημιτονοειδούς ρεύματος):

  E_z = −jη/(4π sin kΔ) [ e^{−jkR₁}/R₁ + e^{−jkR₂}/R₂ − 2cos(kΔ) e^{−jkR₀}/R₀ ]

και  Z_mn = −∫ f_m(z) E_z^{(n)}(ρ, z) dz  (ρ = a στο ίδιο σύρμα, d αλλιώς).
Τροφοδοσία delta-gap 1 V στη βάση του κέντρου του οδηγούμενου σύρματος.
Όλα τα μήκη σε μήκη κύματος (λ = 1).
"""

import numpy as np

ETA0 = 119.9169832 * np.pi
K0 = 2 * np.pi                      # k για λ = 1
_GX, _GW = np.polynomial.legendre.leggauss(24)
_trapz = getattr(np, "trapezoid", None) or getattr(np, "trapz")


class WireResult:
    """Αποτέλεσμα επίλυσης: ρεύματα, εμπέδηση, διαγράμματα."""

    def __init__(self, wires, nodes, coeffs, delta, Zin, feed_wire, radius):
        self.wires = wires          # λίστα dict(L, x, V)
        self.nodes = nodes          # λίστα θέσεων εσωτερικών κόμβων (κέντρα βάσεων)
        self.coeffs = coeffs        # λίστα μιγαδικών ρευμάτων κόμβων [A] για V=1 V
        self.delta = delta          # λίστα μηκών τμημάτων Δ
        self.Zin = Zin
        self.feed_wire = feed_wire
        self.radius = radius
        # δειγματοληψία ρεύματος σε πυκνό πλέγμα (για διαγράμματα/γραφήματα)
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
    """Πίνακας Galerkin PWS. Επιστρέφει (Z, nb, nodes, delta)."""
    nseg = max(4, int(nseg) + (int(nseg) % 2))
    # όριο λεπτού σύρματος: Δ ≥ 4a (ο ελαττωμένος πυρήνας καταρρέει για Δ ~ a)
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
            ZT, WT = tests[i]                                              # (nb, P)
            E = _ez_pws(ZT[:, :, None], rho, nodes[j][None, None, :], delta[j])
            Z[i * nb:(i + 1) * nb, j * nb:(j + 1) * nb] = -np.einsum("mp,mpn->mn", WT, E)
    return Z, nb, nodes, delta


def solve_wires(wires, radius=0.005, nseg=40):
    """Λύνει σύστημα παράλληλων συρμάτων (Galerkin PWS).

    wires : λίστα dict(L=μήκος/λ, x=θέση/λ, V=τάση τροφοδοσίας (0 = παρασιτικό))
    radius: ακτίνα σύρματος a/λ
    nseg  : τμήματα ανά σύρμα (άρτιος, ώστε να υπάρχει κόμβος στο κέντρο)
    """
    Z, nb, nodes, delta = build_matrix(wires, radius, nseg)
    nw = len(wires)
    V = np.zeros(nw * nb, dtype=complex)
    for i, wi in enumerate(wires):
        V[i * nb + nb // 2] = wi.get("V", 0.0)
    c = np.linalg.solve(Z, V)
    coeffs = [c[j * nb:(j + 1) * nb] for j in range(nw)]
    feed = next((k for k, w in enumerate(wires) if w.get("V", 0) != 0), 0)
    Iin = coeffs[feed][nb // 2]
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
    """Κέρδος (dBi), λόγος εμπρός/πίσω (dB), Zin, HPBW E/H επιπέδου."""
    D, th, ph = res.max_directivity(n)
    U_f = res.intensity(np.pi / 2, 0.0)
    U_b = res.intensity(np.pi / 2, np.pi)
    fb = 10 * np.log10(max(U_f, 1e-30) / max(U_b, 1e-30))
    eff = res.radiated_power(n) / max(res.input_power(), 1e-30)
    return dict(D=D, D_dBi=10 * np.log10(D), FB_dB=fb, Zin=res.Zin,
                theta_max=np.degrees(th), phi_max=np.degrees(ph), power_balance=eff)
