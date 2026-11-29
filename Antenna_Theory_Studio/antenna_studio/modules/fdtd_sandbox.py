"""
Προσομοίωση — 2D FDTD σε πραγματικό χρόνο: δείτε τα κύματα να φεύγουν από την
πηγή, να ανακλώνται σε ανακλαστήρες, να συμβάλλουν σε στοιχειοκεραία, να
περιθλώνται σε σχισμή. Εναλλακτική προβολή: χρονικός μέσος όρος E² (διάγραμμα).
"""

import numpy as np
from PySide6.QtCore import QTimer

from ..core.mpl_canvas import (MplCanvas, ModulePage, StyledNavToolbar, ispin, fslider, combo, button, check)
from ..core import theme, fdtd
from ..core.i18n import tr, LANG


class FDTDSandbox(ModulePage):
    TITLE = ("Προσομοίωση · FDTD 2D — ζωντανή διάδοση κυμάτων", "Simulation · 2D FDTD — live wave propagation")
    SUBTITLE = ("Εξισώσεις Maxwell στο πλέγμα Yee (TMz: Ez, Hx, Hy). Ό,τι βλέπετε είναι λύση — όχι κινούμενο σχέδιο. "
                "Τα όρια απορροφούν (στρώμα απωλειών), το γκρι είναι τέλειος αγωγός (PEC).",
                "Maxwell's equations on a Yee grid (TMz: Ez, Hx, Hy). What you see is a solution — not an "
                "animation. Boundaries absorb (lossy layer); grey is a perfect conductor (PEC).")

    def build_controls(self, form):
        self.sim = fdtd.FDTD2D()
        names = [tr(p[1], p[2]) for p in fdtd.PRESETS]
        self.preset = combo(form, tr("Σενάριο:", "Scenario:"), names, self._reset)
        self.N = ispin(form, tr("Στοιχεία (array):", "Elements (array):"), 1, 12, 4, self._reset)
        self.d = fslider(form, tr("Απόσταση d (array):", "Spacing d (array):"), 0.1, 1.5, 0.5, 2, " λ", self._reset, 140)
        self.beta = fslider(form, tr("Φάση β (array):", "Phase β (array):"), -180, 180, 0, 0, "°", self._reset, 72)
        self.h = fslider(form, tr("Ύψος h (έδαφος/γωνία):", "Height h (ground/corner):"), 0.1, 1.5, 0.25, 2, " λ", self._reset, 140)
        self.slit = fslider(form, tr("Πλάτος σχισμής:", "Slit width:"), 0.2, 6.0, 1.0, 1, " λ", self._reset, 58)
        self.speed = ispin(form, tr("Βήματα / καρέ:", "Steps / frame:"), 1, 40, 8)
        self.view = combo(form, tr("Προβολή:", "View:"),
                          [tr("Στιγμιαίο Ez", "Instantaneous Ez"), tr("Μέσο ⟨Ez²⟩ (διάγραμμα)", "Mean ⟨Ez²⟩ (pattern)")])
        self.run_btn = button(form, tr("⏯ Παύση / συνέχεια", "⏯ Pause / resume"), self._toggle)
        button(form, tr("↺ Επανεκκίνηση", "↺ Restart"), self._reset, secondary=True)
        self.readout = theme.readout_label()
        form.addRow(self.readout)
        self.add_theory(tr(
            "Δοκιμάστε: array με d=λ/2 και β=−180° ⇒ end-fire· d=λ ⇒ grating lobes· πηγή σε h=λ/4 πάνω από "
            "έδαφος ⇒ μέγιστο κάθετα (είδωλο −1)· παραβολή ⇒ επίπεδο κύμα· σχισμή μικρή vs μεγάλη ⇒ περίθλαση.",
            "Try: array with d=λ/2 and β=−180° ⇒ end-fire; d=λ ⇒ grating lobes; source h=λ/4 above "
            "ground ⇒ broadside maximum (image −1); parabola ⇒ plane wave; small vs large slit ⇒ diffraction."))
        self.timer = QTimer(self)
        self.timer.setInterval(33)
        self.timer.timeout.connect(self._tick)
        self.running = True
        self._frame = 0
        self._reset(build=False)

    def build_canvas(self):
        self.canvas = MplCanvas(nrows=1, ncols=2, projection=[None, "polar"], figsize=(10.5, 5.2))
        gs = self.canvas.fig.add_gridspec(1, 3)
        self.canvas.axes[0].set_subplotspec(gs[0, :2])
        self.canvas.axes[1].set_subplotspec(gs[0, 2])
        self.canvas_container.addWidget(StyledNavToolbar(self.canvas, self))
        self.canvas_container.addWidget(self.canvas)
        ax = self.canvas.axes[0]
        self.img = ax.imshow(self.sim.Ez.T, origin="lower", cmap="RdBu_r", vmin=-0.08, vmax=0.08,
                             interpolation="bilinear")
        self.pec_img = ax.imshow(np.ma.masked_where(~self.sim.pec.T, self.sim.pec.T), origin="lower",
                                 cmap=__import__("matplotlib").colors.ListedColormap(["#8a8f99"]),
                                 vmin=0, vmax=1, alpha=1.0)
        n = self.sim.npml
        ax.add_patch(__import__("matplotlib").patches.Rectangle((n, n), self.sim.nx - 2 * n, self.sim.ny - 2 * n,
                                                                   fill=False, ec=theme.GRID, ls="--", lw=0.8))
        ax.set_xticks([]); ax.set_yticks([])
        self.title = ax.set_title("", color=theme.TEXT, fontsize=10)
        self.ring, = self.canvas.axes[1].plot([], [], color=theme.ACCENT, lw=2)
        theme.style_polar(self.canvas.axes[1], tr("⟨Ez²⟩ σε κύκλο", "⟨Ez²⟩ on a ring"), 1.05)
        self.canvas.axes[1].set_theta_zero_location("E"); self.canvas.axes[1].set_theta_direction(1)

    def _reset(self, build=True):
        key = fdtd.PRESETS[self.preset.currentIndex()][0]
        self.sim.setup(key, N=self.N.value(), d_lam=self.d.value(), beta_deg=self.beta.value(),
                       h_lam=self.h.value(), slit_lam=self.slit.value())
        self._frame = 0
        if hasattr(self, "pec_img"):
            self.pec_img.set_data(np.ma.masked_where(~self.sim.pec.T, self.sim.pec.T))
        if build:
            self.update_plot()

    def _toggle(self):
        self.running = not self.running
        if self.running:
            self.timer.start()
        else:
            self.timer.stop()

    def showEvent(self, e):
        super().showEvent(e)
        if self.running:
            self.timer.start()

    def hideEvent(self, e):
        super().hideEvent(e)
        self.timer.stop()

    def _tick(self):
        self.sim.step(self.speed.value())
        self._frame += 1
        self.update_plot()

    def update_plot(self):
        if not hasattr(self, "img"):
            return
        mean = self.view.currentIndex() == 1
        if mean:
            A = np.sqrt(self.sim.avg)
            self.img.set_cmap("inferno")
            self.img.set_clim(0, max(np.percentile(A, 99.5), 1e-6))
            self.img.set_data(A.T)
        else:
            self.img.set_cmap("RdBu_r")
            s = max(np.percentile(np.abs(self.sim.Ez), 99.5), 1e-4)
            self.img.set_clim(-s, s)
            self.img.set_data(self.sim.Ez.T)
        t_periods = self.sim.t * self.sim.S / self.sim.ppw
        self.title.set_text(f"t = {t_periods:.1f} T   ({self.sim.nx}×{self.sim.ny}, λ = {self.sim.ppw} "
                            + tr("κελιά", "cells") + ")")
        if self._frame % 10 == 0:
            ang, p = self.sim.far_ring_pattern()
            self.ring.set_data(np.append(ang, ang[0]), np.append(p, p[0]))
            key = fdtd.PRESETS[self.preset.currentIndex()][0]
            self.readout.setText(
                f"<b>{tr('Σενάριο', 'Scenario')}:</b> {key}<br>"
                f"<b>t:</b> {t_periods:.1f} {tr('περίοδοι', 'periods')}<br>"
                f"<b>{tr('Μέγιστο ⟨Ez²⟩ στον κύκλο', 'Ring ⟨Ez²⟩ maximum')}:</b> {np.degrees(ang[np.argmax(p)]):.0f}°<br>"
                f"<span style='color:{theme.TEXT_DIM}'>"
                + tr("Το διάγραμμα σταθεροποιείται μετά από ~15 περιόδους.", "The pattern settles after ~15 periods.")
                + "</span>")
        self.canvas.draw_idle()
