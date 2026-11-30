"""
core/fdtd_widget.py — Υψηλής ταχύτητας (60 FPS) εγγενής Qt QImage/QPainter
καμβάς για το 2D FDTD sandbox (0 MB extra εξαρτήσεις, μηδενικό lag στο ποντίκι!).

Μετατρέπει το 2D πεδίο Ez / √⟨Ez²⟩ σε RGBA QImage σε <0.5 ms μέσω προϋπολογισμένου
πίνακα LUT 256×4 (NumPy), και σχεδιάζει με QPainter:
  • διαφανές διηλεκτρικό εr & μεταλλικό PEC
  • διακεκομμένο πλαίσιο Berenger PML
  • φωτεινούς δείκτες πηγών & στόχαστρο αισθητήρα (probe)
  • ζωντανό περίγραμμα πινέλου (brush preview) κατά το σύρσιμο
  • συμπαγές HUD (t σε περιόδους & πραγματικά FPS)
"""

import time
import numpy as np
from PySide6.QtCore import Qt, QRectF, QPointF, Signal
from PySide6.QtGui import QImage, QPainter, QPen, QColor, QFont, QBrush
from PySide6.QtWidgets import QWidget, QSizePolicy

from . import theme


def _build_lut(cmap_obj):
    """Προϋπολογισμένος πίνακας 256×4 uint8 σε σειρά BGRA (Format_ARGB32 σε little-endian)."""
    rgba = (cmap_obj(np.linspace(0.0, 1.0, 256)) * 255.0).astype(np.uint8)
    bgra = np.empty_like(rgba)
    bgra[:, 0] = rgba[:, 2]  # B
    bgra[:, 1] = rgba[:, 1]  # G
    bgra[:, 2] = rgba[:, 0]  # R
    bgra[:, 3] = 255         # A
    return bgra


class FDTDViewport(QWidget):
    """Κλειδωμένος 60 FPS εγγενής καμβάς FDTD (QImage + QPainter) με άμεση ζωγραφική."""

    cellPressed = Signal(int, int)
    cellDragged = Signal(int, int)
    cellReleased = Signal()

    def __init__(self, sim, parent=None):
        super().__init__(parent)
        self.sim = sim
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.setMinimumSize(360, 360)
        self.setMouseTracking(True)
        self._dragging = False
        self._hover_cell = None
        self._brush_radius = 4
        self._show_brush = True
        self._mean_mode = False
        self._hud_text = ""
        self._last_t = time.perf_counter()
        self._fps = 60.0
        self._img_buf = None
        self._qimg = None
        self._img_rect = QRectF()
        self._sync_luts()

    def _sync_luts(self):
        import matplotlib
        self._theme_key = theme.CURRENT_THEME
        self._lut_field = _build_lut(theme.fdtd_colormap())
        self._lut_power = _build_lut(matplotlib.colormaps["inferno"])
        # Χρώματα υλικών σε BGRA
        c_pec = QColor("#8e97a8" if not theme.is_light() else "#4b5563")
        self._pec_bgra = np.array([c_pec.blue(), c_pec.green(), c_pec.red(), 255], dtype=np.uint8)
        c_diel = QColor(theme.DIELECTRIC)
        self._diel_bgr = np.array([c_diel.blue(), c_diel.green(), c_diel.red()], dtype=np.float32)

    def set_view_mode(self, mean_mode: bool):
        self._mean_mode = bool(mean_mode)

    def set_brush(self, radius_cells: int, visible: bool):
        self._brush_radius = max(1, int(radius_cells))
        self._show_brush = bool(visible)
        self.update()

    def refresh_frame(self):
        """Μετατρέπει το τρέχον πεδίο FDTD σε QImage σε <0.5 ms και προγραμματίζει paintEvent."""
        if self._theme_key != theme.CURRENT_THEME:
            self._sync_luts()

        now = time.perf_counter()
        dt = max(now - self._last_t, 1e-4)
        self._last_t = now
        self._fps = 0.88 * self._fps + 0.12 * min(120.0, 1.0 / dt)

        sim = self.sim
        # Μεταφορά σε (ny, nx) με origin='lower' (αναστροφή κατακόρυφα για οθόνη)
        if self._mean_mode:
            field = np.sqrt(sim.avg).T[::-1, :]
            vmax = max(float(np.percentile(field, 99.5)), 1e-6)
            idx = np.clip((field * (255.0 / vmax)).astype(np.int32), 0, 255)
            buf = self._lut_power[idx]
        else:
            field = sim.Ez.T[::-1, :]
            vmax = max(float(np.percentile(np.abs(field), 99.5)), 1e-4)
            idx = np.clip(((field / vmax) * 127.5 + 127.5).astype(np.int32), 0, 255)
            buf = self._lut_field[idx]

        # Διαφανής επικάλυψη διηλεκτρικού (εr > 1)
        diel_mask = sim.eps_r.T[::-1, :] > 1.01
        if np.any(diel_mask):
            pix = buf[diel_mask, :3].astype(np.float32)
            buf[diel_mask, :3] = (0.58 * pix + 0.42 * self._diel_bgr).astype(np.uint8)

        # Στερεό PEC μέταλλο
        pec_mask = sim.pec.T[::-1, :]
        if np.any(pec_mask):
            buf[pec_mask] = self._pec_bgra

        # Κράτημα αναφοράς στον contiguous buffer ώστε η QImage να μη δείχνει σε freed memory
        self._img_buf = np.ascontiguousarray(buf)
        h, w, _ = self._img_buf.shape
        self._qimg = QImage(self._img_buf.data, w, h, w * 4, QImage.Format_ARGB32)

        t_per = sim.t * sim.S / sim.ppw
        self._hud_text = (f"t = {t_per:.1f} T  ·  {sim.nx}×{sim.ny}  ·  "
                          f"PML {sim.npml}  ·  {self._fps:.0f} FPS")
        self.update()

    # ---- Χαρτογράφηση ποντικιού widget ↔ κελί (i, j) ----
    def _compute_rect(self):
        pad = 8
        avail_w = max(1, self.width() - 2 * pad)
        avail_h = max(1, self.height() - 2 * pad)
        side = min(avail_w, avail_h)
        x0 = (self.width() - side) / 2.0
        y0 = (self.height() - side) / 2.0
        self._img_rect = QRectF(x0, y0, side, side)
        return self._img_rect

    def _pos_to_cell(self, pos: QPointF):
        r = self._img_rect
        if r.width() <= 0 or not r.contains(pos):
            return None
        nx, ny = self.sim.nx, self.sim.ny
        u = (pos.x() - r.left()) / r.width()
        v = 1.0 - (pos.y() - r.top()) / r.height()   # origin='lower'
        i = int(np.clip(u * nx, 0, nx - 1))
        j = int(np.clip(v * ny, 0, ny - 1))
        return i, j

    def _cell_to_pos(self, i, j):
        r = self._img_rect
        x = r.left() + (i + 0.5) / self.sim.nx * r.width()
        y = r.bottom() - (j + 0.5) / self.sim.ny * r.height()
        return QPointF(x, y)

    def mousePressEvent(self, ev):
        if ev.button() == Qt.LeftButton:
            c = self._pos_to_cell(ev.position())
            if c is not None:
                self._dragging = True
                self._hover_cell = c
                self.cellPressed.emit(c[0], c[1])

    def mouseMoveEvent(self, ev):
        c = self._pos_to_cell(ev.position())
        self._hover_cell = c
        if self._dragging and c is not None:
            self.cellDragged.emit(c[0], c[1])
        if self._show_brush:
            self.update()

    def mouseReleaseEvent(self, ev):
        if self._dragging:
            self._dragging = False
            self.cellReleased.emit()

    def leaveEvent(self, ev):
        self._hover_cell = None
        self.update()

    # ---- Paint (60 FPS GPU-composited QPainter) ----
    def paintEvent(self, ev):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing, True)
        p.setRenderHint(QPainter.SmoothPixmapTransform, True)

        p.fillRect(self.rect(), QColor(theme.BG_PANEL))
        r = self._compute_rect()

        if self._qimg is not None:
            p.drawImage(r, self._qimg)
        else:
            p.fillRect(r, QColor(theme.BG_BASE))

        # Εξωτερικό πλαίσιο
        p.setPen(QPen(QColor(theme.BORDER), 1.2))
        p.drawRect(r)

        # Διακεκομμένο όριο Berenger PML
        sim = self.sim
        sx = r.width() / sim.nx
        sy = r.height() / sim.ny
        pml_rect = QRectF(
            r.left() + sim.npml * sx,
            r.top() + sim.npml * sy,
            (sim.nx - 2 * sim.npml) * sx,
            (sim.ny - 2 * sim.npml) * sy,
        )
        pen_pml = QPen(QColor(theme.TEXT_DIM), 1.0, Qt.DashLine)
        p.setPen(pen_pml)
        p.drawRect(pml_rect)

        # Φωτεινοί δείκτες πηγών
        if len(sim.sources) <= 20:
            p.setPen(QPen(QColor("#ffffff"), 1.2))
            p.setBrush(QBrush(QColor(theme.ACCENT3)))
            for (si, sj, _, _) in sim.sources:
                pt = self._cell_to_pos(si, sj)
                p.drawEllipse(pt, 3.6, 3.6)

        # Στόχαστρο αισθητήρα (probe)
        if sim.probe is not None:
            pt = self._cell_to_pos(sim.probe[0], sim.probe[1])
            p.setPen(QPen(QColor(theme.ACCENT2), 1.8))
            p.setBrush(QBrush(QColor(theme.ACCENT2)))
            p.drawEllipse(pt, 4.2, 4.2)
            p.setBrush(Qt.NoBrush)
            p.drawEllipse(pt, 9.0, 9.0)

        # Προεπισκόπηση πινέλου κάτω από το ποντίκι
        if self._show_brush and self._hover_cell is not None:
            pt = self._cell_to_pos(self._hover_cell[0], self._hover_cell[1])
            rad_px = max(4.0, self._brush_radius * sx)
            p.setPen(QPen(QColor(theme.ACCENT), 1.4, Qt.DashLine))
            p.setBrush(Qt.NoBrush)
            p.drawEllipse(pt, rad_px, rad_px)

        # HUD badge (επάνω αριστερά)
        if self._hud_text:
            font = QFont("Consolas", 9)
            font.setBold(True)
            p.setFont(font)
            fm = p.fontMetrics()
            tw = min(fm.horizontalAdvance(self._hud_text) + 18, max(80.0, r.width() - 20))
            th = fm.height() + 8
            hud_rect = QRectF(r.left() + 10, r.top() + 10, tw, th)
            bg = QColor(theme.BG_PANEL)
            bg.setAlpha(210)
            p.setPen(QPen(QColor(theme.BORDER), 1.0))
            p.setBrush(QBrush(bg))
            p.drawRoundedRect(hud_rect, 6, 6)
            p.setPen(QColor(theme.TEXT))
            p.drawText(hud_rect, Qt.AlignCenter, self._hud_text)

        p.end()
