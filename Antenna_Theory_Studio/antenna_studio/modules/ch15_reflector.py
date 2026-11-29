"""
Κεφ. 15 — Παραβολικός ανακλαστήρας: γεωμετρία ακτίνων, f/D, γωνία θ0,
αποδόσεις (spillover × taper = aperture) για τροφοδότη cosⁿθ', κέρδος.
"""

import numpy as np

from ..core.mpl_canvas import (MplCanvas, ModulePage, StyledNavToolbar, fslider, dspin, ispin)
from ..core import theme
from ..core import aperture as AP
from ..core.i18n import tr


class ReflectorAntenna(ModulePage):
    TITLE = ("Κεφ. 15 · Παραβολικός ανακλαστήρας", "Ch. 15 · Parabolic reflector")
    SUBTITLE = ("Στενός τροφοδότης ⇒ λίγο spillover αλλά άνισος φωτισμός (taper)· φαρδύς ⇒ το αντίθετο. "
                "Το γινόμενο έχει μέγιστο ~82% — το ίδιο για κάθε n, σε διαφορετικό f/D.",
                "Narrow feed ⇒ little spillover but uneven illumination (taper); wide feed ⇒ the opposite. "
                "The product peaks at ~82% — the same for every n, at a different f/D.")

    def build_controls(self, form):
        u = self.update_plot
        self.fD = fslider(form, "f/D:", 0.2, 1.2, 0.40, 3, "", u, 200)
        self.n = ispin(form, tr("Εκθέτης τροφοδότη n (cosⁿ):", "Feed exponent n (cosⁿ):"), 1, 20, 2, u)
        self.D = dspin(form, tr("Διάμετρος D:", "Diameter D:"), 0.1, 100, 1.2, 0.1, 2, " m", u)
        self.fr = dspin(form, tr("Συχνότητα:", "Frequency:"), 0.1, 100, 12.0, 0.5, 2, " GHz", u)
        self.readout = theme.readout_label()
        form.addRow(self.readout)
        self.add_theory(tr(
            "θ₀ = 2·tan⁻¹[1/(4 f/D)]. Συνήθης στόχος: φωτισμός ακμής ≈ −10 έως −12 dB "
            "(διάγραμμα τροφοδότη + απόσβεση διαδρομής). HPBW ≈ 70λ/D μοίρες.",
            "θ₀ = 2·tan⁻¹[1/(4 f/D)]. Common target: edge illumination ≈ −10 to −12 dB "
            "(feed pattern + space attenuation). HPBW ≈ 70λ/D degrees."))

    def build_canvas(self):
        self.canvas = MplCanvas(nrows=1, ncols=2, figsize=(10.5, 5))
        self.canvas_container.addWidget(StyledNavToolbar(self.canvas, self))
        self.canvas_container.addWidget(self.canvas)

    def update_plot(self):
        if not hasattr(self, "canvas"):
            return
        fD, n = self.fD.value(), self.n.value()
        th0 = AP.reflector_half_angle(fD)
        eff = AP.reflector_efficiencies(th0, n)
        edge, feed_db, space_db = AP.reflector_edge_taper_dB(th0, n)
        lam = 2.99792458e8 / (self.fr.value() * 1e9)
        D = self.D.value()
        G = AP.reflector_gain_dB(D, self.fr.value() * 1e9, eff["aperture"])

        axg, axe = self.canvas.axes
        axg.clear(); axe.clear()
        f = fD  # D = 1
        y = np.linspace(-0.5, 0.5, 300)
        x = y ** 2 / (4 * f)
        axg.plot(x, y, color=theme.TEXT, lw=2.5)
        # τροφοδότης cosⁿ
        tt = np.linspace(-np.pi / 2, np.pi / 2, 200)
        rr = 0.18 * np.cos(tt) ** n
        theme.fill(axg, f - rr * np.cos(tt), rr * np.sin(tt), color=theme.ACCENT2, alpha=0.35)
        axg.scatter([f], [0], color=theme.ACCENT2, zorder=5)
        for yy in np.linspace(-0.45, 0.45, 9):
            xx = yy ** 2 / (4 * f)
            axg.plot([f, xx], [0, yy], color=theme.ACCENT4, lw=0.8, alpha=0.8)
            axg.plot([xx, f + 0.35], [yy, yy], color=theme.ACCENT, lw=0.8, alpha=0.8)
        xe = 0.25 / (4 * f)
        axg.plot([f, xe], [0, 0.5], color=theme.ACCENT3, lw=1.5, ls="--")
        axg.text(f + 0.02, 0.05, f"θ₀={np.degrees(th0):.1f}°", color=theme.ACCENT3, fontsize=9)
        axg.set_aspect("equal")
        axg.set_xlim(-0.05, f + 0.4); axg.set_ylim(-0.6, 0.6)
        axg.set_title(tr("Γεωμετρία & ακτίνες (D = 1)", "Geometry & rays (D = 1)"), color=theme.TEXT, fontsize=10)
        axg.grid(color=theme.GRID, alpha=0.2)

        ths = np.radians(np.linspace(10, 140, 300))
        cols = [theme.ACCENT4, theme.ACCENT, theme.ACCENT2, theme.ACCENT3]
        for k, nn in enumerate((2, 4, 6, 8)):
            e = [AP.reflector_efficiencies(t, nn)["aperture"] for t in ths]
            axe.plot(np.degrees(ths), e, color=cols[k], lw=1.6 if nn != n else 2.6, label=f"n={nn}")
        if n not in (2, 4, 6, 8):
            e = [AP.reflector_efficiencies(t, n)["aperture"] for t in ths]
            axe.plot(np.degrees(ths), e, color=theme.TEXT, lw=2.6, label=f"n={n}")
        axe.scatter([np.degrees(th0)], [eff["aperture"]], color=theme.TEXT, zorder=6, s=50)
        axe.axvline(np.degrees(th0), color=theme.TEXT_DIM, lw=0.8)
        axe.set_ylim(0, 1); axe.set_xlabel("θ₀ (°)"); axe.set_ylabel("ε_ap")
        axe.set_title(tr("Απόδοση ανοίγματος vs θ₀", "Aperture efficiency vs θ₀"), color=theme.TEXT, fontsize=10)
        axe.grid(color=theme.GRID, alpha=0.3)
        theme.legend(axe, loc="upper right")
        self.canvas.refresh()

        self.readout.setText(
            f"<b>θ₀:</b> {np.degrees(th0):.2f}°<br>"
            f"<b>{tr('Φωτισμός ακμής', 'Edge illumination')}:</b> {edge:.1f} dB "
            f"({tr('τροφοδότης', 'feed')} {feed_db:.1f} + {tr('διαδρομή', 'path')} {space_db:.1f})<br>"
            f"<b>ε_spillover:</b> {100*eff['spillover']:.1f} % &nbsp; <b>ε_taper:</b> {100*eff['taper']:.1f} %<br>"
            f"<b>ε_ap:</b> {100*eff['aperture']:.1f} %<br>"
            f"<b>{tr('Κέρδος', 'Gain')}:</b> {G:.2f} dBi &nbsp; <b>HPBW≈</b> {70*lam/D:.2f}°")
