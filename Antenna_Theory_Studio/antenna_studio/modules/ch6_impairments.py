"""
Κεφ. 6 (πρακτική) — Τι χαλάει μια στοιχειοκεραία στην πράξη: κβάντιση φάσης
(ψηφιακοί phase shifters), βλάβες στοιχείων, τυχαία σφάλματα πλάτους/φάσης.
"""

import numpy as np

from ..core.mpl_canvas import (MplCanvas, ModulePage, StyledNavToolbar, ispin, fslider, combo, dspin)
from ..core import theme
from ..core import arrays as AR
from ..core import formulas as F
from ..core.i18n import tr


class ArrayImpairments(ModulePage):
    TITLE = ("Κεφ. 6 · Κβάντιση φάσης, βλάβες & σφάλματα", "Ch. 6 · Phase quantization, failures & errors")
    SUBTITLE = ("Ιδανική θεωρία vs πραγματικό υλικό: B-bit ολισθητές φάσης δημιουργούν περιοδικό "
                "σφάλμα ⇒ «λοβούς κβάντισης»· νεκρά στοιχεία ανεβάζουν τους πλευρικούς.",
                "Ideal theory vs real hardware: B-bit phase shifters create a periodic error ⇒ "
                "“quantization lobes”; dead elements raise the sidelobes.")

    def build_controls(self, form):
        u = self.update_plot
        self.N = ispin(form, tr("Στοιχεία N:", "Elements N:"), 4, 128, 32, u)
        self.taper = combo(form, tr("Κατανομή:", "Taper:"),
                           [tr("Ομοιόμορφη", "Uniform"), "Taylor 30 dB", "Taylor 40 dB"], u)
        self.scan = fslider(form, tr("Σάρωση από broadside:", "Scan from broadside:"), 0, 60, 20, 1, "°", u, 600)
        self.bits = ispin(form, tr("Bits φάσης (0 = ιδανικό):", "Phase bits (0 = ideal):"), 0, 8, 3, u)
        self.fail = ispin(form, tr("Νεκρά στοιχεία:", "Dead elements:"), 0, 64, 0, u)
        self.amp = dspin(form, tr("Σφάλμα πλάτους rms:", "Amplitude error rms:"), 0, 3, 0, 0.1, 2, " dB", u)
        self.ph = dspin(form, tr("Σφάλμα φάσης rms:", "Phase error rms:"), 0, 30, 0, 1, 1, "°", u)
        self.seed = ispin(form, tr("Σπόρος τυχαιότητας:", "Random seed:"), 0, 999, 1, u)
        self.readout = theme.readout_label()
        form.addRow(self.readout)
        self.add_theory(tr(
            "Λοβοί κβάντισης ≈ −6B dB (περιοδικό σφάλμα). Τυχαία σφάλματα δίνουν μέσο υπόβαθρο "
            "πλευρικών ≈ (σ_a² + σ_φ²)/(η·N). Απώλεια κέρδους από B bits ≈ π²/(3·2^{2B}).",
            "Quantization lobes ≈ −6B dB (periodic error). Random errors give an average sidelobe "
            "floor ≈ (σ_a² + σ_φ²)/(η·N). Gain loss from B bits ≈ π²/(3·2^{2B})."))

    def build_canvas(self):
        self.canvas = MplCanvas(nrows=1, ncols=2, figsize=(10.5, 5))
        self.canvas_container.addWidget(StyledNavToolbar(self.canvas, self))
        self.canvas_container.addWidget(self.canvas)

    def update_plot(self):
        if not hasattr(self, "canvas"):
            return
        N = self.N.value()
        d = 0.5
        pos = AR.positions(N, d)
        t = self.taper.currentIndex()
        amp = np.ones(N) if t == 0 else AR.taylor_coeffs(N, 30 if t == 1 else 40, 5)
        th0 = 90 - self.scan.value()                       # θ από τον άξονα
        ideal = amp * AR.steering(N, d, th0)
        w = AR.quantize_phase(ideal, self.bits.value())
        w = AR.random_errors(w, self.amp.value(), self.ph.value(), self.seed.value())
        w, dead = AR.fail_elements(w, min(self.fail.value(), N - 1), self.seed.value())
        th = np.linspace(0, np.pi, 6001)
        A0 = np.abs(AR.array_factor(th, ideal, pos)); n0 = A0.max()
        A1 = np.abs(AR.array_factor(th, w, pos))
        ax, axw = self.canvas.axes
        ax.clear(); axw.clear()
        x = 90 - np.degrees(th)
        ax.plot(x, 20 * np.log10(np.maximum(A0 / n0, 1e-5)), color=theme.TEXT_DIM, lw=1, label=tr("ιδανικό", "ideal"))
        ax.plot(x, 20 * np.log10(np.maximum(A1 / n0, 1e-5)), color=theme.ACCENT, lw=1.8, label=tr("πραγματικό", "real"))
        ax.axvline(self.scan.value(), color=theme.ACCENT2, ls="--", lw=1)
        ax.set_ylim(-60, 2); ax.set_xlim(-90, 90)
        ax.set_xlabel(tr("γωνία από broadside (°)", "angle from broadside (°)")); ax.set_ylabel("dB")
        ax.set_title(tr("Διάγραμμα (κανονικοπ. στο ιδανικό)", "Pattern (normalized to ideal)"), color=theme.TEXT, fontsize=10)
        ax.grid(color=theme.GRID, alpha=0.3); theme.legend(ax, loc="upper right")

        idx = np.arange(N)
        axw.step(idx, np.degrees(np.unwrap(np.angle(ideal))), where="mid", color=theme.TEXT_DIM, lw=1,
                 label=tr("ιδανική φάση", "ideal phase"))
        axw.step(idx, np.degrees(np.unwrap(np.angle(np.where(np.abs(w) > 0, w, ideal)))), where="mid",
                 color=theme.ACCENT2, lw=1.6, label=tr("εφαρμοσμένη", "applied"))
        if len(dead):
            axw.scatter(dead, np.degrees(np.unwrap(np.angle(ideal)))[dead], marker="x", color=theme.DANGER,
                        s=60, zorder=5, label=tr("νεκρά", "dead"))
        axw.set_xlabel(tr("στοιχείο", "element")); axw.set_ylabel(tr("φάση (°)", "phase (°)"))
        axw.set_title(tr("Φάση διέγερσης", "Excitation phase"), color=theme.TEXT, fontsize=10)
        axw.grid(color=theme.GRID, alpha=0.3); theme.legend(axw, loc="upper left")
        self.canvas.refresh()

        i_peak = int(np.argmax(A1))
        loss = 20 * np.log10(A1.max() / n0)
        point_err = (90 - np.degrees(th[i_peak])) - self.scan.value()
        s0 = F.sidelobe_level_db(th, A0 / n0)
        s1 = F.sidelobe_level_db(th, A1 / A1.max())
        B = self.bits.value()
        self.readout.setText(
            f"<b>{tr('Απώλεια κέρδους', 'Gain loss')}:</b> {loss:.2f} dB"
            + (f" ({tr('θεωρία κβάντ.', 'quant. theory')} {10*np.log10(1 - np.pi**2/(3*4**B)):.2f} dB)" if B else "") +
            f"<br><b>{tr('Σφάλμα σκόπευσης', 'Pointing error')}:</b> {point_err:+.2f}°<br>"
            f"<b>SLL {tr('ιδανικό', 'ideal')} → {tr('πραγματικό', 'real')}:</b> {s0:.1f} → {s1:.1f} dB")
