"""
Κεφ. 13 — Πυραμιδική χοάνη: ανάλυση (D_E, D_H, D_p μέσω ολοκληρωμάτων Fresnel,
σφάλμα φάσης s,t) και σχεδίαση βέλτιστου κέρδους (εξίσωση χ, Balanis §13.4.3).
"""

import numpy as np

from ..core.mpl_canvas import (MplCanvas, ModulePage, StyledNavToolbar, dspin, combo, button)
from ..core import theme
from ..core import aperture as AP
from ..core.i18n import tr

C0 = 2.99792458e8


class HornDesigner(ModulePage):
    TITLE = ("Κεφ. 13 · Πυραμιδική χοάνη — ανάλυση & βέλτιστη σχεδίαση",
             "Ch. 13 · Pyramidal horn — analysis & optimum design")
    SUBTITLE = ("Μεγαλύτερο στόμιο ⇒ περισσότερο κέρδος, αλλά και μεγαλύτερο σφάλμα φάσης· "
                "για δεδομένο μήκος υπάρχει βέλτιστο άνοιγμα (κορυφή των καμπυλών).",
                "Larger mouth ⇒ more gain but also larger phase error; for a given length there is "
                "an optimum aperture (peak of the curves).")

    def build_controls(self, form):
        u = self.update_plot
        self.f = dspin(form, tr("Συχνότητα:", "Frequency:"), 0.5, 300, 11.0, 0.5, 2, " GHz", u)
        self.a = dspin(form, tr("Κυματοδηγός a:", "Waveguide a:"), 1, 300, 22.86, 0.1, 2, " mm", u)
        self.b = dspin(form, tr("Κυματοδηγός b:", "Waveguide b:"), 1, 300, 10.16, 0.1, 2, " mm", u)
        self.a1 = dspin(form, tr("Στόμιο a₁:", "Aperture a₁:"), 1, 5000, 163.7, 1, 1, " mm", u)
        self.b1 = dspin(form, tr("Στόμιο b₁:", "Aperture b₁:"), 1, 5000, 128.6, 1, 1, " mm", u)
        self.r1 = dspin(form, tr("ρ₁ (E-επίπεδο):", "ρ₁ (E-plane):"), 1, 20000, 296.3, 1, 1, " mm", u)
        self.r2 = dspin(form, tr("ρ₂ (H-επίπεδο):", "ρ₂ (H-plane):"), 1, 20000, 317.2, 1, 1, " mm", u)
        self.G0 = dspin(form, tr("Στόχος κέρδους G₀:", "Target gain G₀:"), 10, 35, 22.6, 0.1, 1, " dB")
        button(form, tr("Σχεδίαση βέλτιστης χοάνης για G₀", "Design optimum horn for G₀"), self._design)
        self.readout = theme.readout_label()
        form.addRow(self.readout)
        self.add_theory(tr(
            "Βέλτιστο E-επίπεδο: b₁ ≈ √(2λρ₁) (s = 1/4)· H-επίπεδο: a₁ ≈ √(3λρ₂) (t = 3/8). "
            "Απόδοση ανοίγματος βέλτιστης χοάνης ≈ 51%. Για φυσική υλοποίηση p_e = p_h.",
            "Optimum E-plane: b₁ ≈ √(2λρ₁) (s = 1/4); H-plane: a₁ ≈ √(3λρ₂) (t = 3/8). "
            "Aperture efficiency of the optimum horn ≈ 51%. Realizability requires p_e = p_h."))

    def build_canvas(self):
        self.canvas = MplCanvas(nrows=1, ncols=3, figsize=(11, 4.8))
        self.canvas_container.addWidget(StyledNavToolbar(self.canvas, self))
        self.canvas_container.addWidget(self.canvas)

    def _lam_mm(self):
        return C0 / (self.f.value() * 1e9) * 1000

    def _design(self):
        lam = self._lam_mm()
        try:
            r = AP.optimum_horn_design(self.G0.value(), self.a.value() / lam, self.b.value() / lam)
        except ValueError:
            self.readout.setText(tr("Δεν βρέθηκε λύση για αυτά τα δεδομένα.", "No solution for these inputs."))
            return
        for w, v in ((self.a1, r["a1"]), (self.b1, r["b1"]), (self.r1, r["rho1"]), (self.r2, r["rho2"])):
            w.blockSignals(True); w.setValue(v * lam); w.blockSignals(False)
        self._last_design = r
        self.update_plot()

    def update_plot(self):
        if not hasattr(self, "canvas"):
            return
        lam = self._lam_mm()
        a, b = self.a.value() / lam, self.b.value() / lam
        a1, b1 = self.a1.value() / lam, self.b1.value() / lam
        r1, r2 = self.r1.value() / lam, self.r2.value() / lam
        DE = AP.directivity_E_sectoral(a, b1, r1)
        DH = AP.directivity_H_sectoral(b, a1, r2)
        Dp = AP.directivity_pyramidal(a, b, a1, b1, r1, r2)
        s, t = AP.horn_phase_error_params(a1, b1, r1, r2)
        eff = Dp / (4 * np.pi * a1 * b1)
        rho_e = np.hypot(r1, b1 / 2); rho_h = np.hypot(r2, a1 / 2)
        pe = (b1 - b) * np.sqrt(max((rho_e / b1) ** 2 - 0.25, 0))
        ph = (a1 - a) * np.sqrt(max((rho_h / a1) ** 2 - 0.25, 0))

        axE, axH, axp = self.canvas.axes
        for ax in (axE, axH, axp):
            ax.clear()
        # καμπύλες σχεδίασης όπως στο Balanis: (λ/a)D_E vs b₁ και (λ/b)D_H vs a₁
        bb = np.linspace(0.5, max(12, 2 * b1), 300)
        for rr, c in ((r1 / 2, theme.TEXT_DIM), (r1, theme.ACCENT), (2 * r1, theme.ACCENT4)):
            axE.plot(bb, [AP.directivity_E_sectoral(a, x, rr) / a for x in bb], color=c, lw=1.6,
                     label=f"ρ₁={rr:.1f}λ")
        axE.axvline(b1, color=theme.ACCENT3, lw=1); axE.axvline(np.sqrt(2 * r1), color=theme.ACCENT2, ls="--", lw=1)
        axE.set_xlabel("b₁ / λ"); axE.set_ylabel("(λ/a)·D_E")
        axE.set_title(tr("E-τομέας: βέλτιστο b₁=√(2λρ₁)", "E-sector: optimum b₁=√(2λρ₁)"), color=theme.TEXT, fontsize=10)
        theme.legend(axE, loc="upper right"); axE.grid(color=theme.GRID, alpha=0.3)

        aa = np.linspace(0.5, max(15, 2 * a1), 300)
        for rr, c in ((r2 / 2, theme.TEXT_DIM), (r2, theme.ACCENT), (2 * r2, theme.ACCENT4)):
            axH.plot(aa, [AP.directivity_H_sectoral(b, x, rr) / b for x in aa], color=c, lw=1.6,
                     label=f"ρ₂={rr:.1f}λ")
        axH.axvline(a1, color=theme.ACCENT3, lw=1); axH.axvline(np.sqrt(3 * r2), color=theme.ACCENT2, ls="--", lw=1)
        axH.set_xlabel("a₁ / λ"); axH.set_ylabel("(λ/b)·D_H")
        axH.set_title(tr("H-τομέας: βέλτιστο a₁=√(3λρ₂)", "H-sector: optimum a₁=√(3λρ₂)"), color=theme.TEXT, fontsize=10)
        theme.legend(axH, loc="upper right"); axH.grid(color=theme.GRID, alpha=0.3)

        th = np.linspace(-np.pi / 2, np.pi / 2, 721)
        Ee = AP.aperture_phase_error_pattern(th, b1, r1, "uniform") * (1 + np.cos(th)) / 2
        Eh = AP.aperture_phase_error_pattern(th, a1, r2, "TE10") * (1 + np.cos(th)) / 2
        E0 = AP.aperture_phase_error_pattern(th, b1, np.inf, "uniform") * (1 + np.cos(th)) / 2
        for Fv, c, lab, ls in ((Ee, theme.ACCENT, "E", "-"), (Eh, theme.ACCENT2, "H", "-"),
                               (E0, theme.TEXT_DIM, tr("E χωρίς σφάλμα φάσης", "E no phase error"), ":")):
            axp.plot(np.degrees(th), 20 * np.log10(np.maximum(Fv / Fv.max(), 1e-4)), ls, color=c, lw=1.8, label=lab)
        axp.set_ylim(-50, 1); axp.set_xlabel("θ (°)"); axp.set_ylabel("dB")
        axp.set_title(tr("Διαγράμματα με σφάλμα φάσης", "Patterns with phase error"), color=theme.TEXT, fontsize=10)
        theme.legend(axp, loc="lower center"); axp.grid(color=theme.GRID, alpha=0.3)
        self.canvas.refresh()

        ok = abs(pe - ph) / max(pe, ph, 1e-9) < 0.02
        self.readout.setText(
            f"<b>λ:</b> {lam:.2f} mm<br>"
            f"<b>D_E:</b> {DE:.2f} &nbsp; <b>D_H:</b> {DH:.2f}<br>"
            f"<b>D_p:</b> {Dp:.1f} = <b>{10*np.log10(Dp):.2f} dBi</b><br>"
            f"<b>s, t:</b> {s:.3f}, {t:.3f} " + tr("(βέλτιστα 0.25, 0.375)", "(optimum 0.25, 0.375)") + "<br>"
            f"<b>ε_ap:</b> {100*eff:.1f} %<br>"
            f"<b>p_e, p_h:</b> {pe*lam:.1f}, {ph*lam:.1f} mm "
            + (f"<span style='color:{theme.GOOD}'>✓ " + tr("υλοποιήσιμη", "realizable") + "</span>" if ok else
               f"<span style='color:{theme.ACCENT2}'>✗ p_e ≠ p_h</span>"))
