"""
Κεφ. 6/16 — Ευρυζωνική σάρωση: Ολισθητές φάσης (Phase Shifters) vs
Πραγματική Χρονική Καθυστέρηση (True-Time Delay / TTD) — φαινόμενο Beam Squint!
"""

import numpy as np

from ..core.mpl_canvas import (MplCanvas, ModulePage, StyledNavToolbar, ispin, fslider)
from ..core import theme, arrays as AR
from ..core.i18n import tr


class BeamSquintPage(ModulePage):
    TITLE = ("Κεφ. 6/16 · Beam Squint — Phase Shifters vs True-Time Delay (TTD)",
             "Ch. 6/16 · Beam Squint — Phase Shifters vs True-Time Delay (TTD)")
    SUBTITLE = ("Οι κλασικοί ολισθητές φάσης είναι ακριβείς μόνο στην f₀: σε ευρυζωνικά σήματα (5G / ραντάρ) "
                "η δέσμη ολισθαίνει (sinθ = (f₀/f)·sinθ₀). Οι γραμμές καθυστέρησης TTD εξαλείφουν το squint!",
                "Conventional phase shifters are exact only at f₀: for wideband signals (5G / radar) "
                "the beam squints (sinθ = (f₀/f)·sinθ₀). True-Time Delay (TTD) eliminates squint completely!")

    def build_controls(self, form):
        u = self.update_plot
        self.N = ispin(form, tr("Στοιχεία N:", "Elements N:"), 4, 64, 16, u)
        self.d = fslider(form, tr("Απόσταση d/λ₀ (στην f₀):", "Spacing d/λ₀ (at f₀):"), 0.25, 0.75, 0.5, 2, " λ₀", u, 50)
        self.scan = fslider(form, tr("Γωνία σάρωσης θ₀:", "Scan angle θ₀:"), -65, 65, 45, 0, "°", u, 130)
        self.bw = fslider(form, tr("Κλασματικό εύρος BW:", "Fractional BW:"), 2, 60, 30, 0, " %", u, 58)
        self.readout = theme.readout_label()
        form.addRow(self.readout)
        self.add_theory(tr(
            "• <b>Phase shifter:</b> Δφ = −2π(d/λ₀)sinθ₀ = σταθερό ⇒ σε f ≠ f₀ η δέσμη μετακινείται.<br>"
            "• <b>TTD:</b> Δτ = (d/c)sinθ₀ ⇒ Δφ(f) = −2πfΔτ προσαρμόζεται αυτόματα σε κάθε συχνότητα!<br>"
            "• Κανόνας: μέγιστο ανεκτό BW χωρίς TTD ≈ HPBW / tan(θ₀).",
            "• <b>Phase shifter:</b> Δφ = −2π(d/λ₀)sinθ₀ = fixed ⇒ at f ≠ f₀ the beam drifts.<br>"
            "• <b>TTD:</b> Δτ = (d/c)sinθ₀ ⇒ Δφ(f) = −2πfΔτ tracks every frequency automatically!<br>"
            "• Rule of thumb: max squint-free BW without TTD ≈ HPBW / tan(θ₀)."))

    def build_canvas(self):
        self.canvas = MplCanvas(nrows=1, ncols=3, figsize=(11.2, 5.8), layout_mode="bottom_wide")
        self.canvas_container.addWidget(StyledNavToolbar(self.canvas, self))
        self.canvas_container.addWidget(self.canvas)

    def update_plot(self):
        if not hasattr(self, "canvas"):
            return
        N = self.N.value(); d = self.d.value()
        scan = self.scan.value(); bw = self.bw.value() / 100.0
        f_lo, f_hi = 1.0 - bw / 2.0, 1.0 + bw / 2.0
        th_deg = np.linspace(-90, 90, 721)
        th = np.radians(th_deg)
        ax1, ax2, ax3 = self.canvas.axes
        for ax in (ax1, ax2, ax3):
            ax.clear()

        # 1) Phase shifters: f_lo, f0, f_hi
        for fr, col, lab in ((f_lo, theme.ACCENT4, f"f_lo ({f_lo:.2f} f₀)"),
                             (1.0, theme.ACCENT, "f₀"),
                             (f_hi, theme.ACCENT3, f"f_hi ({f_hi:.2f} f₀)")):
            af_p = AR.beam_squint_factor(th, N, d, scan, fr, "phase")
            ax1.plot(th_deg, 20 * np.log10(np.maximum(af_p, 1e-4)), color=col, lw=1.8, label=lab)
            af_t = AR.beam_squint_factor(th, N, d, scan, fr, "ttd")
            ax2.plot(th_deg, 20 * np.log10(np.maximum(af_t, 1e-4)), color=col, lw=1.8, label=lab)

        for ax, ttl in ((ax1, tr("Ολισθητές φάσης (Beam Squint!)", "Phase Shifters (Beam Squint!)")),
                        (ax2, tr("True-Time Delay (χωρίς squint)", "True-Time Delay (squint-free)"))):
            ax.axvline(scan, color=theme.ACCENT2, ls="--", lw=1.0)
            ax.set_ylim(-40, 1); ax.set_xlim(-90, 90)
            ax.set_xlabel(tr("γωνία από broadside (°)", "angle from broadside (°)"))
            ax.set_ylabel("|AF| (dB)"); ax.set_title(ttl, color=theme.TEXT, fontsize=10)
            ax.grid(color=theme.GRID, alpha=0.3); theme.legend(ax, loc="lower left")

        # 3) 2D χάρτης (f/f₀ vs γωνία) για Phase Shifter
        frs = np.linspace(f_lo, f_hi, 60)
        th_c = np.linspace(-85, 85, 180)
        Z = np.array([20 * np.log10(np.maximum(AR.beam_squint_factor(np.radians(th_c), N, d, scan, r, "phase"), 1e-3))
                      for r in frs])
        ax3.imshow(Z, extent=[th_c[0], th_c[-1], frs[0], frs[-1]], origin="lower", aspect="auto",
                   cmap="inferno", vmin=-30, vmax=0)
        squint_curve = [AR.squint_angle_deg(scan, r) for r in frs]
        ax3.plot(squint_curve, frs, color=theme.ACCENT, lw=1.8, ls="--", label="θ(f)")
        ax3.axvline(scan, color="white", lw=1.0, ls=":")
        ax3.set_xlabel("θ (°)"); ax3.set_ylabel("f / f₀")
        ax3.set_title(tr("Χάρτης squint (Phase Shifter)", "Squint map (Phase Shifter)"),
                      color=theme.TEXT, fontsize=10)
        theme.legend(ax3, loc="lower left")
        self.canvas.refresh()

        th_lo = AR.squint_angle_deg(scan, f_lo)
        th_hi = AR.squint_angle_deg(scan, f_hi)
        drift = abs(th_lo - th_hi)
        # Απώλεια κέρδους στη στοχευόμενη θ₀ στα άκρα της ζώνης
        loss_hi = 20 * np.log10(max(float(AR.beam_squint_factor([np.radians(scan)], N, d, scan, f_hi, "phase")[0]), 1e-4))
        self.readout.setText(
            f"<b>{tr('Δέσμη στα άκρα (Phase)', 'Beam at edges (Phase)')}:</b> {th_lo:.1f}° … {th_hi:.1f}°<br>"
            f"<b>{tr('Συνολική ολίσθηση Δθ', 'Total squint Δθ')}:</b> {drift:.2f}°<br>"
            f"<b>{tr('Απώλεια στη θ₀ @ f_hi', 'Gain loss at θ₀ @ f_hi')}:</b> {loss_hi:.1f} dB<br>"
            f"<span style='color:{theme.GOOD}'><b>TTD Δθ:</b> 0.00° (0.0 dB loss)</span>")
