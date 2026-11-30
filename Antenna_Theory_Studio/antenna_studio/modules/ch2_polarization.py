"""
Κεφ. 2 — Πόλωση (§2.8): ζωντανή έλλειψη πόλωσης από Ex, Ey, Δφ.
Βελτιστοποιημένο in-place animation (set_data / set_data_3d χωρίς ax.clear)
+ αυτόματη παύση όταν η σελίδα δεν είναι ορατή (μηδενικό background CPU!).
"""

import numpy as np
from PySide6.QtCore import QTimer

from ..core.mpl_canvas import MplCanvas, ModulePage, StyledNavToolbar, labeled_slider
from ..core import theme
from ..core import formulas as F


class Chapter2Polarization(ModulePage):
    TITLE = "Κεφ. 2 · Πόλωση — Ζωντανή Έλλειψη & Φορά Περιστροφής"
    SUBTITLE = ("E = x̂·E_x + ŷ·E_y·e^{jΔφ}.  Διάδοση +ẑ (σύμβαση Balanis/IEEE): "
                "Δφ>0 ⇒ LH/CCW,  Δφ<0 ⇒ RH/CW.")

    def build_controls(self, form):
        self.t = 0.0
        self._artists_ready = False
        self.ex_slider, _ = labeled_slider(
            form, "E_x0:", 0, 100, 100, scale=0.01, fmt="{:.2f}",
            on_change=lambda v: self.update_plot())
        self.ey_slider, _ = labeled_slider(
            form, "E_y0:", 0, 100, 100, scale=0.01, fmt="{:.2f}",
            on_change=lambda v: self.update_plot())
        self.dphi_slider, _ = labeled_slider(
            form, "Δφ = φ_y − φ_x:", -180, 180, 90, fmt="{}", suffix="°",
            on_change=lambda v: self.update_plot())

        self.readout = theme.readout_label()
        form.addRow(self.readout)

        self.add_theory(
            "<b>Γραμμική:</b> Δφ=0°/±180° ή μία συνιστώσα 0.<br>"
            "<b>Κυκλική:</b> ίσα πλάτη & Δφ=±90°.<br>"
            "<b>Ελλειπτική:</b> κάθε άλλη.  AR=∞(γραμμ.) … 1(κυκλ.).")

        self.timer = QTimer(self)
        self.timer.setInterval(33)
        self.timer.timeout.connect(self._tick)

    def build_canvas(self):
        self.canvas = MplCanvas(nrows=1, ncols=2,
                                projection=[None, "3d"], figsize=(8.6, 5.0))
        self.canvas_container.addWidget(StyledNavToolbar(self.canvas, self))
        self.canvas_container.addWidget(self.canvas)

    def showEvent(self, e):
        super().showEvent(e)
        self.timer.start()

    def hideEvent(self, e):
        super().hideEvent(e)
        self.timer.stop()

    def _tick(self):
        """Ενημερώνει in-place μόνο το διάνυσμα E και την 3D έλικα (5× ταχύτερο!)."""
        if not self._artists_ready:
            return
        self.t += 0.11
        Ex0, Ey0, dphi = self._params
        ex_now = Ex0 * np.cos(self.t)
        ey_now = Ey0 * np.cos(self.t + dphi)
        self._vec_line.set_data([0.0, ex_now], [0.0, ey_now])
        self._vec_tip.set_data([ex_now], [ey_now])
        x = Ex0 * np.cos(self._z3 - self.t)
        y = Ey0 * np.cos(self._z3 - self.t + dphi)
        self._helix3d.set_data_3d(x, y, self._z3)
        self.canvas.draw_idle()

    def update_plot(self):
        if not hasattr(self, "canvas"):
            return
        Ex0 = self.ex_slider.value() / 100.0
        Ey0 = self.ey_slider.value() / 100.0
        dphi = np.radians(self.dphi_slider.value())
        self._params = (Ex0, Ey0, dphi)

        wt = np.linspace(0, 2 * np.pi, 320)
        Ex = Ex0 * np.cos(wt)
        Ey = Ey0 * np.cos(wt + dphi)

        ax = self.canvas.axes[0]
        ax.clear()
        lim = max(Ex0, Ey0, 0.2) * 1.3
        ax.plot(Ex, Ey, color=theme.ACCENT, lw=2)
        ex_now = Ex0 * np.cos(self.t)
        ey_now = Ey0 * np.cos(self.t + dphi)
        self._vec_line, = ax.plot([0.0, ex_now], [0.0, ey_now], color=theme.ACCENT3, lw=2.5)
        self._vec_tip, = ax.plot([ex_now], [ey_now], "o", color=theme.ACCENT3, ms=8)
        ax.axhline(0, color=theme.GRID, lw=1)
        ax.axvline(0, color=theme.GRID, lw=1)

        AR, OA, OB = F.axial_ratio(Ex0, Ey0, dphi)
        tau = F.tilt_angle(Ex0, Ey0, dphi)
        if np.isfinite(OA) and OA > 0:
            ax.plot([-OA * np.cos(tau), OA * np.cos(tau)],
                    [-OA * np.sin(tau), OA * np.sin(tau)],
                    color=theme.ACCENT2, lw=1.4, ls="--")
        ax.set_xlim(-lim, lim); ax.set_ylim(-lim, lim)
        ax.set_aspect("equal")
        ax.set_xlabel("E_x"); ax.set_ylabel("E_y")
        ax.set_title("Έλλειψη πόλωσης (επίπεδο ⊥ διάδοσης)")
        ax.grid(color=theme.GRID, alpha=0.3)

        ax3 = self.canvas.axes[1]
        ax3.clear()
        self._z3 = np.linspace(0, 4 * np.pi, 220)
        x = Ex0 * np.cos(self._z3 - self.t)
        y = Ey0 * np.cos(self._z3 - self.t + dphi)
        self._helix3d, = ax3.plot(x, y, self._z3, color=theme.ACCENT, lw=2)
        ax3.plot(Ex, Ey, np.zeros_like(Ex), color=theme.ACCENT3, lw=1, alpha=0.4)
        ax3.plot([0, 0], [0, 0], [0, 4 * np.pi], color=theme.GRID, lw=1)
        ax3.set_xlim(-1.2, 1.2); ax3.set_ylim(-1.2, 1.2); ax3.set_zlim(0, 4 * np.pi)
        ax3.set_title("Διάδοση κύματος +ẑ")
        ax3.set_axis_off()
        self._artists_ready = True
        self.canvas.refresh()

        kind, sense = F.classify_polarization(Ex0, Ey0, dphi)
        ar_txt = "∞" if not np.isfinite(AR) else f"{AR:.3f}"
        color = (theme.GOOD if "Κυκλική" in kind else
                 theme.ACCENT2 if "Ελλειπτική" in kind else theme.ACCENT4)
        self.readout.setText(
            f"<b style='color:{color}'>{kind}</b><br>"
            f"<b>Φορά:</b> {sense}<br>"
            f"<b>Axial Ratio:</b> {ar_txt} "
            f"({'∞ dB' if not np.isfinite(AR) else f'{20*np.log10(AR):.2f} dB'})<br>"
            f"<b>Γωνία κλίσης τ:</b> {np.degrees(tau):.1f}°")
