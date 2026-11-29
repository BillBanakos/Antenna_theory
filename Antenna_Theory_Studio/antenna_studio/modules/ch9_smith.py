"""
Κεφ. 9 / Pozar κεφ. 5 — Smith chart και προσαρμογή: L-δίκτυο, stub, λ/4,
με τροχιά βημάτων πάνω στον χάρτη και εύρος ζώνης προσαρμογής vs συχνότητα.
"""

import numpy as np

from ..core.mpl_canvas import (MplCanvas, ModulePage, StyledNavToolbar, dspin, combo)
from ..core import theme
from ..core import matching as M
from ..core.i18n import tr


class SmithMatching(ModulePage):
    TITLE = ("Κεφ. 9 · Smith chart & προσαρμογή εμπέδησης",
             "Ch. 9 · Smith chart & impedance matching")
    SUBTITLE = ("Κάθε στοιχείο προσαρμογής είναι μια κίνηση στον χάρτη: σειριακό X → κύκλος σταθερού r, "
                "παράλληλο B → κύκλος σταθερού g, γραμμή → περιστροφή γύρω από το κέντρο.",
                "Every matching element is a move on the chart: series X → constant-r circle, "
                "shunt B → constant-g circle, line → rotation about the centre.")

    LOADS = [("Σταθερή Z = R + jX", "Fixed Z = R + jX"),
             ("Σειριακό RLC (δίπολο)", "Series RLC (dipole-like)"),
             ("Παράλληλο RLC (patch)", "Parallel RLC (patch-like)"),
             ("Δίπολο λ/2 (induced EMF)", "λ/2 dipole (induced EMF)")]
    NETS = [("L-δίκτυο — λύση 1", "L-network — solution 1"),
            ("L-δίκτυο — λύση 2", "L-network — solution 2"),
            ("Stub βραχυκυκλ. — λύση 1", "Shorted stub — solution 1"),
            ("Stub βραχυκυκλ. — λύση 2", "Shorted stub — solution 2"),
            ("Stub ανοιχτό — λύση 1", "Open stub — solution 1"),
            ("Stub ανοιχτό — λύση 2", "Open stub — solution 2"),
            ("Μετασχηματιστής λ/4", "Quarter-wave transformer")]

    def build_controls(self, form):
        u = self.update_plot
        self.Z0 = dspin(form, "Z₀:", 10, 300, 50, 5, 1, " Ω", u)
        self.f0 = dspin(form, tr("Συχνότητα f₀:", "Frequency f₀:"), 1, 100000, 2450, 10, 1, " MHz", u)
        self.load = combo(form, tr("Φορτίο:", "Load:"), [tr(*x) for x in self.LOADS], u)
        self.R = dspin(form, "R:", 0.1, 5000, 20, 1, 1, " Ω", u)
        self.X = dspin(form, "X:", -5000, 5000, 30, 1, 1, " Ω", u)
        self.Q = dspin(form, tr("Q φορτίου (RLC):", "Load Q (RLC):"), 0.5, 200, 10, 1, 1, "", u)
        self.net = combo(form, tr("Δίκτυο:", "Network:"), [tr(*x) for x in self.NETS], u)
        self.readout = theme.readout_label()
        form.addRow(self.readout)
        self.add_theory(tr(
            "• L-δίκτυο: 2 στοιχεία, πάντα 2 λύσεις (αν R≠Z₀).<br>"
            "• Stub: απόσταση d ώστε g=1, μετά ακύρωση του jb με stub.<br>"
            "• Q φορτίου ↑ ⇒ εύρος ζώνης προσαρμογής ↓ (όριο Bode–Fano).",
            "• L-network: 2 elements, always 2 solutions (if R≠Z₀).<br>"
            "• Stub: distance d so that g=1, then cancel jb with the stub.<br>"
            "• Higher load Q ⇒ narrower matched bandwidth (Bode–Fano limit)."))

    def build_canvas(self):
        self.canvas = MplCanvas(nrows=1, ncols=2, figsize=(10.5, 5.2))
        self.canvas_container.addWidget(StyledNavToolbar(self.canvas, self))
        self.canvas_container.addWidget(self.canvas)

    def _load_fn(self):
        R, X, Q, f0 = self.R.value(), self.X.value(), self.Q.value(), self.f0.value() * 1e6
        k = self.load.currentIndex()
        if k == 0:
            return lambda f: complex(R, X)
        if k == 1:
            return lambda f: complex(M.series_rlc(f, R, f0 * 1.03, Q))
        if k == 2:
            return lambda f: complex(M.parallel_rlc(f, R, f0 * 0.98, Q))
        return lambda f: complex(M.dipole_vs_freq(f, f0, 0.5, 1e-3))

    def update_plot(self):
        if not hasattr(self, "canvas"):
            return
        Z0 = self.Z0.value(); f0 = self.f0.value() * 1e6
        zl = self._load_fn()
        ZL = zl(f0)
        nidx = self.net.currentIndex()
        g = lambda Z: M.gamma(Z, Z0)
        t = np.linspace(0, 1, 120)
        paths, info = [], ""
        sweep_fn = None
        if nidx in (0, 1):
            sols = M.l_network(ZL, Z0)
            s = sols[min(nidx, len(sols) - 1)]
            if s["topology"] == "shunt-first":
                p1 = 1 / (1 / ZL + 1j * t * s["B"]); Z1 = p1[-1]
                p2 = Z1 + 1j * t * s["X"]
            else:
                p1 = ZL + 1j * t * s["X"]; Z1 = p1[-1]
                p2 = 1 / (1 / Z1 + 1j * t * s["B"])
            paths = [(p1, theme.ACCENT2), (p2, theme.ACCENT4)]
            lv = M.lumped_values(s["X"], s["B"], f0)
            info = (f"<b>{tr('Τοπολογία', 'Topology')}:</b> {s['topology']}<br>"
                    f"<b>{tr('Σειριακό', 'Series')}:</b> X={s['X']:.2f} Ω → {lv['series'][0]} = {self._eng(lv['series'])}<br>"
                    f"<b>{tr('Παράλληλο', 'Shunt')}:</b> B={s['B']*1e3:.3f} mS → {lv['shunt'][0]} = {self._eng(lv['shunt'])}")
            sweep_fn = lambda fr: M.l_network_sweep(zl, s, f0, fr, Z0)
        elif nidx in (2, 3, 4, 5):
            stub = "short" if nidx in (2, 3) else "open"
            s = M.single_stub_shunt(ZL, Z0, stub)[(nidx - 2) % 2]
            p1 = np.array([M.zin_line(ZL, Z0, 2 * np.pi * s["d"] * x) for x in t]); Zd = p1[-1]
            Bs = -(1 / Zd).imag
            p2 = 1 / (1 / Zd + 1j * t * Bs)
            paths = [(p1, theme.ACCENT2), (p2, theme.ACCENT4)]
            info = (f"<b>d:</b> {s['d']:.4f} λ &nbsp; <b>l ({stub}):</b> {s['l']:.4f} λ")
            sweep_fn = lambda fr: M.stub_sweep(zl, s, f0, fr, Z0, stub)
        else:
            s = M.quarter_wave(ZL, Z0)
            p1 = np.array([M.zin_line(ZL, Z0, 2 * np.pi * s["d"] * x) for x in t]); Zd = p1[-1]
            p2 = np.array([M.zin_line(Zd, s["Z1"], 2 * np.pi * 0.25 * x) for x in t])
            paths = [(p1, theme.ACCENT2), (p2, theme.ACCENT4)]
            info = (f"<b>d:</b> {s['d']:.4f} λ → R={s['Rd']:.1f} Ω<br>"
                    f"<b>Z₁ = √(Z₀R):</b> {s['Z1']:.2f} Ω")
            sweep_fn = lambda fr: M.quarter_wave_sweep(zl, s, f0, fr, Z0)

        axs, axf = self.canvas.axes
        axs.clear(); axf.clear()
        M.smith_grid(axs, color=theme.GRID, text_color=theme.TEXT_DIM)
        fr = np.linspace(0.7 * f0, 1.3 * f0, 401)
        GL = np.array([g(zl(x)) for x in fr])
        axs.plot(GL.real, GL.imag, color=theme.TEXT_DIM, lw=0.8, alpha=0.6)
        for p, c in paths:
            G = g(p)
            axs.plot(G.real, G.imag, color=c, lw=2.4)
        G0 = g(ZL)
        axs.scatter([G0.real], [G0.imag], s=60, color=theme.ACCENT3, zorder=5, label="Z_L")
        axs.scatter([0], [0], s=40, color=theme.ACCENT, zorder=5, label=tr("προσαρμογή", "matched"))
        theme.legend(axs, loc="lower left")
        axs.set_title("Smith chart", color=theme.TEXT, fontsize=10)

        Gm = sweep_fn(fr)
        axf.plot(fr / 1e6, 20 * np.log10(np.abs(GL) + 1e-9), color=theme.TEXT_DIM, lw=1.3,
                 label=tr("χωρίς προσαρμογή", "unmatched"))
        axf.plot(fr / 1e6, 20 * np.log10(np.abs(Gm) + 1e-9), color=theme.ACCENT, lw=2,
                 label=tr("με προσαρμογή", "matched"))
        axf.axhline(-10, color=theme.ACCENT2, ls="--", lw=1)
        axf.set_ylim(-40, 1)
        axf.set_xlabel("f (MHz)"); axf.set_ylabel("|Γ| (dB)")
        axf.set_title(tr("Εύρος ζώνης προσαρμογής", "Matched bandwidth"), color=theme.TEXT, fontsize=10)
        axf.grid(color=theme.GRID, alpha=0.3)
        theme.legend(axf, loc="lower left")
        self.canvas.refresh()

        bw, lo, hi = M.bandwidth(fr, Gm, -10)
        self.readout.setText(
            f"<b>Z_L(f₀):</b> {ZL.real:.2f} {'+' if ZL.imag >= 0 else '−'} j{abs(ZL.imag):.2f} Ω<br>"
            f"<b>|Γ_L|:</b> {abs(G0):.3f} &nbsp; <b>VSWR:</b> {float(M.vswr(G0)):.2f}<br>" + info +
            f"<br><b>BW (|Γ|<−10 dB):</b> {100*bw:.2f} %")

    @staticmethod
    def _eng(v):
        kind, val = v
        if kind == "L":
            return f"{val*1e9:.3f} nH"
        if kind == "C":
            return f"{val*1e12:.3f} pF"
        return "—"
