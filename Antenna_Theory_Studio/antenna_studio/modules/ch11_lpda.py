"""
Κεφ. 11 — Log-periodic dipole array: σχεδίαση Carrel + πλήρης ανάλυση
(MoM στοιχείων + διασταυρωμένη γραμμή τροφοδοσίας). Η «ενεργός περιοχή»
μετακινείται κατά μήκος του boom με τη συχνότητα.
"""

import numpy as np
from PySide6.QtWidgets import QApplication

from ..core.mpl_canvas import (MplCanvas, ModulePage, StyledNavToolbar, dspin, check, fslider,
                               button, Debounce)
from ..core import theme
from ..core import wire_antennas as W
from ..core.i18n import tr


class LogPeriodic(ModulePage):
    TITLE = ("Κεφ. 11 · Log-periodic δίπολα (LPDA)", "Ch. 11 · Log-periodic dipole array (LPDA)")
    SUBTITLE = ("Γεωμετρία που επαναλαμβάνεται με λόγο τ ⇒ ιδιότητες σχεδόν ανεξάρτητες της συχνότητας. "
                "Ακτινοβολούν μόνο τα στοιχεία κοντά στο λ/2.",
                "Geometry repeating with ratio τ ⇒ nearly frequency-independent behaviour. "
                "Only elements near λ/2 radiate.")

    def build_controls(self, form):
        self.deb = Debounce(self.update_plot, 200)
        self.tau = dspin(form, "τ:", 0.78, 0.98, 0.917, 0.005, 3, "", self._redesign)
        self.sig = dspin(form, "σ:", 0.05, 0.22, 0.169, 0.005, 3, "", self._redesign)
        self.opt = check(form, tr("σ = σ_opt = 0.243τ − 0.051", "σ = σ_opt = 0.243τ − 0.051"), False, self._redesign)
        self.fmin = dspin(form, "f_min:", 1, 10000, 54, 1, 1, " MHz", self._redesign)
        self.fmax = dspin(form, "f_max:", 1, 30000, 216, 1, 1, " MHz", self._redesign)
        self.z0 = dspin(form, tr("Z₀ γραμμής τροφοδοσίας:", "Feeder Z₀:"), 50, 300, 100, 5, 0, " Ω", self.deb)
        self.fa = fslider(form, tr("Συχνότητα ανάλυσης (κλάσμα):", "Analysis frequency (fraction):"),
                          0.0, 1.0, 0.4, 2, "", self.deb, 100)
        button(form, tr("Σάρωση συχνότητας (Zin & κέρδος)", "Frequency sweep (Zin & gain)"), self._sweep)
        self.readout = theme.readout_label()
        form.addRow(self.readout)
        self.add_theory(tr(
            "Carrel: α = tan⁻¹[(1−τ)/4σ], B_ar = 1.1 + 7.7(1−τ)²cot α, "
            "N = 1 + ln(B·B_ar)/ln(1/τ). Η γραμμή διασταυρώνεται μεταξύ στοιχείων ώστε η δέσμη να "
            "κοιτάζει προς την κορυφή (μικρά στοιχεία).",
            "Carrel: α = tan⁻¹[(1−τ)/4σ], B_ar = 1.1 + 7.7(1−τ)²cot α, "
            "N = 1 + ln(B·B_ar)/ln(1/τ). The feeder is crossed between elements so the beam "
            "points toward the apex (short elements)."))
        self._sweep_data = None
        self._redesign(first=True)

    def _redesign(self, first=False):
        tau = self.tau.value()
        sig = 0.243 * tau - 0.051 if self.opt.isChecked() else self.sig.value()
        self.design = W.lpda_design(tau, sig, self.fmin.value() * 1e6, max(self.fmax.value(), self.fmin.value() * 1.2) * 1e6)
        self._sweep_data = None
        if not first:
            self.deb()

    def build_canvas(self):
        self.canvas = MplCanvas(nrows=1, ncols=3, projection=[None, "polar", None], figsize=(11, 4.8))
        self.canvas_container.addWidget(StyledNavToolbar(self.canvas, self))
        self.canvas_container.addWidget(self.canvas)

    def _f(self):
        f1, f2 = self.fmin.value() * 1e6, self.fmax.value() * 1e6
        return f1 * (f2 / f1) ** self.fa.value()

    def _sweep(self):
        f1, f2 = self.fmin.value() * 1e6, self.fmax.value() * 1e6
        fs = np.geomspace(f1, f2, 13)
        Z, G = [], []
        for f in fs:
            r = W.lpda_analyze(self.design, f, self.z0.value(), nseg=8)
            Z.append(r["Zin"]); G.append(10 * np.log10(r["res"].max_directivity(31)[0]))
            QApplication.processEvents()
        self._sweep_data = (fs, np.array(Z), np.array(G))
        self.update_plot()

    def update_plot(self):
        if not hasattr(self, "canvas"):
            return
        f = self._f()
        r = W.lpda_analyze(self.design, f, self.z0.value(), nseg=10)
        res = r["res"]
        axg, axp, axs = self.canvas.axes
        axg.clear(); axp.clear(); axs.clear()
        lam = r["lam"]
        Ip = np.abs(r["I"]); Ip = Ip / Ip.max()
        for w, a in zip(r["wires"], Ip):
            col = theme.ACCENT if a > 0.35 else theme.TEXT_DIM
            axg.plot([w["x"] * lam, w["x"] * lam], [-w["L"] * lam / 2, w["L"] * lam / 2], color=col,
                     lw=1 + 3 * a, alpha=0.4 + 0.6 * a)
        axg.axhline(0, color=theme.GRID)
        axg.set_xlabel(tr("θέση στο boom (m)", "boom position (m)")); axg.set_ylabel("m")
        axg.set_title(tr("Ενεργός περιοχή @ ", "Active region @ ") + f"{f/1e6:.1f} MHz",
                      color=theme.TEXT, fontsize=10)
        axg.grid(color=theme.GRID, alpha=0.25)

        th = np.linspace(0, 2 * np.pi, 361)
        # E-επίπεδο: γωνία ψ από τον +x στο επίπεδο x–z  ⇒  θ = acos(sinψ), φ = 0 ή π
        thE = np.arccos(np.clip(np.sin(th), -1, 1))
        phE = np.where(np.cos(th) >= 0, 0.0, np.pi)
        UE = res.intensity(thE, phE); UH = res.intensity(np.full_like(th, np.pi / 2), th)
        Um = max(UE.max(), UH.max())
        for U, c, lab in ((UE, theme.ACCENT, "E"), (UH, theme.ACCENT2, "H")):
            db = np.clip(10 * np.log10(np.maximum(U / Um, 1e-6)), -30, 0) + 30
            axp.plot(th, db, color=c, lw=2, label=lab)
        theme.style_polar(axp, tr("Διάγραμμα (dB+30)", "Pattern (dB+30)"), 30)
        axp.set_theta_zero_location("E"); axp.set_theta_direction(1)
        theme.legend(axp, loc="lower right")

        if getattr(self, "_ax2", None) is not None:
            try:
                self._ax2.remove()
            except Exception:
                pass
            self._ax2 = None
        if self._sweep_data is not None:
            fs, Z, G = self._sweep_data
            axs.plot(fs / 1e6, Z.real, color=theme.ACCENT, lw=2, label="R_in")
            axs.plot(fs / 1e6, Z.imag, color=theme.ACCENT4, lw=2, label="X_in")
            axs.set_ylabel("Ω")
            self._ax2 = axs.twinx()
            self._ax2.plot(fs / 1e6, G, "o-", color=theme.ACCENT2, lw=1.5, ms=3)
            self._ax2.set_ylabel("D₀ (dBi)", color=theme.ACCENT2)
            self._ax2.tick_params(colors=theme.ACCENT2, labelsize=8)
            self._ax2.set_ylim(min(G) - 3, max(G) + 3)
            theme.legend(axs, loc="upper left")
            axs.set_xscale("log")
        else:
            axs.text(0.5, 0.5, tr("Πάτα «Σάρωση συχνότητας»", "Press “Frequency sweep”"),
                     ha="center", va="center", color=theme.TEXT_DIM, transform=axs.transAxes)
        axs.axvline(f / 1e6, color=theme.ACCENT3, lw=1)
        axs.set_xlabel("f (MHz)")
        axs.set_title(tr("Zin & κέρδος vs συχνότητα", "Zin & gain vs frequency"), color=theme.TEXT, fontsize=10)
        axs.grid(color=theme.GRID, alpha=0.3)
        self.canvas.refresh()

        d = self.design
        D, _, ph = res.max_directivity(41)
        Z = r["Zin"]
        self.readout.setText(
            f"<b>α:</b> {d['alpha_deg']:.2f}° &nbsp; <b>B_ar:</b> {d['Bar']:.3f} &nbsp; <b>B_s:</b> {d['Bs']:.2f}<br>"
            f"<b>N:</b> {d['N']} &nbsp; <b>L_max:</b> {d['lengths'][0]:.3f} m &nbsp; <b>boom:</b> {d['boom']:.3f} m<br>"
            f"<b>σ_opt(τ):</b> {d['sigma_opt']:.3f}<br>"
            f"<b>@ {f/1e6:.1f} MHz:</b> Zin = {Z.real:.1f} {'+' if Z.imag >= 0 else '−'} j{abs(Z.imag):.1f} Ω, "
            f"D₀ = {10*np.log10(D):.2f} dBi")
