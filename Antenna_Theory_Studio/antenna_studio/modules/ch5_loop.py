"""
Κεφ. 5 — Βρόχοι: από τον μικρό βρόχο (μαγνητικό δίπολο, sinθ) στον μεγάλο (J1),
αντίσταση ακτινοβολίας, πολλές σπείρες, ferrite, απώλειες και απόδοση.
"""

import numpy as np

from ..core.mpl_canvas import (MplCanvas, ModulePage, StyledNavToolbar, dspin, ispin)
from ..core import theme
from ..core import wire_antennas as W
from ..core.i18n import tr

C0 = 2.99792458e8


class LoopAntenna(ModulePage):
    TITLE = ("Κεφ. 5 · Κεραίες βρόχου — μικρός & μεγάλος βρόχος",
             "Ch. 5 · Loop antennas — small & large loop")
    SUBTITLE = ("Μικρός βρόχος ≡ μαγνητικό δίπολο: Rr = 20π²(C/λ)⁴ — πολύ μικρή, άρα χαμηλή απόδοση. "
                "Πολλές σπείρες (N²) και ferrite (μ²) τη σώζουν.",
                "Small loop ≡ magnetic dipole: Rr = 20π²(C/λ)⁴ — tiny, hence low efficiency. "
                "More turns (N²) and ferrite (μ²) rescue it.")

    def build_controls(self, form):
        u = self.update_plot
        self.f = dspin(form, tr("Συχνότητα f:", "Frequency f:"), 0.1, 3000, 14.0, 1, 2, " MHz", u)
        self.a = dspin(form, tr("Ακτίνα βρόχου a:", "Loop radius a:"), 0.1, 200, 25.0, 0.5, 2, " cm", u)
        self.b = dspin(form, tr("Ακτίνα σύρματος b:", "Wire radius b:"), 0.05, 20, 1.0, 0.1, 2, " mm", u)
        self.N = ispin(form, tr("Σπείρες N:", "Turns N:"), 1, 50, 1, u)
        self.mu = dspin(form, tr("Ενεργός μ ferrite μ_ce:", "Ferrite effective μ_ce:"), 1, 500, 1, 1, 1, "", u)
        self.readout = theme.readout_label()
        form.addRow(self.readout)
        self.add_theory(tr(
            "• Δυϊσμός: μικρός βρόχος (μαγνητικό δίπολο) ↔ απειροστό ηλεκτρικό δίπολο· ίδιο διάγραμμα "
            "sinθ, ορθογώνια πόλωση.<br>• Για C ≈ λ η υπόθεση σταθερού ρεύματος δεν ισχύει — το "
            "διάγραμμα J1(ka·sinθ) είναι για σταθερό ρεύμα.<br>• Απόδοση e = Rr/(Rr+R_L).",
            "• Duality: small loop (magnetic dipole) ↔ infinitesimal electric dipole; same sinθ "
            "pattern, orthogonal polarization.<br>• For C ≈ λ the constant-current assumption fails — "
            "the J1(ka·sinθ) pattern assumes constant current.<br>• Efficiency e = Rr/(Rr+R_L)."))

    def build_canvas(self):
        self.canvas = MplCanvas(nrows=1, ncols=2, projection=["polar", None], figsize=(10, 5))
        self.canvas_container.addWidget(StyledNavToolbar(self.canvas, self))
        self.canvas_container.addWidget(self.canvas)

    def update_plot(self):
        if not hasattr(self, "canvas"):
            return
        f = self.f.value() * 1e6
        lam = C0 / f
        a = self.a.value() / 100
        b = self.b.value() / 1000
        N = self.N.value()
        mu = self.mu.value()
        ka = 2 * np.pi * a / lam
        C_l = 2 * np.pi * a / lam
        Rr_small = W.small_loop_Rr(C_l, N, mu)
        Rr_exact = W.loop_radiation_resistance(ka) * N ** 2 * mu ** 2
        RL = W.loop_loss_resistance(a, b, f, turns=N)
        eff = Rr_exact / (Rr_exact + RL)
        D0 = W.loop_directivity(max(ka, 1e-4))

        axp, axr = self.canvas.axes
        axp.clear(); axr.clear()
        th = np.linspace(0, np.pi, 361)
        Fl = W.loop_pattern(th, max(ka, 1e-4))
        Fs = np.abs(np.sin(th))
        full = np.concatenate([th, th + np.pi])
        axp.plot(full, np.concatenate([Fl, Fl[::-1]]), color=theme.ACCENT, lw=2,
                 label=f"J1(ka·sinθ), C={C_l:.2f}λ")
        axp.plot(full, np.concatenate([Fs, Fs[::-1]]), "--", color=theme.ACCENT2, lw=1.2,
                 label=tr("μικρός βρόχος sinθ", "small loop sinθ"))
        theme.style_polar(axp, tr("Διάγραμμα |E_φ| (επίπεδο x–z)", "|E_φ| pattern (x–z plane)"), 1.05)
        theme.legend(axp, loc="lower right")

        Cs = np.logspace(-2, np.log10(3), 160)
        Rex = np.array([W.loop_radiation_resistance(c) for c in Cs])
        axr.loglog(Cs, Rex, color=theme.ACCENT, lw=2, label=tr("ακριβής (σταθερό ρεύμα)", "exact (constant current)"))
        axr.loglog(Cs, W.small_loop_Rr(Cs), "--", color=theme.ACCENT2, lw=1.3, label="20π²(C/λ)⁴")
        axr.loglog(Cs, 60 * np.pi ** 2 * Cs, ":", color=theme.ACCENT4, lw=1.3, label="60π²(C/λ)")
        axr.axvline(C_l, color=theme.ACCENT3, lw=1.2)
        axr.scatter([C_l], [W.loop_radiation_resistance(C_l)], color=theme.ACCENT3, zorder=5)
        axr.set_ylim(1e-6, 1e4)
        axr.set_xlabel("C / λ"); axr.set_ylabel("Rr (Ω), N=1")
        axr.set_title(tr("Αντίσταση ακτινοβολίας μίας σπείρας", "Single-turn radiation resistance"),
                      color=theme.TEXT, fontsize=10)
        axr.grid(color=theme.GRID, alpha=0.3, which="both")
        theme.legend(axr, loc="lower right")
        self.canvas.refresh()

        warn = ""
        if C_l > 0.33:
            warn = ("<br><span style='color:%s'>" % theme.ACCENT2
                    + tr("C > λ/3: όχι «μικρός» βρόχος — ο τύπος (C/λ)⁴ δεν ισχύει.",
                         "C > λ/3: not a “small” loop — the (C/λ)⁴ formula does not apply.") + "</span>")
        self.readout.setText(
            f"<b>λ:</b> {lam:.3f} m &nbsp; <b>C/λ:</b> {C_l:.4f} &nbsp; <b>ka:</b> {ka:.4f}<br>"
            f"<b>Rr ({tr('μικρός', 'small')}):</b> {Rr_small:.4g} Ω<br>"
            f"<b>Rr ({tr('ακριβής', 'exact')}):</b> {Rr_exact:.4g} Ω<br>"
            f"<b>R_L ({tr('ωμικές', 'ohmic')}, Cu):</b> {RL:.4g} Ω<br>"
            f"<b>{tr('Απόδοση', 'Efficiency')} e:</b> {100*eff:.3g} % = {10*np.log10(max(eff,1e-12)):.1f} dB<br>"
            f"<b>D₀:</b> {D0:.3f} = {10*np.log10(D0):.2f} dBi" + warn)
