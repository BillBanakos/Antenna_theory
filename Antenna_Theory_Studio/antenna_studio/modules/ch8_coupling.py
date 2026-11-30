"""
Κεφ. 8 — Αμοιβαία σύζευξη: Z₂₁(d) δύο διπόλων (induced EMF) και εμπέδηση
σάρωσης (active impedance) ενός στοιχείου μέσα σε μεγάλη στοιχειοκεραία.
"""

import numpy as np

from ..core.mpl_canvas import (MplCanvas, ModulePage, StyledNavToolbar, ispin, fslider, check, dspin)
from ..core import theme
from ..core import arrays as AR
from ..core import formulas as F
from ..core import matching as MT
from ..core.i18n import tr


class MutualCoupling(ModulePage):
    TITLE = ("Κεφ. 8 · Αμοιβαία σύζευξη & εμπέδηση σάρωσης",
             "Ch. 8 · Mutual coupling & scan impedance")
    SUBTITLE = ("Σε στοιχειοκεραία η Zin κάθε στοιχείου εξαρτάται από τα ρεύματα όλων των άλλων: "
                "Z_act = Σ Z_mn·a_n/a_m — αλλάζει με τη γωνία σάρωσης!",
                "In an array each element's Zin depends on all other currents: "
                "Z_act = Σ Z_mn·a_n/a_m — it changes with scan angle!")

    def build_controls(self, form):
        u = self.update_plot
        self.N = ispin(form, tr("Στοιχεία N:", "Elements N:"), 2, 81, 31, u)
        self.d = fslider(form, tr("Απόσταση d:", "Spacing d:"), 0.2, 1.0, 0.5, 2, " λ", u, 80)
        self.gp = check(form, tr("Επίπεδο γείωσης πίσω (h)", "Ground plane behind (h)"), True, u)
        self.h = fslider(form, "h:", 0.05, 0.5, 0.25, 3, " λ", u, 90)
        self.Z0 = dspin(form, tr("Z₀ (προσαρμογή στο broadside):", "Z₀ (matched at broadside):"), 0, 300, 0, 5, 0, " Ω", u)
        self.readout = theme.readout_label()
        form.addRow(self.readout)
        self.add_theory(tr(
            "Z₀ = 0 ⇒ συζυγής προσαρμογή στο broadside. Όταν ένας grating lobe πλησιάζει τον ορίζοντα "
            "(sinθ₀ = λ/d − 1) η εμπέδηση σάρωσης αλλάζει απότομα — πρόδρομος της «τύφλωσης σάρωσης».",
            "Z₀ = 0 ⇒ conjugate match at broadside. When a grating lobe approaches the horizon "
            "(sinθ₀ = λ/d − 1) the scan impedance changes abruptly — a precursor of “scan blindness”."))

    def build_canvas(self):
        self.canvas = MplCanvas(nrows=1, ncols=2, figsize=(10.5, 5))
        self.canvas_container.addWidget(StyledNavToolbar(self.canvas, self))
        self.canvas_container.addWidget(self.canvas)

    def update_plot(self):
        if not hasattr(self, "canvas"):
            return
        N, d = self.N.value(), self.d.value()
        h = self.h.value() if self.gp.isChecked() else None
        ax1, ax2 = self.canvas.axes
        ax1.clear(); ax2.clear()
        ds = np.linspace(0.02, 3, 400)
        Z21 = np.array([F.mutual_impedance_side_by_side(x) for x in ds])
        ax1.plot(ds, Z21.real, color=theme.ACCENT, lw=2, label="R₂₁")
        ax1.plot(ds, Z21.imag, color=theme.ACCENT4, lw=2, label="X₂₁")
        ax1.axvline(d, color=theme.ACCENT2, lw=1)
        ax1.axhline(0, color=theme.GRID)
        ax1.set_xlabel("d / λ"); ax1.set_ylabel("Ω")
        ax1.set_title(tr("Z₂₁ δύο παράλληλων λ/2 διπόλων", "Z₂₁ of two parallel λ/2 dipoles"), color=theme.TEXT, fontsize=10)
        ax1.grid(color=theme.GRID, alpha=0.3); theme.legend(ax1, loc="upper right")

        scan = np.linspace(0, 89, 179)
        Zs = AR.scan_impedance_curve(N, d, scan, h)
        Zb = Zs[0]
        Z0 = self.Z0.value()
        G = (Zs - np.conj(Zb)) / (Zs + Zb) if Z0 == 0 else MT.gamma(Zs, Z0)
        ax2.plot(scan, Zs.real, color=theme.ACCENT, lw=2, label="R_scan")
        ax2.plot(scan, Zs.imag, color=theme.ACCENT4, lw=2, label="X_scan")
        ax2.set_xlabel(tr("γωνία σάρωσης από broadside (°)", "scan angle from broadside (°)"))
        ax2.set_ylabel("Ω")
        if getattr(self, "_ax3", None) is not None:
            try:
                self._ax3.remove()
            except Exception:
                pass
            self._ax3 = None
        self._ax3 = ax2.twinx()
        self._ax3.plot(scan, 1 - np.abs(G) ** 2, color=theme.ACCENT2, lw=1.6, ls="--")
        self._ax3.set_ylim(0, 1.05); self._ax3.set_ylabel(tr("1−|Γ|² (μεταφερόμενη ισχύς)", "1−|Γ|² (power delivered)"),
                                                          color=theme.ACCENT2)
        self._ax3.tick_params(colors=theme.ACCENT2, labelsize=8)
        sg = np.degrees(np.arcsin(min(1, max(-1, 1 / d - 1)))) if 1 / d - 1 < 1 else None
        if sg is not None:
            ax2.axvline(sg, color=theme.DANGER, ls=":", lw=1.2)
        ax2.set_title(tr("Εμπέδηση σάρωσης κεντρικού στοιχείου", "Scan impedance of centre element"),
                      color=theme.TEXT, fontsize=10)
        ax2.grid(color=theme.GRID, alpha=0.3); theme.legend(ax2, loc="upper left")
        self.canvas.refresh()

        Zself = F.mutual_impedance_side_by_side(1e-5)
        Zd = F.mutual_impedance_side_by_side(d)
        self.readout.setText(
            f"<b>Z₁₁:</b> {Zself.real:.1f} + j{Zself.imag:.1f} Ω<br>"
            f"<b>Z₂₁(d):</b> {Zd.real:.1f} {'+' if Zd.imag >= 0 else '−'} j{abs(Zd.imag):.1f} Ω<br>"
            f"<b>Z_scan(0°):</b> {Zb.real:.1f} {'+' if Zb.imag >= 0 else '−'} j{abs(Zb.imag):.1f} Ω<br>"
            f"<b>Z_scan(45°):</b> {Zs[90].real:.1f} {'+' if Zs[90].imag >= 0 else '−'} j{abs(Zs[90].imag):.1f} Ω<br>"
            + (f"<b>{tr('Grating lobe στον ορίζοντα', 'Grating lobe at horizon')}:</b> {sg:.1f}°" if sg is not None else ""))
