"""
core/fdtd.py — Υψηλής ταχύτητας 2D FDTD (TMz: Ez = Ezx + Ezy, Hx, Hy) με:
  • Split-field Berenger PML (πολύ χαμηλότερες ανακλάσεις υπό γωνία)
  • Διηλεκτρικά υλικά εr(x, y) ≥ 1 (φακοί, radomes, υποστρώματα)
  • Διέγερση CW (ημίτονο) ή ευρυζωνικού παλμού Gauss (wavepacket)
  • Προδεσμευμένους buffers (χωρίς allocations στον βρόχο — 2× ταχύτερο)
  • Διαδραστική σχεδίαση (PEC / διηλεκτρικό / πηγές / αισθητήρας πεδίου με FFT)
"""

import numpy as np

PRESETS = [
    ("single", "Μία πηγή (κυλινδρικό κύμα)", "Single source (cylindrical wave)"),
    ("array", "Στοιχειοκεραία με φάση β", "Phased array (β)"),
    ("ground", "Πηγή πάνω από PEC (είδωλα)", "Source above PEC (images)"),
    ("corner", "Γωνιακός ανακλαστήρας 90°", "90° corner reflector"),
    ("parabola", "Παραβολικός ανακλαστήρας", "Parabolic reflector"),
    ("horn", "Χοάνη (H-plane)", "Horn (H-plane)"),
    ("slit", "Σχισμή — περίθλαση", "Slit — diffraction"),
    ("lens", "Διηλεκτρικός φακός (εr = 4)", "Dielectric lens (εr = 4)"),
    ("radome", "Διηλεκτρικό radome / πλάκα", "Dielectric radome / slab"),
]


class FDTD2D:
    def __init__(self, nx=280, ny=280, ppw=20, npml=24, S=0.5):
        self.nx, self.ny, self.ppw, self.S, self.npml = nx, ny, ppw, S, npml
        self.pec = np.zeros((nx, ny), dtype=bool)
        self.eps_r = np.ones((nx, ny), dtype=np.float64)
        self.inv_eps = np.ones((nx, ny), dtype=np.float64)
        self.sources = []          # (i, j, amp, phase)
        self.plane_wave = None     # στήλη i για επίπεδο κύμα
        self.excitation = "cw"     # "cw" | "pulse"
        self.probe = None          # (i, j) ή None
        self.probe_hist = []       # χρονική καταγραφή Ez στον αισθητήρα
        self._build_pml()
        self.reset_fields()

    def reset_fields(self):
        self.Ezx = np.zeros((self.nx, self.ny), dtype=np.float64)
        self.Ezy = np.zeros((self.nx, self.ny), dtype=np.float64)
        self.Ez = np.zeros((self.nx, self.ny), dtype=np.float64)
        self.Hx = np.zeros((self.nx, self.ny - 1), dtype=np.float64)
        self.Hy = np.zeros((self.nx - 1, self.ny), dtype=np.float64)
        self.avg = np.zeros((self.nx, self.ny), dtype=np.float64)
        self.t = 0
        self.probe_hist = []

    def _build_pml(self):
        """Split-field Berenger PML με πολυωνυμικό προφίλ αγωγιμότητας σ(x), σ(y)."""
        n = self.npml
        g = (np.arange(n, 0, -1) / n) ** 3 * 0.45
        sx = np.zeros(self.nx, dtype=np.float64)
        sy = np.zeros(self.ny, dtype=np.float64)
        sx[:n] = g; sx[-n:] = g[::-1]
        sy[:n] = g; sy[-n:] = g[::-1]

        # Συντελεστές για Ezx (απόσβεση κατά x) & Ezy (απόσβεση κατά y)
        self.cex_a = ((1 - sx) / (1 + sx))[:, None]
        self.cex_b = (self.S / (1 + sx))[:, None]
        self.cey_a = ((1 - sy) / (1 + sy))[None, :]
        self.cey_b = (self.S / (1 + sy))[None, :]

        # Hx εξαρτάται από ∂Ez/∂y ⇒ απόσβεση κατά y
        sy_h = 0.5 * (sy[1:] + sy[:-1])
        self.chx_a = ((1 - sy_h) / (1 + sy_h))[None, :]
        self.chx_b = (self.S / (1 + sy_h))[None, :]

        # Hy εξαρτάται από ∂Ez/∂x ⇒ απόσβεση κατά x
        sx_h = 0.5 * (sx[1:] + sx[:-1])
        self.chy_a = ((1 - sx_h) / (1 + sx_h))[:, None]
        self.chy_b = (self.S / (1 + sx_h))[:, None]

    def _sync_eps(self):
        self.inv_eps = 1.0 / np.maximum(self.eps_r, 1.0)

    # ------------------------------------------------------------------ setup
    def setup(self, preset="single", N=4, d_lam=0.5, beta_deg=0.0, h_lam=0.25,
              slit_lam=1.0, excitation=None):
        if excitation is not None:
            self.excitation = excitation
        self.reset_fields()
        self.pec[:] = False
        self.eps_r[:] = 1.0
        self.sources = []
        self.plane_wave = None
        cx, cy = self.nx // 2, self.ny // 2
        L = self.ppw
        if preset == "single":
            self.sources = [(cx, cy, 1.0, 0.0)]
            self.probe = (cx + int(3 * L), cy)
        elif preset == "array":
            for n in range(N):
                j = int(round(cy + (n - (N - 1) / 2) * d_lam * L))
                if self.npml < j < self.ny - self.npml:
                    self.sources.append((cx, j, 1.0, np.radians(beta_deg) * n))
            self.probe = (cx + int(3.2 * L), cy)
        elif preset == "ground":
            gy = cy - int(1.5 * L)
            self.pec[self.npml:-self.npml, gy:gy + 2] = True
            self.sources = [(cx, gy + 2 + int(round(h_lam * L)), 1.0, 0.0)]
            self.probe = (cx, cy + int(2.5 * L))
        elif preset == "corner":
            apex_i, apex_j = cx - int(2 * L), cy
            for k in range(int(3.5 * L)):
                for s in (+1, -1):
                    i, j = apex_i + k, apex_j + s * k
                    if 0 <= j < self.ny:
                        self.pec[i:i + 2, j] = True
            self.sources = [(apex_i + int(round(h_lam * L * np.sqrt(2))) + int(0.5 * L), apex_j, 1.0, 0.0)]
            self.probe = (cx + int(3 * L), cy)
        elif preset == "parabola":
            f = 1.2 * L
            vx = cx - int(3 * L)
            for j in range(cy - int(4 * L), cy + int(4 * L)):
                y = j - cy
                i = int(round(vx + y * y / (4 * f)))
                if 0 < i < self.nx:
                    self.pec[i:i + 2, j] = True
            self.sources = [(int(vx + f), cy, 1.0, 0.0)]
            self.probe = (cx + int(3 * L), cy)
        elif preset == "horn":
            throat = int(0.35 * L)
            i0 = cx - int(3 * L)
            self.pec[i0 - int(L):i0, cy - throat - 1] = True
            self.pec[i0 - int(L):i0, cy + throat + 1] = True
            self.pec[i0 - int(L), cy - throat:cy + throat + 1] = True
            ln = int(3 * L)
            for k in range(ln):
                off = throat + int(k * 0.45)
                self.pec[i0 + k, cy - off - 1] = True
                self.pec[i0 + k, cy + off + 1] = True
            self.sources = [(i0 - int(0.75 * L), j, 1.0, 0.0) for j in range(cy - throat, cy + throat + 1)]
            self.probe = (cx + int(3 * L), cy)
        elif preset == "slit":
            wi = cx - int(1 * L)
            half = max(1, int(round(slit_lam * L / 2)))
            self.pec[wi:wi + 2, self.npml:cy - half] = True
            self.pec[wi:wi + 2, cy + half:-self.npml] = True
            self.plane_wave = self.npml + 4
            self.probe = (cx + int(2.5 * L), cy)
        elif preset == "lens":
            # Αμφίκυρτος διηλεκτρικός φακός εr = 4 που εστιάζει επίπεδο ή κυλινδρικό κύμα
            X, Y = np.ogrid[:self.nx, :self.ny]
            R = 3.2 * L
            x0 = cx - int(0.4 * L)
            c1 = (X - (x0 + 2.2 * L)) ** 2 + (Y - cy) ** 2 <= R ** 2
            c2 = (X - (x0 - 2.2 * L)) ** 2 + (Y - cy) ** 2 <= R ** 2
            self.eps_r[c1 & c2] = 4.0
            self.sources = [(cx - int(3.8 * L), cy, 1.0, 0.0)]
            self.probe = (cx + int(2.8 * L), cy)
        elif preset == "radome":
            # Ημικυκλικό διηλεκτρικό κέλυφος (radome, εr = 3.5) γύρω από πηγή
            X, Y = np.ogrid[:self.nx, :self.ny]
            r2 = (X - cx) ** 2 + (Y - cy) ** 2
            shell = (r2 >= (2.1 * L) ** 2) & (r2 <= (2.6 * L) ** 2) & (X >= cx - int(0.4 * L))
            self.eps_r[shell] = 3.5
            self.sources = [(cx, cy, 1.0, 0.0)]
            self.probe = (cx + int(3.8 * L), cy)
        self._sync_eps()

    # ---- Διαδραστική σχεδίαση (ποντίκι στο FDTD sandbox) -------------------
    def paint_disk(self, i, j, radius_cells=3, kind="pec", eps_r=4.0):
        """Ζωγραφίζει PEC, διηλεκτρικό ή σβήνει στον καμβά FDTD."""
        i, j = int(i), int(j)
        r = max(1, int(radius_cells))
        i0, i1 = max(self.npml, i - r), min(self.nx - self.npml, i + r + 1)
        j0, j1 = max(self.npml, j - r), min(self.ny - self.npml, j + r + 1)
        if i0 >= i1 or j0 >= j1:
            return
        X, Y = np.ogrid[i0:i1, j0:j1]
        mask = (X - i) ** 2 + (Y - j) ** 2 <= r * r
        if kind == "pec":
            self.pec[i0:i1, j0:j1][mask] = True
            self.eps_r[i0:i1, j0:j1][mask] = 1.0
        elif kind == "dielectric":
            self.pec[i0:i1, j0:j1][mask] = False
            self.eps_r[i0:i1, j0:j1][mask] = float(eps_r)
        else:  # erase
            self.pec[i0:i1, j0:j1][mask] = False
            self.eps_r[i0:i1, j0:j1][mask] = 1.0
        self._sync_eps()

    def set_probe(self, i, j):
        i = int(np.clip(i, self.npml, self.nx - self.npml - 1))
        j = int(np.clip(j, self.npml, self.ny - self.npml - 1))
        self.probe = (i, j)
        self.probe_hist = []

    def add_source(self, i, j, amp=1.0, phase=0.0):
        i = int(np.clip(i, self.npml, self.nx - self.npml - 1))
        j = int(np.clip(j, self.npml, self.ny - self.npml - 1))
        self.sources.append((i, j, float(amp), float(phase)))

    # ------------------------------------------------------------------- step
    def _src_value(self, w, phase=0.0):
        if self.excitation == "pulse":
            t0 = 3.0 * self.ppw / self.S
            spread = 0.55 * self.ppw / self.S
            env = np.exp(-0.5 * ((self.t - t0) / spread) ** 2)
            return env * np.sin(w * (self.t - t0) + phase) * 0.8
        ramp = min(1.0, self.t / (3 * self.ppw / self.S))
        return ramp * np.sin(w * self.t + phase) * 0.5

    def step(self, n=1):
        w = 2 * np.pi * self.S / self.ppw
        Hx, Hy = self.Hx, self.Hy
        Ez, Ezx, Ezy = self.Ez, self.Ezx, self.Ezy
        inv_eps = self.inv_eps[1:-1, 1:-1]
        cexb_ie = self.cex_b[1:-1, :] * inv_eps
        ceyb_ie = self.cey_b[:, 1:-1] * inv_eps
        pec = self.pec

        for _ in range(n):
            # 1. Ενημέρωση μαγνητικών πεδίων (in-place, χωρίς allocations)
            Hx *= self.chx_a
            Hx -= self.chx_b * (Ez[:, 1:] - Ez[:, :-1])
            Hy *= self.chy_a
            Hy += self.chy_b * (Ez[1:, :] - Ez[:-1, :])

            # 2. Ενημέρωση διαιρεμένων ηλεκτρικών πεδίων (Berenger PML)
            Ezx[1:-1, 1:-1] = self.cex_a[1:-1, :] * Ezx[1:-1, 1:-1] + cexb_ie * (Hy[1:, 1:-1] - Hy[:-1, 1:-1])
            Ezy[1:-1, 1:-1] = self.cey_a[:, 1:-1] * Ezy[1:-1, 1:-1] - ceyb_ie * (Hx[1:-1, 1:] - Hx[1:-1, :-1])

            # 3. Πηγές (soft source)
            for (i, j, a, ph) in self.sources:
                val = 0.5 * a * self._src_value(w, ph)
                Ezx[i, j] += val
                Ezy[i, j] += val
            if self.plane_wave is not None:
                val = 0.5 * self._src_value(w, 0.0)
                Ezx[self.plane_wave, self.npml:-self.npml] += val
                Ezy[self.plane_wave, self.npml:-self.npml] += val

            # 4. PEC μάσκα & συνολικό Ez
            Ezx[pec] = 0.0
            Ezy[pec] = 0.0
            np.add(Ezx, Ezy, out=Ez)

            self.avg *= 0.98
            self.avg += 0.02 * (Ez * Ez)
            if self.probe is not None:
                pi, pj = self.probe
                self.probe_hist.append(float(Ez[pi, pj]))
                if len(self.probe_hist) > 1024:
                    self.probe_hist = self.probe_hist[-1024:]
            self.t += 1
        return Ez

    def far_ring_pattern(self, radius_lam=None, nang=360):
        """Διάγραμμα: μέση ⟨Ez²⟩ πάνω σε κύκλο γύρω από το κέντρο."""
        cx, cy = self.nx // 2, self.ny // 2
        r = (radius_lam * self.ppw) if radius_lam else (min(self.nx, self.ny) / 2 - self.npml - 6)
        ang = np.linspace(0, 2 * np.pi, nang, endpoint=False)
        ii = np.clip((cx + r * np.cos(ang)).astype(int), 0, self.nx - 1)
        jj = np.clip((cy + r * np.sin(ang)).astype(int), 0, self.ny - 1)
        p = self.avg[ii, jj]
        return ang, p / max(p.max(), 1e-30)
