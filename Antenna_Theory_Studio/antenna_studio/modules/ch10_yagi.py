"""
Κεφ. 10 — Yagi–Uda με πλήρη ανάλυση MoM (αμοιβαίες συζεύξεις, ρεύματα
παρασιτικών, κέρδος, F/B, Zin) και απλό βελτιστοποιητή κέρδους.
"""

import numpy as np
from PySide6.QtWidgets import QApplication

from ..core.mpl_canvas import (MplCanvas, ModulePage, StyledNavToolbar, fslider, ispin, combo,
                               button, Debounce)
from ..core import theme, mom
from ..core.i18n import tr

PRESETS = {
    "3": (1, 0.482, 0.475, 0.442, 0.20, 0.20),
    "6": (4, 0.482, 0.470, 0.428, 0.25, 0.31),
    "12": (10, 0.482, 0.470, 0.420, 0.25, 0.31),
}


class YagiUda(ModulePage):
    TITLE = ("Κεφ. 10 · Yagi–Uda — ανάλυση MoM", "Ch. 10 · Yagi–Uda — MoM analysis")
    SUBTITLE = ("Ανακλαστήρας (μακρύτερος, επαγωγικός) πίσω, κατευθυντήρες (κοντύτεροι, χωρητικοί) μπροστά: "
                "η φάση των επαγόμενων ρευμάτων δημιουργεί end-fire δέσμη.",
                "Reflector (longer, inductive) behind, directors (shorter, capacitive) in front: "
                "the phase of the induced currents forms an end-fire beam.")

    def build_controls(self, form):
        self.deb = Debounce(self.update_plot, 150)
        self.preset = combo(form, tr("Προεπιλογή:", "Preset:"),
                            [tr("3 στοιχεία", "3 elements"), tr("6 στοιχεία", "6 elements"),
                             tr("12 στοιχεία", "12 elements")], self._apply_preset)
        self.nd = ispin(form, tr("Κατευθυντήρες:", "Directors:"), 0, 14, 1, self.deb)
        self.Lr = fslider(form, tr("Μήκος ανακλαστήρα:", "Reflector length:"), 0.40, 0.60, 0.482, 3, " λ", self.deb, 200)
        self.Ld = fslider(form, tr("Μήκος οδηγούμενου:", "Driven length:"), 0.40, 0.55, 0.475, 3, " λ", self.deb, 150)
        self.Lk = fslider(form, tr("Μήκος κατευθυντήρων:", "Director length:"), 0.35, 0.50, 0.442, 3, " λ", self.deb, 150)
        self.sr = fslider(form, tr("Απόσταση ανακλαστήρα:", "Reflector spacing:"), 0.05, 0.50, 0.20, 3, " λ", self.deb, 90)
        self.sd = fslider(form, tr("Απόσταση κατευθυντήρων:", "Director spacing:"), 0.05, 0.50, 0.20, 3, " λ", self.deb, 90)
        button(form, tr("⚙ Βελτιστοποίηση κέρδους (Nelder–Mead)", "⚙ Optimize gain (Nelder–Mead)"), self._optimize)
        self.readout = theme.readout_label()
        form.addRow(self.readout)
        self.add_theory(tr(
            "• Κάθε κατευθυντήρας προσθέτει ~1 dB αρχικά, με φθίνουσα απόδοση.<br>"
            "• Η Zin του οδηγούμενου πέφτει πολύ (~20 Ω) — συχνά χρησιμοποιείται αναδιπλωμένο δίπολο (×4).<br>"
            "• Κέρδος vs F/B vs Zin: τρία αντικρουόμενα κριτήρια.",
            "• Each director adds ~1 dB at first, with diminishing returns.<br>"
            "• The driven element's Zin drops a lot (~20 Ω) — a folded dipole (×4) is often used.<br>"
            "• Gain vs F/B vs Zin: three competing goals."))

    def _apply_preset(self):
        key = ["3", "6", "12"][self.preset.currentIndex()]
        nd, Lr, Ld, Lk, sr, sd = PRESETS[key]
        for w in (self.nd,):
            w.blockSignals(True); w.setValue(nd); w.blockSignals(False)
        for s, v in ((self.Lr, Lr), (self.Ld, Ld), (self.Lk, Lk), (self.sr, sr), (self.sd, sd)):
            s.slider.blockSignals(True); s.setValue(v); s.slider.blockSignals(False)
            s.slider.valueChanged.emit(s.slider.value())
        self.update_plot()

    def build_canvas(self):
        self.canvas = MplCanvas(nrows=1, ncols=3, projection=[None, "polar", "polar"], figsize=(11, 4.8))
        self.canvas_container.addWidget(StyledNavToolbar(self.canvas, self))
        self.canvas_container.addWidget(self.canvas)

    def _geometry(self, p=None):
        Lr, Ld, Lk, sr, sd = p if p is not None else (self.Lr.value(), self.Ld.value(), self.Lk.value(),
                                                     self.sr.value(), self.sd.value())
        return mom.yagi_geometry(self.nd.value(), Lr, Ld, Lk, sr, sd)

    def _optimize(self):
        from scipy.optimize import minimize
        x0 = np.array([self.Lr.value(), self.Ld.value(), self.Lk.value(), self.sr.value(), self.sd.value()])
        lo = np.array([0.42, 0.42, 0.36, 0.08, 0.08]); hi = np.array([0.58, 0.53, 0.49, 0.45, 0.45])

        def cost(x):
            x = np.clip(x, lo, hi)
            r = mom.solve_wires(self._geometry(x), 0.0025, 14)
            m = mom.yagi_metrics(r, n=31)
            QApplication.processEvents()
            return -(m["D_dBi"] + 0.1 * min(m["FB_dB"], 20))
        self.readout.setText(tr("Βελτιστοποίηση…", "Optimizing…"))
        QApplication.processEvents()
        res = minimize(cost, x0, method="Nelder-Mead", options=dict(maxfev=60, xatol=2e-3, fatol=0.02))
        x = np.clip(res.x, lo, hi)
        for s, v in zip((self.Lr, self.Ld, self.Lk, self.sr, self.sd), x):
            s.setValue(float(v))
        self.update_plot()

    def update_plot(self):
        if not hasattr(self, "canvas"):
            return
        wires = self._geometry()
        r = mom.solve_wires(wires, 0.0025, 20)
        m = mom.yagi_metrics(r, n=61)
        axg, axe, axh = self.canvas.axes
        axg.clear(); axe.clear(); axh.clear()
        Imax = max(np.abs(I).max() for I in r.I)
        for w, I in zip(wires, r.I):
            c = theme.ACCENT3 if w["role"] == "R" else theme.ACCENT2 if w["role"] == "D" else theme.ACCENT
            axg.plot([w["x"], w["x"]], [-w["L"] / 2, w["L"] / 2], color=c, lw=3)
            axg.plot(w["x"] + 0.12 * np.abs(I) / Imax, r.z[wires.index(w)], color=theme.TEXT_DIM, lw=1)
        axg.annotate("", xy=(wires[-1]["x"] + 0.25, 0), xytext=(wires[-1]["x"] + 0.05, 0),
                     arrowprops=dict(arrowstyle="-|>", color=theme.ACCENT, lw=2))
        axg.set_aspect("equal")
        axg.set_xlabel("x / λ"); axg.set_ylabel("z / λ")
        axg.set_title(tr("Γεωμετρία & |I(z)|", "Geometry & |I(z)|"), color=theme.TEXT, fontsize=10)
        axg.grid(color=theme.GRID, alpha=0.25)

        th = np.linspace(0, 2 * np.pi, 361)
        # E-επίπεδο: φ=0/180 (x–z), H-επίπεδο: θ=90° (x–y)
        # E-επίπεδο: γωνία ψ από τον +x στο επίπεδο x–z  ⇒  θ = acos(sinψ), φ = 0 ή π
        thE = np.arccos(np.clip(np.sin(th), -1, 1))
        phE = np.where(np.cos(th) >= 0, 0.0, np.pi)
        UE = r.intensity(thE, phE)
        UH = r.intensity(np.full_like(th, np.pi / 2), th)
        Umax = max(UE.max(), UH.max())
        for ax, U, ttl in ((axe, UE, tr("E-επίπεδο (x–z)", "E-plane (x–z)")),
                           (axh, UH, tr("H-επίπεδο (x–y)", "H-plane (x–y)"))):
            db = np.clip(10 * np.log10(np.maximum(U / Umax, 1e-6)), -40, 0) + 40
            ax.plot(th, db, color=theme.ACCENT, lw=2)
            theme.fill(ax, th, db, color=theme.ACCENT, alpha=0.18)
            theme.style_polar(ax, ttl + " (dB+40)", 40)
        axe.set_theta_zero_location("E"); axe.set_theta_direction(1)
        axh.set_theta_zero_location("E"); axh.set_theta_direction(1)
        self.canvas.refresh()

        def hpbw(U):
            u = U / U.max(); i = int(np.argmax(u)); n = len(u)
            k1 = next((k for k in range(1, n) if u[(i + k) % n] < 0.5), None)
            k2 = next((k for k in range(1, n) if u[(i - k) % n] < 0.5), None)
            return (k1 + k2) * 360 / (n - 1) if k1 and k2 else float("nan")
        Z = m["Zin"]
        self.readout.setText(
            f"<b>{tr('Στοιχεία', 'Elements')}:</b> {len(wires)} &nbsp; <b>boom:</b> {wires[-1]['x'] - wires[0]['x']:.2f} λ<br>"
            f"<b>{tr('Κέρδος', 'Gain')} D₀:</b> {m['D_dBi']:.2f} dBi<br>"
            f"<b>F/B:</b> {m['FB_dB']:.1f} dB<br>"
            f"<b>Zin:</b> {Z.real:.1f} {'+' if Z.imag >= 0 else '−'} j{abs(Z.imag):.1f} Ω "
            f"({tr('αναδιπλ.', 'folded')} ≈ {4*Z.real:.0f} Ω)<br>"
            f"<b>HPBW E/H:</b> {hpbw(UE):.0f}° / {hpbw(UH):.0f}°")
