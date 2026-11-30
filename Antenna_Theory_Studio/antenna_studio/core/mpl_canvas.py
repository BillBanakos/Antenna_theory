"""
core/mpl_canvas.py
==================
Πυρήνας διεπαφής για matplotlib μέσα σε PySide6 + ModulePage με σχεδίαση
επαγγελματικού επιπέδου (RF instrument studio):
  • Μηδενικό οριζόντιο clipping (WrapAllRows + Expanding inputs + eliding combos)
  • Σύγχρονη κεφαλίδα με Chapter Pill Badge
  • Top KPI Telemetry Strip (ζωντανά badges με monospace αριθμούς πάνω από τα γραφήματα)
  • Αναδιπλούμενη κάρτα Θεωρίας & Τύπων
  • Ενσωματωμένη κάρτα Φυσικής Όψης Κεραίας (Live Antenna Sketch) με μεγέθυνση
  • Μοντέρνα μίνιμαλ μπάρα εργαλείων γραφήματος (Home / Pan / Zoom / Save + coords)
  • Αυτόματη ισορροπημένη διάταξη 2 γραμμών για 3-plot καμβάδες (τέλος στα στενά subplots!)
"""

import html as _html
import re
import warnings

import numpy as np
import matplotlib
matplotlib.use("QtAgg")
matplotlib.rcParams["figure.dpi"] = 100
matplotlib.rcParams["savefig.dpi"] = 200
matplotlib.rcParams["path.simplify"] = True
matplotlib.rcParams["path.simplify_threshold"] = 0.5
matplotlib.rcParams["agg.path.chunksize"] = 10000

from matplotlib.figure import Figure
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.backends.backend_qtagg import NavigationToolbar2QT as _BaseNavToolbar

from PySide6.QtWidgets import (QWidget, QHBoxLayout, QVBoxLayout, QScrollArea,
                               QSlider, QLabel, QComboBox, QFormLayout, QSizePolicy,
                               QSplitter, QFrame, QPushButton, QAbstractSpinBox)
from PySide6.QtCore import Qt, QTimer

from . import theme
from . import i18n
from . import guides


class MplCanvas(FigureCanvas):
    """Γρήγορος καμβάς matplotlib με αυτόματη ισορροπημένη διάταξη & Dark/Light στυλ."""

    def __init__(self, nrows=1, ncols=1, projection=None, figsize=(7.2, 5.4),
                 fast_layout=True, layout_mode="auto"):
        self.fig = Figure(figsize=figsize, tight_layout=not fast_layout)
        super().__init__(self.fig)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self._fast_layout = fast_layout
        self._layout_done = False
        self._resize_timer = QTimer(self)
        self._resize_timer.setSingleShot(True)
        self._resize_timer.setInterval(75)
        self._resize_timer.timeout.connect(self._apply_layout)
        self.axes = []

        projs = (list(projection) if isinstance(projection, (list, tuple))
                 else [projection] * (nrows * ncols))

        # Ισορροπημένη διάταξη 2×2 για 3-plot καμβάδες (αποφεύγει τα στενά "μακαρόνια" 1×3!)
        if nrows == 1 and ncols == 3 and layout_mode != "row":
            mode = layout_mode
            if mode == "auto":
                if projs[1] == "polar" and projs[2] == "polar":
                    mode = "left_tall"
                elif projs[0] == "3d" or projs[1] == "polar":
                    mode = "bottom_wide"
                elif projs[2] == "polar":
                    mode = "right_tall"
                else:
                    mode = "left_tall"

            if mode == "left_tall":
                gs = self.fig.add_gridspec(2, 2, width_ratios=[1.02, 1.15], height_ratios=[1.0, 1.0])
                specs = [gs[:, 0], gs[0, 1], gs[1, 1]]
            elif mode == "right_tall":
                gs = self.fig.add_gridspec(2, 2, width_ratios=[1.22, 1.0], height_ratios=[1.0, 1.0])
                specs = [gs[0, 0], gs[1, 0], gs[:, 1]]
            elif mode == "top_wide":
                gs = self.fig.add_gridspec(2, 2, height_ratios=[1.05, 1.0])
                specs = [gs[0, :], gs[1, 0], gs[1, 1]]
            else:  # bottom_wide
                gs = self.fig.add_gridspec(2, 2, height_ratios=[1.12, 1.0])
                specs = [gs[0, 0], gs[0, 1], gs[1, :]]

            for sp, pr in zip(specs, projs):
                self.axes.append(self.fig.add_subplot(sp, projection=pr))
        else:
            for idx, pr in enumerate(projs, start=1):
                self.axes.append(self.fig.add_subplot(nrows, ncols, idx, projection=pr))

        theme.apply_mpl_style(self.fig, self.axes)

    @property
    def ax(self):
        return self.axes[0]

    def _safe_tight_layout(self):
        # Προσαρμοστικά περιθώρια: όταν ο καμβάς μπει στο μικρό slot (⇄ Swap) ή σε μικρό παράθυρο,
        # χρησιμοποιούμε συμπαγές padding χωρίς θορυβώδη UserWarnings στο τερματικό.
        compact = self.height() < 320 or self.width() < 420
        kw = (dict(pad=0.35, h_pad=0.45, w_pad=0.45)
              if compact else dict(pad=1.25, h_pad=1.3, w_pad=1.3))
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", UserWarning)
            try:
                self.fig.tight_layout(**kw)
                self._layout_done = True
            except Exception:
                pass

    def _apply_layout(self):
        if not self._fast_layout:
            return
        self._safe_tight_layout()
        self.draw_idle()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        if self._fast_layout:
            self._resize_timer.start()

    def refresh(self, relayout=False):
        theme.apply_mpl_style(self.fig, self.axes)
        if self._fast_layout and (relayout or not self._layout_done):
            self._safe_tight_layout()
        self.draw_idle()


class StyledNavToolbar(QWidget):
    """Μοντέρνα, μίνιμαλ μπάρα εργαλείων γραφήματος (αντικαθιστά τα παλιά εικονίδια matplotlib)."""

    def __init__(self, canvas, parent=None):
        super().__init__(parent)
        self._canvas = canvas
        # Κρυφό εγγενές NavToolbar για 100% συμβατότητα pan/zoom/home/save
        self._native = _BaseNavToolbar(canvas, self)
        self._native.setVisible(False)

        lay = QHBoxLayout(self)
        lay.setContentsMargins(6, 4, 8, 2)
        lay.setSpacing(4)

        def _btn(label, tip, fn, checkable=False):
            b = QPushButton(label)
            b.setObjectName("toolbtn")
            b.setToolTip(tip)
            b.setCheckable(checkable)
            b.setCursor(Qt.PointingHandCursor)
            b.clicked.connect(fn)
            lay.addWidget(b)
            return b

        _btn("⌂ " + i18n.tr("Επαναφορά", "Reset"), i18n.tr("Αρχική προβολή", "Reset view"), self._home)
        self._b_pan = _btn("✋ " + i18n.tr("Μετακίνηση", "Pan"), i18n.tr("Μετακίνηση άξονα", "Pan axes"),
                           self._pan, checkable=True)
        self._b_zoom = _btn("🔍 " + i18n.tr("Ζουμ", "Zoom"), i18n.tr("Ζουμ περιοχής", "Zoom to rectangle"),
                            self._zoom, checkable=True)
        _btn("⤓ PNG", i18n.tr("Αποθήκευση εικόνας", "Save figure"), self._native.save_figure)

        lay.addStretch(1)
        self._coords = QLabel("")
        self._coords.setStyleSheet(
            f"color:{theme.TEXT_MUTED}; font-family:{theme.MONO_FONT}; font-size:11px;")
        lay.addWidget(self._coords)
        try:
            canvas.mpl_connect("motion_notify_event", self._on_move)
        except Exception:
            pass

    def _home(self):
        self._b_pan.setChecked(False)
        self._b_zoom.setChecked(False)
        self._native.home()

    def _pan(self):
        self._b_zoom.setChecked(False)
        self._native.pan()

    def _zoom(self):
        self._b_pan.setChecked(False)
        self._native.zoom()

    def _on_move(self, ev):
        if ev.inaxes is not None and ev.xdata is not None and ev.ydata is not None:
            self._coords.setText(f"x={ev.xdata:.3g}  y={ev.ydata:.3g}")
        else:
            self._coords.setText("")


def labeled_slider(form, label, lo, hi, val, step=1, fmt="{}", suffix="",
                   on_change=None, scale=1.0, debounce_ms=22):
    """Slider με άμεση monospace ετικέτα τιμής & ομαλό coalescing (~45 Hz)."""
    s = QSlider(Qt.Horizontal)
    s.setRange(int(lo), int(hi))
    s.setValue(int(val))
    s.setSingleStep(step)
    vlabel = QLabel(fmt.format(val * scale) + suffix)
    vlabel.setObjectName("ats_value")

    timer = QTimer(s)
    timer.setSingleShot(True)
    timer.setInterval(debounce_ms)
    if on_change:
        timer.timeout.connect(lambda: on_change(s.value()))

    def _upd(v):
        vlabel.setText(fmt.format(v * scale) + suffix)
        if on_change:
            timer.start()

    s.valueChanged.connect(_upd)
    if on_change:
        s.sliderReleased.connect(lambda: (timer.stop(), on_change(s.value())))

    block = QWidget()
    bl = QVBoxLayout(block)
    bl.setContentsMargins(0, 2, 0, 2)
    bl.setSpacing(4)
    row = QHBoxLayout()
    row.setContentsMargins(0, 0, 0, 0)
    name_lbl = QLabel(label)
    name_lbl.setStyleSheet(f"color:{theme.TEXT_DIM}; font-size:12px; font-weight:500;")
    row.addWidget(name_lbl, stretch=1)
    row.addWidget(vlabel)
    bl.addLayout(row)
    bl.addWidget(s)
    block._ats_param = (name_lbl, vlabel)   # για την εξαγωγή αναφοράς
    s._ats_row_widget = block
    form.addRow(block)
    return s, vlabel


class KpiStrip(QFrame):
    """Οριζόντια μπάρα τηλεμετρίας (KPI chips) πάνω από τα γραφήματα — στυλ RF οργάνου."""

    _PAIR_RE = re.compile(r"<b>(.*?)</b>\s*([^<]+)")

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("KpiStrip")
        self._lay = QHBoxLayout(self)
        self._lay.setContentsMargins(8, 6, 8, 6)
        self._lay.setSpacing(8)
        self._chips = []
        self.setVisible(False)

    def update_from_html(self, html_text):
        if not html_text or "<b>" not in html_text:
            self.setVisible(False)
            return
        # Καθαρισμός & εξαγωγή ζευγών (Κλειδί, Τιμή)
        cleaned = re.sub(r"<br\s*/?>", " · ", html_text)
        cleaned = cleaned.replace("&nbsp;", " ")
        pairs = []
        for m in self._PAIR_RE.finditer(cleaned):
            k = _html.unescape(re.sub(r"<[^>]+>", "", m.group(1))).strip(" :·")
            v = _html.unescape(m.group(2)).strip(" ·|,;")
            # Κράτα μόνο σύντομα, ευανάγνωστα KPI chips
            if k and v and len(k) <= 26 and len(v) <= 34:
                pairs.append((k, v))
            if len(pairs) >= 5:
                break
        if len(pairs) < 2:
            self.setVisible(False)
            return
        # Επαναχρησιμοποίηση / ανανέωση chips (μηδενικό τρεμόπαιγμα)
        while len(self._chips) < len(pairs):
            chip = QFrame()
            chip.setObjectName("KpiChip")
            cl = QVBoxLayout(chip)
            cl.setContentsMargins(9, 4, 9, 4)
            cl.setSpacing(1)
            kl = QLabel(); kl.setObjectName("KpiKey")
            vl = QLabel(); vl.setObjectName("KpiVal")
            cl.addWidget(kl); cl.addWidget(vl)
            self._lay.addWidget(chip, stretch=1)
            self._chips.append((chip, kl, vl))
        for idx, (chip, kl, vl) in enumerate(self._chips):
            if idx < len(pairs):
                k, v = pairs[idx]
                kl.setText(k)
                vl.setText(v)
                tip = guides.tooltip_for_text(k)
                chip.setToolTip(tip)
                chip.setVisible(True)
            else:
                chip.setVisible(False)
        self.setVisible(True)


class AntennaSketchCard(QFrame):
    """Κάρτα αντιδραστικού κύματος & ρεύματος (60 FPS QImage) + εναλλαγή
    σε τεχνικό σκαρίφημα + κουμπί Swap (⇄) με τον κύριο καμβά γραφημάτων."""

    def __init__(self, parent=None, on_swap=None):
        super().__init__(parent)
        self.setObjectName("SketchCard")
        self._expanded = False
        self._swapped = False
        self._live_mode = True
        self._continuous = True
        lay = QVBoxLayout(self)
        lay.setContentsMargins(8, 6, 8, 6)
        lay.setSpacing(4)

        top = QHBoxLayout()
        top.setContentsMargins(0, 0, 0, 0)
        top.setSpacing(3)
        self.hdr = QLabel(i18n.tr("🌊 Ζωντανό κύμα & ρεύμα", "🌊 Live wave & current"))
        self.hdr.setStyleSheet(f"color:{theme.ACCENT}; font-size:11.5px; font-weight:700;")
        top.addWidget(self.hdr, stretch=1)

        self.btn_swap = QPushButton("⇄")
        self.btn_swap.setObjectName("toolbtn")
        self.btn_swap.setFixedSize(26, 22)
        self.btn_swap.setCheckable(True)
        self.btn_swap.setToolTip(i18n.tr("Ανταλλαγή θέσης με τα γραφήματα (F9)",
                                         "Swap position with main plots (F9)"))
        if on_swap:
            self.btn_swap.clicked.connect(lambda *_: on_swap())
        top.addWidget(self.btn_swap)

        self.btn_play = QPushButton("⏸")
        self.btn_play.setObjectName("toolbtn")
        self.btn_play.setFixedSize(24, 22)
        self.btn_play.setCheckable(True)
        self.btn_play.setChecked(True)
        self.btn_play.setToolTip(i18n.tr("Συνεχής αναπαραγωγή κύματος (πάτα για παύση / αντιδραστική λειτουργία)",
                                         "Continuous wave loop (click to pause / reactive mode)"))
        self.btn_play.clicked.connect(self._toggle_play)
        top.addWidget(self.btn_play)

        self.btn_mode = QPushButton("📐")
        self.btn_mode.setObjectName("toolbtn")
        self.btn_mode.setFixedSize(24, 22)
        self.btn_mode.setCheckable(True)
        self.btn_mode.setToolTip(i18n.tr("Εναλλαγή: Ζωντανό κύμα / Τεχνικό σκαρίφημα",
                                         "Toggle: Live wave / Blueprint sketch"))
        self.btn_mode.clicked.connect(self._toggle_mode)
        top.addWidget(self.btn_mode)

        self.btn_size = QPushButton("⤢")
        self.btn_size.setObjectName("toolbtn")
        self.btn_size.setFixedSize(24, 22)
        self.btn_size.setToolTip(i18n.tr("Μεγέθυνση / επαναφορά", "Expand / collapse"))
        self.btn_size.clicked.connect(self._toggle_height)
        top.addWidget(self.btn_size)
        lay.addLayout(top)

        from .live_field import LiveFieldWidget
        self.live = LiveFieldWidget(self)
        self.live.setMinimumHeight(162)
        self.live.setMaximumHeight(205)
        lay.addWidget(self.live, stretch=1)

        if theme.is_light():
            key_txt = i18n.tr(
                "<span style='color:#0284c7;'>●</span> +E · "
                "<span style='color:#dc2626;'>●</span> −E · "
                "□ Μηδενισμός · ✦ Λάμψη = I(t)",
                "<span style='color:#0284c7;'>●</span> +E · "
                "<span style='color:#dc2626;'>●</span> −E · "
                "□ Null · ✦ Glow = I(t)",
            )
        else:
            key_txt = i18n.tr(
                "<span style='color:#38bdf8;'>●</span> +E · "
                "<span style='color:#fb7185;'>●</span> −E · "
                "■ Μηδενισμός · ✦ Λάμψη = I(t)",
                "<span style='color:#38bdf8;'>●</span> +E · "
                "<span style='color:#fb7185;'>●</span> −E · "
                "■ Null · ✦ Glow = I(t)",
            )
        self.color_key = QLabel(key_txt)
        self.color_key.setTextFormat(Qt.RichText)
        self.color_key.setAlignment(Qt.AlignCenter)
        self.color_key.setStyleSheet(
            f"color:{theme.TEXT_MUTED}; font-size:10px; padding:1px 2px; background:transparent;")
        self.color_key.setToolTip(i18n.tr(
            "Κυανό/μπλε = θετική φάση +E, Φούξια/κόκκινο = αρνητική φάση −E, "
            "Σκοτεινές ζώνες = μηδενισμοί (nulls), Φωτεινή λάμψη = ρεύμα I(t)",
            "Cyan/blue = positive wave crest +E, Magenta/crimson = negative crest −E, "
            "Dark bands = nulls (zero radiation), Bright glow = conductor current I(t)"))
        lay.addWidget(self.color_key)

        self.canvas = MplCanvas(nrows=1, ncols=1, figsize=(3.4, 2.0), fast_layout=False)
        self.canvas.fig.subplots_adjust(left=0.02, right=0.98, top=0.88, bottom=0.04)
        self.canvas.setMinimumHeight(162)
        self.canvas.setMaximumHeight(205)
        self.canvas.setVisible(False)
        lay.addWidget(self.canvas, stretch=1)
        self._page_ref = None

    def set_swapped(self, swapped: bool):
        self._swapped = bool(swapped)
        self.btn_swap.setChecked(self._swapped)
        self.btn_size.setVisible(not self._swapped)
        self.live.set_hi_res(self._swapped)
        if self._swapped:
            for w in (self.live, self.canvas):
                w.setMinimumHeight(260)
                w.setMaximumHeight(16777215)
        else:
            lo, hi = (265, 340) if self._expanded else (162, 205)
            for w in (self.live, self.canvas):
                w.setMinimumHeight(lo)
                w.setMaximumHeight(hi)

    def set_continuous_loop(self, on: bool):
        self._continuous = bool(on)
        self.btn_play.setChecked(self._continuous)
        self.btn_play.setText("⏸" if self._continuous else "▶")
        self.live.set_continuous(self._continuous and self._live_mode)

    def _toggle_play(self):
        self.set_continuous_loop(self.btn_play.isChecked())

    def _toggle_mode(self):
        self._live_mode = not self.btn_mode.isChecked()
        self.live.setVisible(self._live_mode)
        self.color_key.setVisible(self._live_mode)
        self.canvas.setVisible(not self._live_mode)
        self.btn_play.setVisible(self._live_mode)
        self.live.set_continuous(self._continuous and self._live_mode)
        if self._live_mode:
            self.hdr.setText(i18n.tr("🌊 Ζωντανό κύμα & ρεύμα", "🌊 Live wave & current"))
            if self._page_ref is not None:
                self.live.update_scene(self._page_ref)
        else:
            self.hdr.setText(i18n.tr("📐 Φυσική όψη κεραίας", "📐 Physical antenna view"))
            if self._page_ref is not None:
                self._page_ref.update_sketch()

    def _toggle_height(self):
        if self._swapped:
            return
        self._expanded = not self._expanded
        lo, hi = (265, 340) if self._expanded else (162, 205)
        for w in (self.live, self.canvas):
            w.setMinimumHeight(lo)
            w.setMaximumHeight(hi)
        self.btn_size.setText("⤡" if self._expanded else "⤢")

    def clear_and_get_ax(self):
        ax = self.canvas.ax
        ax.clear()
        ax.set_facecolor(theme.BG_BASE)
        self.canvas.fig.patch.set_facecolor(theme.BG_PANEL)
        ax.set_xticks([])
        ax.set_yticks([])
        for sp in ax.spines.values():
            sp.set_visible(False)
        return ax

    def commit(self):
        self.canvas.draw_idle()


class ModulePage(QWidget):
    """Βασική σελίδα module με επαγγελματική σχεδίαση RF Studio.

    Διάταξη:
      [ PageHeader: ☰ + Chapter Pill + Title + ⇄ Swap ]
      [ Left Column (Live Wave / Sketch + Controls) | Right (KpiStrip + Main Plots) ]
    (Με ένα κλικ στο ⇄ ανταλλάσσονται θέση το Ζωντανό Κύμα και τα Γραφήματα!)
    """
    TITLE = "Module"
    SUBTITLE = ""
    DESCRIPTION = ""
    SHOW_SKETCH = True

    def __init_subclass__(cls, **kwargs):
        """Τυλίγει την update_plot σε επίπεδο κλάσης (ΠΡΙΝ τη build_controls),
        ώστε ΚΑΘΕ slider / spinbox / combo σε ΟΛΕΣ τις 40 σελίδες να ενημερώνει
        ζωντανά και αντιδραστικά τόσο το KPI strip όσο και το Live Wave!"""
        super().__init_subclass__(**kwargs)
        orig = cls.__dict__.get("update_plot")
        if orig is not None and not getattr(orig, "_ats_wrapped", False):
            def _wrapped_update(self, *a, **kw):
                res = orig(self, *a, **kw)
                if getattr(self, "_ats_ready", False):
                    self._sync_kpi_strip()
                    if self._has_sketch and not self.sketch_card.isHidden():
                        self.update_sketch()
                return res
            _wrapped_update._ats_wrapped = True
            cls.update_plot = _wrapped_update

    @staticmethod
    def _t(x):
        if isinstance(x, (tuple, list)):
            return i18n.tr(*x)
        return x

    def __init__(self):
        super().__init__()
        self._ats_ready = False
        self._swapped = False
        self._sketch_enabled_global = True
        root = QVBoxLayout(self)
        root.setContentsMargins(12, 10, 12, 10)
        root.setSpacing(10)

        # ----- 1) Συμπαγής κεφαλίδα σελίδας (☰ Drawer + Chapter Badge + Τίτλος + ⇄ Swap) -----
        header_card = QFrame()
        header_card.setObjectName("PageHeader")
        hl = QVBoxLayout(header_card)
        hl.setContentsMargins(10, 7, 12, 7)
        hl.setSpacing(2)

        raw_title = i18n.translate(self._t(self.TITLE))
        title_row = QHBoxLayout()
        title_row.setContentsMargins(0, 0, 0, 0)
        title_row.setSpacing(8)

        self._btn_sidebar = QPushButton("☰")
        self._btn_sidebar.setObjectName("toolbtn")
        self._btn_sidebar.setFixedSize(28, 24)
        self._btn_sidebar.setToolTip(i18n.tr("Άνοιγμα/κλείσιμο πλοήγησης (F7)", "Toggle navigation sidebar (F7)"))
        self._btn_sidebar.clicked.connect(self._toggle_parent_sidebar)
        title_row.addWidget(self._btn_sidebar)

        if "·" in raw_title:
            badge_txt, main_txt = [p.strip() for p in raw_title.split("·", 1)]
            badge = QLabel(badge_txt)
            badge.setObjectName("ChapterBadge")
            title_row.addWidget(badge)
            title_row.addWidget(theme.heading(main_txt, size=12.5), stretch=1)
        else:
            title_row.addWidget(theme.heading(raw_title, size=12.5), stretch=1)

        self._btn_guide = QPushButton("? " + i18n.tr("Οδηγός", "Guide"))
        self._btn_guide.setObjectName("pill")
        self._btn_guide.setCheckable(True)
        self._btn_guide.setChecked(False)
        self._btn_guide.setCursor(Qt.PointingHandCursor)
        self._btn_guide.setToolTip(i18n.tr("Εξήγηση τι βλέπεις και τι κάνει κάθε κουμπί (F1)",
                                           "Explain what you see and what every button does (F1)"))
        self._btn_guide.clicked.connect(self.toggle_guide)
        title_row.addWidget(self._btn_guide)

        self._btn_hdr_swap = QPushButton("⇄ " + i18n.tr("Εναλλαγή όψης", "Swap view"))
        self._btn_hdr_swap.setObjectName("pill")
        self._btn_hdr_swap.setCheckable(True)
        self._btn_hdr_swap.setCursor(Qt.PointingHandCursor)
        self._btn_hdr_swap.setToolTip(i18n.tr("Ανταλλαγή θέσης: Ζωντανό κύμα ↔ Γραφήματα (F9)",
                                              "Swap positions: Live wave ↔ Plots (F9)"))
        self._btn_hdr_swap.clicked.connect(self.toggle_swap_views)
        title_row.addWidget(self._btn_hdr_swap)
        hl.addLayout(title_row)

        if self.SUBTITLE:
            sub = theme.body(self._t(self.SUBTITLE), color=theme.TEXT_DIM, size=11.5)
            hl.addWidget(sub)
        root.addWidget(header_card)

        # ----- 1b) Αναδιπλούμενος Οδηγός Φοιτητή (? Guide / F1 — κρυφός εξ ορισμού) -----
        self.guide_card = QFrame()
        self.guide_card.setObjectName("GuideCard")
        gl = QVBoxLayout(self.guide_card)
        gl.setContentsMargins(12, 8, 12, 8)
        gl.setSpacing(4)
        self._guide_lbl = QLabel(guides.build_guide_html(type(self).__name__))
        self._guide_lbl.setTextFormat(Qt.RichText)
        self._guide_lbl.setWordWrap(True)
        self._guide_lbl.setTextInteractionFlags(Qt.TextSelectableByMouse)
        self._guide_lbl.setStyleSheet(f"color:{theme.TEXT}; font-size:12px; background:transparent;")
        gl.addWidget(self._guide_lbl)
        self.guide_card.setVisible(False)
        root.addWidget(self.guide_card)

        # ----- 2) Κύριο οριζόντιο QSplitter -----
        self.main_splitter = QSplitter(Qt.Horizontal)
        self.main_splitter.setHandleWidth(6)

        # ----- αριστερή στήλη: TopSlot (default: SketchCard) + ControlCard -----
        self.left_splitter = QSplitter(Qt.Vertical)
        self.left_splitter.setHandleWidth(6)

        self._left_top_slot = QWidget()
        self._left_top_lay = QVBoxLayout(self._left_top_slot)
        self._left_top_lay.setContentsMargins(0, 0, 0, 0)
        self._left_top_lay.setSpacing(0)

        self.sketch_card = AntennaSketchCard(self, on_swap=self.toggle_swap_views)
        self._left_top_lay.addWidget(self.sketch_card)
        self._left_top_slot.setVisible(False)
        self.left_splitter.addWidget(self._left_top_slot)

        ctrl_card = QFrame()
        ctrl_card.setObjectName("ControlCard")
        ctrl_card_lay = QVBoxLayout(ctrl_card)
        ctrl_card_lay.setContentsMargins(0, 0, 0, 0)
        ctrl_card_lay.setSpacing(0)

        self.control_box = QWidget()
        self.control_box.setStyleSheet("background: transparent;")
        self.control_form = QFormLayout(self.control_box)
        self.control_form.setContentsMargins(12, 12, 12, 12)
        self.control_form.setVerticalSpacing(7)
        self.control_form.setHorizontalSpacing(8)
        self.control_form.setLabelAlignment(Qt.AlignLeft)
        self.control_form.setRowWrapPolicy(QFormLayout.WrapAllRows)
        self.control_form.setFieldGrowthPolicy(QFormLayout.ExpandingFieldsGrow)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        scroll.setWidget(self.control_box)
        ctrl_card_lay.addWidget(scroll)

        self.left_splitter.addWidget(ctrl_card)
        self.left_splitter.setStretchFactor(0, 0)
        self.left_splitter.setStretchFactor(1, 1)
        self.left_splitter.setSizes([205, 640])
        self.control_scroll = scroll

        self.left_splitter.setMinimumWidth(290)
        self.left_splitter.setMaximumWidth(420)
        self.main_splitter.addWidget(self.left_splitter)

        # ----- δεξιά στήλη: Top KPI Telemetry Strip + RightMainSlot (default: CanvasCard) -----
        right_col = QWidget()
        right_lay = QVBoxLayout(right_col)
        right_lay.setContentsMargins(4, 0, 0, 0)
        right_lay.setSpacing(6)

        self.kpi_strip = KpiStrip(self)
        right_lay.addWidget(self.kpi_strip)

        self._right_main_slot = QWidget()
        self._right_main_lay = QVBoxLayout(self._right_main_slot)
        self._right_main_lay.setContentsMargins(0, 0, 0, 0)
        self._right_main_lay.setSpacing(0)

        self.canvas_host = QFrame()
        self.canvas_host.setObjectName("CanvasCard")
        self.canvas_container = QVBoxLayout(self.canvas_host)
        self.canvas_container.setContentsMargins(6, 4, 6, 6)
        self.canvas_container.setSpacing(2)
        self._right_main_lay.addWidget(self.canvas_host)
        right_lay.addWidget(self._right_main_slot, stretch=1)

        self.main_splitter.addWidget(right_col)
        self.main_splitter.setStretchFactor(0, 0)
        self.main_splitter.setStretchFactor(1, 1)
        self.main_splitter.setSizes([315, 1060])

        root.addWidget(self.main_splitter, stretch=1)

        # χτίσιμο από υποκλάση (οι sliders συνδέονται πλέον στην ΗΔΗ τυλιγμένη update_plot!)
        self.build_controls(self.control_form)
        self._setup_readout_dedup()
        self._polish_control_widgets()
        self.build_canvas()

        self._has_sketch = self._detect_sketch()
        self._left_top_slot.setVisible(self._has_sketch and self._sketch_enabled_global)
        self.sketch_card.setVisible(self._has_sketch and self._sketch_enabled_global)
        self._btn_hdr_swap.setVisible(self._has_sketch)
        self._ats_ready = True
        self.update_plot()
        i18n.translate_tree(self)

    def _polish_control_widgets(self):
        """Διασφαλίζει ότι κανένα combo/spinbox/button δεν ξεχειλίζει οριζόντια στο control panel."""
        from PySide6.QtWidgets import QCheckBox, QLineEdit
        for c in self.control_box.findChildren(QComboBox):
            c.setMinimumWidth(0)
            c.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
            c.setSizeAdjustPolicy(QComboBox.AdjustToMinimumContentsLengthWithIcon)
            c.setMinimumContentsLength(6)
        for s in self.control_box.findChildren(QAbstractSpinBox):
            s.setMinimumWidth(0)
            s.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        for e in self.control_box.findChildren(QLineEdit):
            e.setMinimumWidth(0)
            e.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        for b in self.control_box.findChildren(QPushButton):
            b.setMinimumWidth(0)
            b.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
            b.setCursor(Qt.PointingHandCursor)
            if not b.toolTip():
                tip = guides.tooltip_for_text(b.text())
                if tip:
                    b.setToolTip(tip)
        for chk in self.control_box.findChildren(QCheckBox):
            chk.setMinimumWidth(0)
            chk.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred)
            if not chk.toolTip():
                tip = guides.tooltip_for_text(chk.text())
                if tip:
                    chk.setToolTip(tip)
        # Αυτόματα tooltips για όλους τους labeled_slider ολισθητές
        for s in self.control_box.findChildren(QSlider):
            row_w = getattr(s, "_ats_row_widget", None)
            param = getattr(row_w, "_ats_param", None) if row_w is not None else None
            if param is not None and not s.toolTip():
                tip = guides.tooltip_for_text(param[0].text())
                if tip:
                    s.setToolTip(tip)
                    row_w.setToolTip(tip)
        for r in range(self.control_form.rowCount()):
            li = self.control_form.itemAt(r, QFormLayout.LabelRole)
            fi = self.control_form.itemAt(r, QFormLayout.FieldRole)
            if li and isinstance(li.widget(), QLabel):
                lbl = li.widget()
                lbl.setMinimumWidth(0)
                lbl.setWordWrap(True)
                if not lbl.styleSheet():
                    lbl.setStyleSheet(f"color:{theme.TEXT_DIM}; font-size:12px; font-weight:500;")
                tip = guides.tooltip_for_text(lbl.text())
                if tip:
                    if not lbl.toolTip():
                        lbl.setToolTip(tip)
                    if fi and fi.widget() and not fi.widget().toolTip():
                        fi.widget().setToolTip(tip)

    def toggle_guide(self, checked=None):
        """Άνοιγμα / κλείσιμο του αναδιπλούμενου Οδηγού Φοιτητή (? Guide / F1)."""
        show = self.guide_card.isHidden() if checked is None else bool(checked)
        self.guide_card.setVisible(show)
        self._btn_guide.setChecked(show)

    def showEvent(self, ev):
        super().showEvent(ev)
        if getattr(self, "_ats_ready", False) and self._has_sketch and self.sketch_card._live_mode:
            self.sketch_card.set_continuous_loop(True)

    def _toggle_parent_sidebar(self):
        win = self.window()
        if win is not None and hasattr(win, "toggle_sidebar"):
            win.toggle_sidebar()

    def _setup_readout_dedup(self):
        """Όταν το Top KPI Strip δείχνει τα αποτελέσματα, κρύβει το διπλό readout card
        πίσω από ένα διακριτικό κουμπί '▸ Λεπτομέρειες' ώστε να χωρούν όλοι οι ολισθητές."""
        self._details_btn = None
        self._details_expanded = False
        ro = getattr(self, "readout", None)
        if ro is not None and isinstance(ro, QLabel) and ro.parent() is self.control_box:
            btn = QPushButton(i18n.tr("▸ 📊 Πλήρεις λεπτομέρειες", "▸ 📊 Full details"))
            btn.setObjectName("pill")
            btn.setCheckable(True)
            btn.setChecked(False)
            btn.setVisible(False)
            btn.setStyleSheet("text-align:left; padding:4px 8px;")

            def _flip(checked):
                self._details_expanded = checked
                ro.setVisible(checked)
                btn.setText(i18n.tr("▾ 📊 Πλήρεις λεπτομέρειες", "▾ 📊 Full details")
                            if checked else i18n.tr("▸ 📊 Πλήρεις λεπτομέρειες", "▸ 📊 Full details"))

            btn.toggled.connect(_flip)
            # Τοποθέτηση ακριβώς πάνω από το readout
            pos = self.control_form.getWidgetPosition(ro)
            if pos[0] >= 0:
                self.control_form.insertRow(pos[0], btn)
            self._details_btn = btn

    def _sync_kpi_strip(self):
        ro = getattr(self, "readout", None)
        if ro is not None and isinstance(ro, QLabel):
            txt = ro.text()
            self.kpi_strip.update_from_html(txt)
            if self._details_btn is not None:
                has_warning = ("⚠" in txt) or ("✗" in txt)
                if (not self.kpi_strip.isHidden()) and not has_warning:
                    self._details_btn.setVisible(True)
                    ro.setVisible(self._details_expanded)
                else:
                    self._details_btn.setVisible(False)
                    ro.setVisible(True)

    def _detect_sketch(self):
        if not self.SHOW_SKETCH:
            return False
        if type(self).draw_sketch is not ModulePage.draw_sketch:
            return True
        try:
            from . import sketches
            return sketches.has_sketch(type(self).__name__)
        except Exception:
            return False

    def draw_sketch(self, ax):
        from . import sketches
        sketches.draw_for_page(self, ax)

    def update_sketch(self):
        if not self._has_sketch:
            return
        self.sketch_card._page_ref = self
        try:
            from . import live_field
            if self.sketch_card._live_mode and live_field.has_live_scene(type(self).__name__):
                self.sketch_card.live.update_scene(self)
                if self.sketch_card.live._title:
                    self.sketch_card.hdr.setText("🌊 " + self.sketch_card.live._title)
                return
            ax = self.sketch_card.clear_and_get_ax()
            self.draw_sketch(ax)
            self.sketch_card.commit()
        except Exception:
            pass

    def set_controls_visible(self, visible):
        self.left_splitter.setVisible(visible)

    def set_sketch_visible(self, visible):
        self._sketch_enabled_global = bool(visible)
        show = self._has_sketch and self._sketch_enabled_global
        if not show and self._swapped:
            self.toggle_swap_views()
        self._left_top_slot.setVisible(show)
        self.sketch_card.setVisible(show)
        if show:
            self.update_sketch()

    def toggle_swap_views(self, *_):
        """Ανταλλάσσει θέση μεταξύ Ζωντανού Κύματος (sketch_card) και Κύριων Γραφημάτων (canvas_host)!"""
        if not self._has_sketch:
            return
        self._swapped = not self._swapped
        self._btn_hdr_swap.setChecked(self._swapped)
        # Αφαίρεση και από τα δύο slots πριν την ανταλλαγή
        self._left_top_lay.removeWidget(self.sketch_card)
        self._left_top_lay.removeWidget(self.canvas_host)
        self._right_main_lay.removeWidget(self.sketch_card)
        self._right_main_lay.removeWidget(self.canvas_host)

        if self._swapped:
            self._left_top_slot.setVisible(True)
            self.sketch_card.setVisible(True)
            self.sketch_card.set_swapped(True)
            self._right_main_lay.addWidget(self.sketch_card)
            self.canvas_host.setMinimumHeight(185)
            self.canvas_host.setMaximumHeight(260)
            for tb in self.canvas_host.findChildren(StyledNavToolbar):
                tb.setVisible(False)
            self._left_top_lay.addWidget(self.canvas_host)
            self.left_splitter.setSizes([235, 610])
        else:
            self.sketch_card.set_swapped(False)
            self.canvas_host.setMinimumHeight(0)
            self.canvas_host.setMaximumHeight(16777215)
            for tb in self.canvas_host.findChildren(StyledNavToolbar):
                tb.setVisible(True)
            self._left_top_lay.addWidget(self.sketch_card)
            self._right_main_lay.addWidget(self.canvas_host)
            self._left_top_slot.setVisible(self._sketch_enabled_global)
            self.left_splitter.setSizes([205, 640])

        # Ανανέωση layout & υψηλής ανάλυσης κύματος
        self.update_sketch()
        for c in self.canvas_host.findChildren(FigureCanvas):
            if hasattr(c, "refresh"):
                c.refresh(relayout=True)

    # --- αποθήκευση & επαναφορά κατάστασης ---
    def save_state(self):
        from PySide6.QtWidgets import QSpinBox, QDoubleSpinBox, QCheckBox, QLineEdit
        state = {"sliders": [], "spins": [], "dspins": [], "combos": [], "checks": [], "edits": []}
        for s in self.control_box.findChildren(QSlider):
            state["sliders"].append(int(s.value()))
        for s in self.control_box.findChildren(QSpinBox):
            state["spins"].append(int(s.value()))
        for s in self.control_box.findChildren(QDoubleSpinBox):
            state["dspins"].append(float(s.value()))
        for c in self.control_box.findChildren(QComboBox):
            state["combos"].append(int(c.currentIndex()))
        for c in self.control_box.findChildren(QCheckBox):
            state["checks"].append(bool(c.isChecked()))
        for e in self.control_box.findChildren(QLineEdit):
            state["edits"].append(str(e.text()))
        return state

    def load_state(self, state):
        if not isinstance(state, dict):
            return
        from PySide6.QtWidgets import QSpinBox, QDoubleSpinBox, QCheckBox, QLineEdit
        widgets_map = [
            ("sliders", self.control_box.findChildren(QSlider), lambda w, v: w.setValue(int(v))),
            ("spins", self.control_box.findChildren(QSpinBox), lambda w, v: w.setValue(int(v))),
            ("dspins", self.control_box.findChildren(QDoubleSpinBox), lambda w, v: w.setValue(float(v))),
            ("combos", self.control_box.findChildren(QComboBox),
             lambda w, v: w.setCurrentIndex(min(max(0, int(v)), max(0, w.count() - 1)))),
            ("checks", self.control_box.findChildren(QCheckBox), lambda w, v: w.setChecked(bool(v))),
            ("edits", self.control_box.findChildren(QLineEdit), lambda w, v: w.setText(str(v))),
        ]
        for key, widgets, setter in widgets_map:
            vals = state.get(key, [])
            for w, v in zip(widgets, vals):
                try:
                    w.blockSignals(True)
                    setter(w, v)
                finally:
                    w.blockSignals(False)
            if key == "sliders":
                for w in widgets:
                    try:
                        w.valueChanged.emit(w.value())
                    except Exception:
                        pass
        try:
            self.update_plot()
        except Exception:
            pass

    # --- αναφορά εργαστηρίου ---
    def page_title(self):
        return i18n.translate(self._t(self.TITLE))

    def collect_parameters(self):
        from PySide6.QtWidgets import (QComboBox, QSpinBox, QDoubleSpinBox,
                                       QCheckBox, QLineEdit)
        out = []
        for w in self.control_box.findChildren(QWidget):
            p = getattr(w, "_ats_param", None)
            if p:
                out.append((p[0].text().strip(" :"), p[1].text()))
        form = self.control_form
        for r in range(form.rowCount()):
            li = form.itemAt(r, QFormLayout.LabelRole)
            fi = form.itemAt(r, QFormLayout.FieldRole)
            lab = li.widget() if li else None
            fld = fi.widget() if fi else None
            if fld is None:
                continue
            name = lab.text().strip(" :") if isinstance(lab, QLabel) else ""
            if isinstance(fld, QComboBox):
                out.append((name, fld.currentText()))
            elif isinstance(fld, (QSpinBox, QDoubleSpinBox)):
                out.append((name, fld.text()))
            elif isinstance(fld, QLineEdit):
                out.append((name, fld.text()))
            elif isinstance(fld, QCheckBox):
                out.append((fld.text(), "✓" if fld.isChecked() else "✗"))
        return out

    def collect_readouts(self):
        res = []
        for w in self.control_box.findChildren(QLabel):
            t = w.text()
            if "<b>" in t and w.objectName() != "ats_value":
                t = re.sub(r"<br\s*/?>", "\n", t)
                t = _html.unescape(re.sub(r"<[^>]+>", "", t))
                res.append(t.strip())
        return res

    def figures(self):
        figs = []
        for c in self.canvas_host.findChildren(FigureCanvas):
            figs.append(c.figure)
        if self._has_sketch and not self.sketch_card.isHidden():
            if self.sketch_card._live_mode:
                figs.append(self.sketch_card.live.to_matplotlib_figure())
            else:
                figs.append(self.sketch_card.canvas.figure)
        return figs

    def export_report(self, path, author=""):
        import datetime
        from matplotlib.backends.backend_pdf import PdfPages
        from matplotlib.figure import Figure as _Fig
        params = self.collect_parameters()
        reads = self.collect_readouts()
        with PdfPages(path) as pdf:
            cover = _Fig(figsize=(8.27, 11.69))
            ax = cover.add_axes([0.08, 0.05, 0.84, 0.9]); ax.axis("off")
            y = 0.98
            ax.text(0, y, "Antenna Theory Studio", fontsize=11, color="#00897b",
                    weight="bold", va="top"); y -= 0.035
            ax.text(0, y, self.page_title(), fontsize=15, weight="bold", va="top", wrap=True)
            y -= 0.05
            meta = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
            if author:
                meta = f"{author}  ·  {meta}"
            ax.text(0, y, meta, fontsize=10, color="#555555", va="top"); y -= 0.05
            ax.text(0, y, i18n.tr("Παράμετροι", "Parameters"), fontsize=12,
                    weight="bold", va="top"); y -= 0.03
            for name, val in params[:40]:
                ax.text(0.02, y, f"{name}", fontsize=9.5, va="top")
                ax.text(0.62, y, f"{val}", fontsize=9.5, va="top", family="monospace")
                y -= 0.022
            if reads:
                y -= 0.02
                ax.text(0, y, i18n.tr("Αποτελέσματα", "Results"), fontsize=12,
                        weight="bold", va="top"); y -= 0.03
                for block in reads:
                    for line in block.splitlines():
                        if y < 0.02:
                            break
                        ax.text(0.02, y, line, fontsize=9.5, va="top")
                        y -= 0.021
                    y -= 0.008
            pdf.savefig(cover)
            for fig in self.figures():
                theme.light_print_style(fig)
                pdf.savefig(fig, facecolor="white")
        self.update_plot()
        for fig in self.figures():
            theme.apply_mpl_style(fig)
            fig.canvas.draw_idle()

    # --- API υποκλάσεων ---
    def build_controls(self, form):
        pass

    def build_canvas(self):
        pass

    def update_plot(self):
        pass

    def add_theory(self, html):
        """Αναδιπλούμενη κάρτα σημειώσεων θεωρίας (καθαρή διεπαφή χωρίς υπερφόρτωση)."""
        card = QFrame()
        card.setObjectName("TheoryCard")
        cl = QVBoxLayout(card)
        cl.setContentsMargins(8, 6, 8, 6)
        cl.setSpacing(6)
        toggle = QPushButton(i18n.tr("▸ 📖 Σημειώσεις & Τύποι", "▸ 📖 Theory & Formulas"))
        toggle.setObjectName("secondary")
        toggle.setCheckable(True)
        toggle.setChecked(False)
        toggle.setStyleSheet(f"text-align:left; padding:5px 8px; font-size:12px;")
        lbl = theme.body(html, color=theme.TEXT_DIM, size=11.5)
        lbl.setVisible(False)

        def _flip(checked):
            lbl.setVisible(checked)
            toggle.setText(i18n.tr("▾ 📖 Σημειώσεις & Τύποι", "▾ 📖 Theory & Formulas")
                           if checked else i18n.tr("▸ 📖 Σημειώσεις & Τύποι", "▸ 📖 Theory & Formulas"))

        toggle.toggled.connect(_flip)
        cl.addWidget(toggle)
        cl.addWidget(lbl)
        self.control_form.addRow(card)

    def add_export_button(self, data_fn, label="⤓ Εξαγωγή CSV"):
        from PySide6.QtWidgets import QFileDialog
        import csv
        btn = QPushButton(label)
        btn.setObjectName("secondary")

        def _save():
            try:
                header, rows = data_fn()
            except Exception:
                return
            path, _ = QFileDialog.getSaveFileName(self, i18n.tr("Αποθήκευση CSV", "Save CSV"), "data.csv",
                                                  "CSV (*.csv)")
            if not path:
                return
            with open(path, "w", newline="", encoding="utf-8") as f:
                w = csv.writer(f)
                w.writerow(header)
                w.writerows(rows)

        btn.clicked.connect(_save)
        self.control_form.addRow(btn)
        return btn


# ----------------------------------------------------------------------------
#  Βοηθητικά φόρμας (v4)
# ----------------------------------------------------------------------------

def dspin(form, label, lo, hi, val, step=0.1, decimals=2, suffix="", on_change=None):
    from PySide6.QtWidgets import QDoubleSpinBox
    w = QDoubleSpinBox()
    w.setRange(lo, hi); w.setDecimals(decimals); w.setSingleStep(step); w.setValue(val)
    if suffix:
        w.setSuffix(suffix)
    w.setKeyboardTracking(False)
    if on_change:
        w.valueChanged.connect(lambda *_: on_change())
    form.addRow(QLabel(label), w)
    return w


def ispin(form, label, lo, hi, val, on_change=None, suffix=""):
    from PySide6.QtWidgets import QSpinBox
    w = QSpinBox(); w.setRange(lo, hi); w.setValue(val)
    if suffix:
        w.setSuffix(suffix)
    w.setKeyboardTracking(False)
    if on_change:
        w.valueChanged.connect(lambda *_: on_change())
    form.addRow(QLabel(label), w)
    return w


def combo(form, label, items, on_change=None, index=0):
    w = QComboBox(); w.addItems(items); w.setCurrentIndex(index)
    if on_change:
        w.currentIndexChanged.connect(lambda *_: on_change())
    form.addRow(QLabel(label), w)
    return w


def check(form, text, checked=False, on_change=None):
    from PySide6.QtWidgets import QCheckBox
    w = QCheckBox(text); w.setChecked(checked)
    if on_change:
        w.toggled.connect(lambda *_: on_change())
    form.addRow(w)
    return w


def button(form, text, on_click, secondary=False):
    b = QPushButton(text)
    if secondary:
        b.setObjectName("secondary")
    b.clicked.connect(lambda *_: on_click())
    form.addRow(b)
    return b


def button_row(form, specs):
    """Προσθέτει μια συμπαγή οριζόντια σειρά από κουμπιά: specs=[(text, fn, secondary), ...]."""
    wrap = QWidget()
    wrap.setStyleSheet("background: transparent;")
    lay = QHBoxLayout(wrap)
    lay.setContentsMargins(0, 2, 0, 2)
    lay.setSpacing(6)
    btns = []
    for item in specs:
        txt, fn = item[0], item[1]
        sec = item[2] if len(item) > 2 else True
        b = QPushButton(txt)
        if sec:
            b.setObjectName("secondary")
        b.setMinimumWidth(0)
        b.setCursor(Qt.PointingHandCursor)
        b.clicked.connect(lambda _=False, f=fn: f())
        lay.addWidget(b, stretch=1)
        btns.append(b)
    form.addRow(wrap)
    return btns


def set_row_visible(form, control, visible: bool):
    """Εμφανίζει ή κρύβει καθαρά ένα control (slider, fslider, spinbox, combo, checkbox)
    μαζί με την ετικέτα του, χωρίς να αφήνει κενό στη φόρμα."""
    w = getattr(control, "slider", control)
    row_w = getattr(w, "_ats_row_widget", w)
    try:
        form.setRowVisible(row_w, bool(visible))
    except Exception:
        row_w.setVisible(bool(visible))


def fslider(form, label, lo, hi, val, decimals=2, suffix="", on_change=None, steps=None):
    n = steps or int(round((hi - lo) * 10 ** decimals))
    scale = (hi - lo) / n
    s, lab = labeled_slider(form, label, 0, n, int(round((val - lo) / scale)), fmt="{:." + str(decimals) + "f}",
                            suffix=suffix, on_change=(lambda v: on_change()) if on_change else None,
                            scale=1.0)

    class _F:
        def value(self_):
            return lo + s.value() * scale

        def setValue(self_, x):
            s.setValue(int(round((x - lo) / scale)))

        slider = s

    def _upd(v):
        lab.setText(("{:." + str(decimals) + "f}").format(lo + v * scale) + suffix)
    s.valueChanged.connect(_upd); _upd(s.value())
    return _F()


class Debounce:
    """Καθυστερημένη κλήση (για βαριούς υπολογισμούς σε sliders)."""

    def __init__(self, fn, ms=120):
        self.t = QTimer(); self.t.setSingleShot(True); self.t.setInterval(ms)
        self.t.timeout.connect(fn)

    def __call__(self, *_):
        self.t.start()
