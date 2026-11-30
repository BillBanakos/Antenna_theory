"""
Προσομοίωση — Υψηλής ταχύτητας (60 FPS) Διαδραστικό 2D FDTD (Berenger PML + Διηλεκτρικά):
  • Εγγενής Qt QImage/QPainter καμβάς (κλειδωμένα 60 FPS & άμεση ζωγραφική με ποντίκι!)
  • Ζωγράφισε PEC αγωγούς, διηλεκτρικά (εr), σβήσιμο, πηγές ή αισθητήρα πεδίου
  • Διέγερση CW (ημίτονο) ή Ευρυζωνικός Παλμός Gauss (wavepacket)
  • Πολικό διάγραμμα ⟨Ez²⟩ & ζωντανή κυματομορφή αισθητήρα Ez(t)
"""

import numpy as np
from PySide6.QtCore import Qt, QTimer
from PySide6.QtWidgets import QSplitter

from ..core.mpl_canvas import (MplCanvas, ModulePage, StyledNavToolbar, ispin, fslider, dspin,
                               combo, button_row, set_row_visible)
from ..core.fdtd_widget import FDTDViewport
from ..core import theme, fdtd
from ..core.i18n import tr


class FDTDSandbox(ModulePage):
    TITLE = ("Προσομοίωση · Διαδραστικό FDTD 2D (60 FPS · PML & Διηλεκτρικά)",
             "Simulation · Interactive 2D FDTD (60 FPS · PML & Dielectrics)")
    SUBTITLE = ("Εξισώσεις Maxwell (TMz) με Berenger PML & διηλεκτρικά εr σε εγγενή Qt 60 FPS καμβά. "
                "Σύρε το ποντίκι για να ζωγραφίσεις αγωγούς PEC, διηλεκτρικούς φακούς, πηγές ή αισθητήρα!",
                "Maxwell's equations (TMz) with Berenger PML & dielectrics on a native 60 FPS Qt canvas. "
                "Drag to paint PEC walls, dielectric lenses, drop sources, or move the field probe!")
    SHOW_SKETCH = False

    TOOLS = [
        ("Κανένα (μόνο προβολή)", "None (view only)"),
        ("✏ Ζωγραφική PEC (μέταλλο)", "✏ Paint PEC (metal)"),
        ("✏ Ζωγραφική Διηλεκτρικού (εr)", "✏ Paint Dielectric (εr)"),
        ("⌫ Σβήσιμο υλικού", "⌫ Erase material"),
        ("⚡ Προσθήκη πηγής", "⚡ Add point source"),
        ("📍 Μετακίνηση αισθητήρα (probe)", "📍 Move field probe"),
    ]

    def build_controls(self, form):
        self.sim = fdtd.FDTD2D(nx=240, ny=240, ppw=18, npml=22)
        names = [tr(p[1], p[2]) for p in fdtd.PRESETS]
        self.preset = combo(form, tr("Σενάριο:", "Scenario:"), names, self._reset)
        self.excit = combo(form, tr("Διέγερση:", "Excitation:"),
                           [tr("Ημίτονο (CW)", "Sine wave (CW)"),
                            tr("Παλμός Gauss (wideband)", "Gaussian pulse (wideband)")], self._reset)
        self.tool = combo(form, tr("Εργαλείο ποντικιού:", "Mouse tool:"),
                          [tr(*t) for t in self.TOOLS], self._sync_brush, index=1)
        self.brush = ispin(form, tr("Μέγεθος πινέλου:", "Brush radius:"), 1, 14, 4, self._sync_brush)
        self.eps_paint = dspin(form, tr("Διηλεκτρικό εr:", "Dielectric εr:"), 1.5, 16.0, 4.0, 0.5, 1)
        self.N = ispin(form, tr("Στοιχεία (array):", "Elements (array):"), 1, 12, 4, self._reset)
        self.d = fslider(form, tr("Απόσταση d (array):", "Spacing d (array):"), 0.1, 1.5, 0.5, 2, " λ", self._reset, 140)
        self.beta = fslider(form, tr("Φάση β (array):", "Phase β (array):"), -180, 180, 0, 0, "°", self._reset, 72)
        self.h = fslider(form, tr("Ύψος h (έδαφος/γωνία):", "Height h (ground/corner):"), 0.1, 1.5, 0.25, 2, " λ", self._reset, 140)
        self.slit = fslider(form, tr("Πλάτος σχισμής:", "Slit width:"), 0.2, 6.0, 1.0, 1, " λ", self._reset, 58)
        self.speed = ispin(form, tr("Βήματα / καρέ:", "Steps / frame:"), 1, 20, 4)
        self.view = combo(form, tr("Προβολή:", "View:"),
                          [tr("Στιγμιαίο Ez", "Instantaneous Ez"), tr("Μέσο ⟨Ez²⟩ (ισχύς)", "Mean ⟨Ez²⟩ (power)")],
                          self._view_changed)
        self.run_btn, _ = button_row(form, [
            (tr("⏯ Παύση", "⏯ Pause"), self._toggle, False),
            (tr("↺ Επανεκκ.", "↺ Reset"), self._reset, True),
        ])
        self.readout = theme.readout_label()
        form.addRow(self.readout)
        self.add_theory(tr(
            "• <b>Δοκίμασε:</b> σενάριο «Διηλεκτρικός φακός» με «Παλμός Gauss» για να δεις την επιβράδυνση "
            "v = c/√εr και την εστίαση του κυματοπακέτου!<br>"
            "• Ζωγράφισε δικούς σου ανακλαστήρες ή φακούς απευθείας στον 60 FPS καμβά.",
            "• <b>Try:</b> “Dielectric lens” with “Gaussian pulse” to watch wave slowing v = c/√εr "
            "and wavepacket focusing!<br>"
            "• Paint custom reflectors or lenses directly on the 60 FPS canvas."))

        self.timer = QTimer(self)
        self.timer.setInterval(16)   # ~60 FPS native Qt refresh!
        self.timer.timeout.connect(self._tick)
        self.running = True
        self._frame = 0
        self._reset(build=False)

    def build_canvas(self):
        split = QSplitter(Qt.Horizontal)
        split.setHandleWidth(5)

        # Αριστερά: Εγγενής 60 FPS QImage/QPainter καμβάς FDTD
        self.viewport = FDTDViewport(self.sim, self)
        self.viewport.cellPressed.connect(self._on_cell_press)
        self.viewport.cellDragged.connect(self._on_cell_drag)
        split.addWidget(self.viewport)

        # Δεξιά: Πολικό διάγραμμα + Κυματομορφή αισθητήρα (ενημερώνονται ~8 Hz ώστε να μη φρενάρουν!)
        self.canvas = MplCanvas(nrows=2, ncols=1, projection=["polar", None],
                                figsize=(3.8, 5.6), fast_layout=False)
        self.canvas.fig.subplots_adjust(left=0.16, right=0.94, top=0.93, bottom=0.09, hspace=0.38)
        ax_p, ax_w = self.canvas.axes
        self.ring, = ax_p.plot([], [], color=theme.ACCENT, lw=2)
        theme.style_polar(ax_p, tr("⟨Ez²⟩ σε κύκλο", "⟨Ez²⟩ on a ring"), 1.05)
        ax_p.set_theta_zero_location("E"); ax_p.set_theta_direction(1)

        self.wave_line, = ax_w.plot([], [], color=theme.ACCENT2, lw=1.6)
        ax_w.set_title(tr("Αισθητήρας Ez(t)", "Probe Ez(t)"), color=theme.TEXT, fontsize=9.5)
        ax_w.set_xlabel("t (steps)", fontsize=8.5); ax_w.grid(color=theme.GRID, alpha=0.35)
        split.addWidget(self.canvas)

        split.setStretchFactor(0, 3)
        split.setStretchFactor(1, 2)
        split.setSizes([640, 360])
        self.canvas_container.addWidget(split, stretch=1)
        self._sync_brush()

    def _sync_visibility(self):
        """Δείχνει ΜΟΝΟ τα controls που επηρεάζουν το ενεργό σενάριο & εργαλείο ποντικιού."""
        key = fdtd.PRESETS[self.preset.currentIndex()][0]
        tool = self.tool.currentIndex()
        f = self.control_form
        is_arr = (key == "array")
        for c in (self.N, self.d, self.beta):
            set_row_visible(f, c, is_arr)
        set_row_visible(f, self.h, key in ("ground", "corner"))
        set_row_visible(f, self.slit, key == "slit")
        set_row_visible(f, self.brush, tool in (1, 2, 3))
        set_row_visible(f, self.eps_paint, tool == 2)

    def _sync_brush(self):
        self._sync_visibility()
        if hasattr(self, "viewport"):
            t = self.tool.currentIndex()
            self.viewport.set_brush(self.brush.value(), visible=(t in (1, 2, 3)))

    def _view_changed(self):
        if hasattr(self, "viewport"):
            self.viewport.set_view_mode(self.view.currentIndex() == 1)
            self.viewport.refresh_frame()

    def _apply_cell(self, i, j):
        t = self.tool.currentIndex()
        if t == 1:
            self.sim.paint_disk(i, j, self.brush.value(), "pec")
        elif t == 2:
            self.sim.paint_disk(i, j, self.brush.value(), "dielectric", self.eps_paint.value())
        elif t == 3:
            self.sim.paint_disk(i, j, self.brush.value(), "erase")
        elif t == 4:
            self.sim.add_source(i, j)
        elif t == 5:
            self.sim.set_probe(i, j)
        self.viewport.refresh_frame()

    def _on_cell_press(self, i, j):
        if self.tool.currentIndex() != 0:
            self._apply_cell(i, j)

    def _on_cell_drag(self, i, j):
        if self.tool.currentIndex() in (1, 2, 3, 5):
            self._apply_cell(i, j)

    def _sync_overlays(self):
        if hasattr(self, "viewport"):
            self.viewport.refresh_frame()

    def _reset(self, build=True):
        key = fdtd.PRESETS[self.preset.currentIndex()][0]
        exc = "pulse" if self.excit.currentIndex() == 1 else "cw"
        self.sim.setup(key, N=self.N.value(), d_lam=self.d.value(), beta_deg=self.beta.value(),
                       h_lam=self.h.value(), slit_lam=self.slit.value(), excitation=exc)
        self._frame = 0
        self._sync_visibility()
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
        # Γρήγορη 60 FPS ενημέρωση ΜΟΝΟ του εγγενούς QImage καμβά
        self.viewport.refresh_frame()
        # Τα δευτερεύοντα γραφήματα Matplotlib (Polar + Probe) ενημερώνονται κάθε 8 καρέ (~7.5 Hz)
        if self._frame % 8 == 0:
            self._update_side_charts()

    def _update_side_charts(self):
        if not hasattr(self, "ring"):
            return
        ang, p = self.sim.far_ring_pattern()
        self.ring.set_data(np.append(ang, ang[0]), np.append(p, p[0]))
        if self.sim.probe_hist:
            y = np.array(self.sim.probe_hist)
            self.wave_line.set_data(np.arange(len(y)), y)
            ax_w = self.canvas.axes[1]
            ax_w.set_xlim(0, max(len(y), 40))
            ym = max(float(np.max(np.abs(y))) * 1.15, 1e-3)
            ax_w.set_ylim(-ym, ym)
        self.canvas.draw_idle()

        t_periods = self.sim.t * self.sim.S / self.sim.ppw
        key = fdtd.PRESETS[self.preset.currentIndex()][0]
        self.readout.setText(
            f"<b>{tr('Σενάριο', 'Scenario')}:</b> {key} ({self.sim.excitation.upper()})<br>"
            f"<b>t:</b> {t_periods:.1f} T &nbsp; <b>{tr('Μέγιστο', 'Ring max')}:</b> {np.degrees(ang[np.argmax(p)]):.0f}°<br>"
            f"<b>{tr('Πηγές', 'Sources')}:</b> {len(self.sim.sources)} · <b>PEC:</b> {int(self.sim.pec.sum())} px")
        self._sync_kpi_strip()

    def update_plot(self):
        if not hasattr(self, "viewport"):
            return
        self.viewport.set_view_mode(self.view.currentIndex() == 1)
        self.viewport.refresh_frame()
        self._update_side_charts()
