"""
core/fdtd.py — 2D FDTD (TMz: Ez, Hx, Hy) για ζωντανή οπτικοποίηση διάδοσης.

Κανονικοποιημένες μονάδες: λ = PPW κελιά, αριθμός Courant S = c·dt/dx = 0.5.
Απορροφητικά όρια: βαθμωτό στρώμα απωλειών με ταιριασμένη μαγνητική αγωγιμότητα
(σ*/μ = σ/ε) — μικρή ανάκλαση για ορατή απεικόνιση. PEC αντικείμενα μέσω μάσκας.

Προεπιλογές (presets): ένα στοιχείο, στοιχειοκεραία με προοδευτική φάση,
πηγή πάνω από επίπεδο γείωσης, γωνιακός ανακλαστήρας, παραβολικός ανακλαστήρας,
χοάνη, σχισμή (περίθλαση).

Σημ.: σε 2D TMz ένα σύρμα κατά z είναι σημείο (άπειρο μήκος) — δεν συντονίζεται,
γι' αυτό το Yagi αναλύεται με MoM (core/mom.py) και όχι εδώ.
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
]


class FDTD2D:
    def __init__(self, nx=280, ny=280, ppw=20, npml=24, S=0.5):
        self.nx, self.ny, self.ppw, self.S, self.npml = nx, ny, ppw, S, npml
        self.reset_fields()
        self.pec = np.zeros((nx, ny), dtype=bool)
        self.sources = []          # (i, j, amp, phase)
        self.plane_wave = None     # στήλη i για επίπεδο κύμα
        self._build_loss()

    def reset_fields(self):
        self.Ez = np.zeros((self.nx, self.ny))
        self.Hx = np.zeros((self.nx, self.ny - 1))
        self.Hy = np.zeros((self.nx - 1, self.ny))
        self.avg = np.zeros((self.nx, self.ny))
        self.t = 0

    def _build_loss(self):
        n = self.npml
        prof_x = np.zeros(self.nx)
        prof_y = np.zeros(self.ny)
        g = (np.arange(n, 0, -1) / n) ** 3
        prof_x[:n] = g; prof_x[-n:] = g[::-1]
        prof_y[:n] = g; prof_y[-n:] = g[::-1]
        sig = np.maximum(prof_x[:, None], prof_y[None, :]) * 0.35   # σ·dt/ε (αδιάστατο)
        self.ce_a = (1 - sig) / (1 + sig)
        self.ce_b = self.S / (1 + sig)
        sx = 0.5 * (sig[:, 1:] + sig[:, :-1])
        sy = 0.5 * (sig[1:, :] + sig[:-1, :])
        self.chx_a = (1 - sx) / (1 + sx); self.chx_b = self.S / (1 + sx)
        self.chy_a = (1 - sy) / (1 + sy); self.chy_b = self.S / (1 + sy)

    # ------------------------------------------------------------------ setup
    def setup(self, preset="single", N=4, d_lam=0.5, beta_deg=0.0, h_lam=0.25, slit_lam=1.0):
        self.reset_fields()
        self.pec[:] = False
        self.sources = []
        self.plane_wave = None
        cx, cy = self.nx // 2, self.ny // 2
        L = self.ppw
        if preset == "single":
            self.sources = [(cx, cy, 1.0, 0.0)]
        elif preset == "array":
            for n in range(N):
                j = int(round(cy + (n - (N - 1) / 2) * d_lam * L))
                self.sources.append((cx, j, 1.0, np.radians(beta_deg) * n))
        elif preset == "ground":
            gy = cy - int(1.5 * L)
            self.pec[self.npml:-self.npml, gy:gy + 2] = True
            self.sources = [(cx, gy + 2 + int(round(h_lam * L)), 1.0, 0.0)]
        elif preset == "corner":
            apex_i, apex_j = cx - int(2 * L), cy
            for k in range(int(3.5 * L)):
                for s in (+1, -1):
                    i, j = apex_i + k, apex_j + s * k
                    if 0 <= j < self.ny:
                        self.pec[i:i + 2, j] = True
            self.sources = [(apex_i + int(round(h_lam * L * np.sqrt(2))) + int(0.5 * L), apex_j, 1.0, 0.0)]
        elif preset == "parabola":
            f = 1.2 * L
            vx = cx - int(3 * L)
            for j in range(cy - int(4 * L), cy + int(4 * L)):
                y = j - cy
                i = int(round(vx + y * y / (4 * f)))
                if 0 < i < self.nx:
                    self.pec[i:i + 2, j] = True
            self.sources = [(int(vx + f), cy, 1.0, 0.0)]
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
        elif preset == "slit":
            wi = cx - int(1 * L)
            half = max(1, int(round(slit_lam * L / 2)))
            self.pec[wi:wi + 2, self.npml:cy - half] = True
            self.pec[wi:wi + 2, cy + half:-self.npml] = True
            self.plane_wave = self.npml + 4

    # ------------------------------------------------------------------- step
    def step(self, n=1):
        w = 2 * np.pi * self.S / self.ppw       # ω·dt με dx=1, c=1
        for _ in range(n):
            self.Hx = self.chx_a * self.Hx - self.chx_b * (self.Ez[:, 1:] - self.Ez[:, :-1])
            self.Hy = self.chy_a * self.Hy + self.chy_b * (self.Ez[1:, :] - self.Ez[:-1, :])
            curl = np.zeros_like(self.Ez)
            curl[1:-1, 1:-1] = ((self.Hy[1:, 1:-1] - self.Hy[:-1, 1:-1])
                                - (self.Hx[1:-1, 1:] - self.Hx[1:-1, :-1]))
            self.Ez = self.ce_a * self.Ez + self.ce_b * curl
            ramp = min(1.0, self.t / (3 * self.ppw / self.S))
            for (i, j, a, ph) in self.sources:
                self.Ez[i, j] += ramp * a * np.sin(w * self.t + ph) * 0.5
            if self.plane_wave is not None:
                self.Ez[self.plane_wave, self.npml:-self.npml] += ramp * np.sin(w * self.t) * 0.5
            self.Ez[self.pec] = 0.0
            self.avg = 0.98 * self.avg + 0.02 * self.Ez ** 2
            self.t += 1
        return self.Ez

    def far_ring_pattern(self, radius_lam=None, nang=360):
        """Κατά προσέγγιση διάγραμμα: μέση ⟨Ez²⟩ πάνω σε κύκλο γύρω από το κέντρο."""
        cx, cy = self.nx // 2, self.ny // 2
        r = (radius_lam * self.ppw) if radius_lam else (min(self.nx, self.ny) / 2 - self.npml - 6)
        ang = np.linspace(0, 2 * np.pi, nang, endpoint=False)
        ii = np.clip((cx + r * np.cos(ang)).astype(int), 0, self.nx - 1)
        jj = np.clip((cy + r * np.sin(ang)).astype(int), 0, self.ny - 1)
        p = self.avg[ii, jj]
        return ang, p / max(p.max(), 1e-30)
