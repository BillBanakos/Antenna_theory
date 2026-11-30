"""
Κεφ. 7 — Σύνθεση: Taylor n̄ (χαμηλοί πλευρικοί με ελεγχόμενη πτώση) και
Woodward–Lawson (σύνθεση επιθυμητού διαγράμματος από δείγματα sinc).
"""

import numpy as np

from ..core.mpl_canvas import (MplCanvas, ModulePage, StyledNavToolbar, ispin, dspin, combo, fslider)
from ..core import theme
from ..core import arrays as AR
from ..core import formulas as F
from ..core.i18n import tr


class TaylorWoodward(ModulePage):
    TITLE = ("Κεφ. 7 · Σύνθεση Taylor n̄ & Woodward–Lawson",
             "Ch. 7 · Taylor n̄ & Woodward–Lawson synthesis")
    SUBTITLE = ("Taylor: οι πρώτοι n̄−1 πλευρικοί στη στάθμη-στόχο, οι υπόλοιποι πέφτουν ως 1/u "
                "(πιο ρεαλιστικό από Dolph). Woodward–Lawson: άθροισμα μετατοπισμένων sinc που "
                "περνούν από δείγματα του επιθυμητού διαγράμματος.",
                "Taylor: the first n̄−1 sidelobes at the target level, the rest decay as 1/u "
                "(more practical than Dolph). Woodward–Lawson: sum of shifted sincs passing through "
                "samples of the desired pattern.")

    def build_controls(self, form):
        u = self.update_plot
        self.method = combo(form, tr("Μέθοδος:", "Method:"),
                            ["Taylor n̄", "Dolph–Chebyshev", "Woodward–Lawson"], u)
        self.N = ispin(form, tr("Στοιχεία N:", "Elements N:"), 4, 64, 20, u)
        self.d = fslider(form, tr("Απόσταση d:", "Spacing d:"), 0.2, 1.0, 0.5, 2, " λ", u, 80)
        self.sll = dspin(form, tr("Στόχος SLL:", "Target SLL:"), 13, 60, 30, 1, 0, " dB", u)
        self.nbar = ispin(form, "n̄:", 2, 12, 5, u)
        self.shape = combo(form, tr("Επιθυμητό (WL):", "Desired (WL):"),
                           [tr("Τομέας (sector)", "Sector"), tr("cosec² (ραντάρ)", "cosec² (radar)")], u)
        self.t1 = dspin(form, "θ₁ (WL):", 0, 180, 60, 1, 0, "°", u)
        self.t2 = dspin(form, "θ₂ (WL):", 0, 180, 120, 1, 0, "°", u)
        self.readout = theme.readout_label()
        form.addRow(self.readout)
        self.add_theory(tr(
            "Κανόνας Taylor: n̄ ≥ 2A² + ½, A = cosh⁻¹(R₀)/π — αλλιώς η κατανομή αποκτά «αυτιά» στα άκρα.<br>"
            "WL: δείγματα στα cosθ_m = mλ/(Nd)· το διάγραμμα περνά ακριβώς από αυτά.",
            "Taylor rule: n̄ ≥ 2A² + ½, A = cosh⁻¹(R₀)/π — otherwise the distribution grows “ears” at the edges.<br>"
            "WL: samples at cosθ_m = mλ/(Nd); the pattern passes exactly through them."))
        self.add_export_button(self._export)

    def _export(self):
        return ["n", "amplitude", "phase_deg"], [(i, abs(w), np.degrees(np.angle(w))) for i, w in enumerate(self._w)]

    def build_canvas(self):
        self.canvas = MplCanvas(nrows=1, ncols=2, figsize=(10.5, 5))
        self.canvas_container.addWidget(StyledNavToolbar(self.canvas, self))
        self.canvas_container.addWidget(self.canvas)

    def update_plot(self):
        if not hasattr(self, "canvas"):
            return
        N, d, sll, nbar = self.N.value(), self.d.value(), self.sll.value(), self.nbar.value()
        m = self.method.currentIndex()
        th = np.linspace(0, np.pi, 4001)
        pos = AR.positions(N, d)
        samples = None
        if m == 0:
            w = AR.taylor_coeffs(N, sll, nbar).astype(complex)
        elif m == 1:
            w = F.dolph_tschebyscheff_coeffs(N, sll)[0].astype(complex)
        else:
            kind = "sector" if self.shape.currentIndex() == 0 else "cosec2"
            fn = lambda t: AR.desired_pattern(t, kind, self.t1.value(), self.t2.value())
            w, b, cm = AR.woodward_lawson(N, d, fn)
            samples = (np.degrees(np.arccos(cm)), b)
        self._w = w
        AF = np.abs(AR.array_factor(th, w, pos))
        AF = AF / AF.max()
        uni = np.abs(AR.array_factor(th, np.ones(N), pos)); uni = uni / uni.max()
        ax, axw = self.canvas.axes
        ax.clear(); axw.clear()
        ax.plot(np.degrees(th), 20 * np.log10(np.maximum(uni, 1e-5)), color=theme.TEXT_DIM, lw=1,
                label=tr("ομοιόμορφη", "uniform"))
        ax.plot(np.degrees(th), 20 * np.log10(np.maximum(AF, 1e-5)), color=theme.ACCENT, lw=2,
                label=["Taylor", "Dolph", "WL"][m])
        if m == 2:
            kind = "sector" if self.shape.currentIndex() == 0 else "cosec2"
            des = AR.desired_pattern(th, kind, self.t1.value(), self.t2.value())
            ax.plot(np.degrees(th), 20 * np.log10(np.maximum(des, 1e-5)), "--", color=theme.ACCENT2, lw=1.4,
                    label=tr("επιθυμητό", "desired"))
            sb = np.maximum(np.abs(samples[1]) / max(np.abs(AF * 0 + 1).max(), 1e-9), 1e-5)
            ax.scatter(samples[0], 20 * np.log10(np.maximum(sb, 1e-5)), color=theme.ACCENT2, zorder=5, s=18)
            ax.set_ylim(-50, 5)
        else:
            ax.axhline(-sll, color=theme.ACCENT2, ls="--", lw=1)
            ax.set_ylim(-max(60, sll + 20), 2)
        ax.set_xlabel("θ (°)"); ax.set_ylabel("|AF| (dB)")
        ax.set_title(tr("Παράγοντας διάταξης", "Array factor"), color=theme.TEXT, fontsize=10)
        ax.grid(color=theme.GRID, alpha=0.3)
        theme.legend(ax, loc="upper right")

        if getattr(self, "_axw2", None) is not None:
            try:
                self._axw2.remove()
            except Exception:
                pass
            self._axw2 = None
        idx = np.arange(N)
        axw.bar(idx, np.abs(w) / np.abs(w).max(), color=theme.ACCENT, alpha=0.85)
        if m == 2:
            self._axw2 = axw.twinx()
            self._axw2.plot(idx, np.degrees(np.angle(w)), "o-", color=theme.ACCENT2, ms=3, lw=1)
            self._axw2.set_ylabel(tr("φάση (°)", "phase (°)"), color=theme.ACCENT2)
            self._axw2.tick_params(colors=theme.ACCENT2, labelsize=8)
        axw.set_xlabel(tr("στοιχείο", "element")); axw.set_ylabel(tr("σχετικό πλάτος", "relative amplitude"))
        axw.set_title(tr("Διέγερση", "Excitation"), color=theme.TEXT, fontsize=10)
        axw.grid(color=theme.GRID, alpha=0.25, axis="y")
        self.canvas.refresh()

        D = AR.directivity_from_af(th, AF)
        Du = AR.directivity_from_af(th, uni)
        s = F.sidelobe_level_db(th, AF)
        hp = F.hpbw_from_pattern(th, AF ** 2)
        hpu = F.hpbw_from_pattern(th, uni ** 2)
        A = np.arccosh(10 ** (sll / 20)) / np.pi
        warn = ""
        if m == 0 and nbar < 2 * A ** 2 + 0.5:
            warn = (f"<br><span style='color:{theme.ACCENT2}'>n̄ < 2A²+½ = {2*A**2+0.5:.1f}: "
                    + tr("η κατανομή δεν είναι μονότονη", "distribution is not monotonic") + "</span>")
        eff = (np.abs(w).sum() ** 2) / (N * (np.abs(w) ** 2).sum())
        self.readout.setText(
            f"<b>SLL:</b> {s:.2f} dB<br>"
            f"<b>HPBW:</b> {np.degrees(hp) if hp else float('nan'):.2f}° "
            f"({tr('ομοιόμ.', 'uniform')} {np.degrees(hpu) if hpu else float('nan'):.2f}°)<br>"
            f"<b>D₀:</b> {10*np.log10(D):.2f} dBi ({tr('ομοιόμ.', 'uniform')} {10*np.log10(Du):.2f})<br>"
            f"<b>{tr('Απόδοση taper', 'Taper efficiency')}:</b> {100*eff:.1f} %" + warn)
