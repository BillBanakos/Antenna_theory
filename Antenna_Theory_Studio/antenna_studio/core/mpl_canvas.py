"""
core/mpl_canvas.py
==================
Βοηθητικά για matplotlib μέσα σε Qt + βασική κλάση module (ModulePage)
με τυποποιημένη διάταξη: αριστερά πίνακας ελέγχου, δεξιά καμβάς.
"""

import numpy as np
import matplotlib
matplotlib.use("QtAgg")
# σταθερή κλίμακα ανεξάρτητα από matplotlibrc του συστήματος
matplotlib.rcParams["figure.dpi"] = 100
matplotlib.rcParams["savefig.dpi"] = 200
from matplotlib.figure import Figure
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.backends.backend_qtagg import NavigationToolbar2QT as NavToolbar

from PySide6.QtWidgets import (QWidget, QHBoxLayout, QVBoxLayout, QScrollArea,
                             QSlider, QLabel, QComboBox, QFormLayout, QSizePolicy)
from PySide6.QtCore import Qt

from . import theme
from . import i18n


class MplCanvas(FigureCanvas):
    """Καμβάς matplotlib με σκούρο θέμα."""

    def __init__(self, nrows=1, ncols=1, projection=None, figsize=(7.2, 5.4)):
        self.fig = Figure(figsize=figsize, tight_layout=True)
        super().__init__(self.fig)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.axes = []
        idx = 1
        for _ in range(nrows * ncols):
            proj = projection if not isinstance(projection, (list, tuple)) else projection[idx - 1]
            ax = self.fig.add_subplot(nrows, ncols, idx, projection=proj)
            self.axes.append(ax)
            idx += 1
        theme.apply_mpl_style(self.fig, self.axes)

    @property
    def ax(self):
        return self.axes[0]

    def refresh(self):
        theme.apply_mpl_style(self.fig, self.axes)
        self.draw_idle()


class StyledNavToolbar(NavToolbar):
    """Toolbar πλοήγησης matplotlib με σκούρο φόντο."""
    def __init__(self, canvas, parent=None):
        super().__init__(canvas, parent)
        self.setStyleSheet(
            f"background:{theme.BG_PANEL}; border:none; spacing:2px;"
        )


def labeled_slider(form, label, lo, hi, val, step=1, fmt="{}", suffix="",
                   on_change=None, scale=1.0):
    """Προσθέτει στο QFormLayout έναν slider με ζωντανή ετικέτα τιμής.

    scale: ο slider δουλεύει σε ακέραια· η εμφανιζόμενη τιμή = value*scale.
    Επιστρέφει (slider, value_label).
    """
    s = QSlider(Qt.Horizontal)
    s.setRange(int(lo), int(hi))
    s.setValue(int(val))
    s.setSingleStep(step)
    vlabel = QLabel(fmt.format(val * scale) + suffix)
    vlabel.setObjectName("ats_value")
    vlabel.setStyleSheet(f"color:{theme.ACCENT}; font-weight:600;")

    # Συγχώνευση: η ετικέτα ενημερώνεται αμέσως, αλλά ο (ακριβός) υπολογισμός
    # τρέχει μία φορά ανά κύκλο event loop με την ΤΕΛΕΥΤΑΙΑ τιμή — όσα ticks
    # κι αν μαζευτούν όσο σύρεται ο slider.
    from PySide6.QtCore import QTimer
    timer = QTimer(s)
    timer.setSingleShot(True)
    timer.setInterval(0)
    if on_change:
        timer.timeout.connect(lambda: on_change(s.value()))

    def _upd(v):
        vlabel.setText(fmt.format(v * scale) + suffix)
        if on_change:
            timer.start()

    s.valueChanged.connect(_upd)
    row = QHBoxLayout()
    name_lbl = QLabel(label)
    row.addWidget(name_lbl)
    row.addStretch()
    row.addWidget(vlabel)
    wrap = QWidget()
    wrap.setLayout(row)
    wrap._ats_param = (name_lbl, vlabel)   # για την εξαγωγή αναφοράς
    form.addRow(wrap)
    form.addRow(s)
    return s, vlabel


class ModulePage(QWidget):
    """Βασική σελίδα module: τίτλος + περιγραφή + (controls | canvas).

    Υποκλάσεις υλοποιούν build_controls(form) και build_canvas() και update_plot().
    """
    TITLE = "Module"
    SUBTITLE = ""
    DESCRIPTION = ""

    @staticmethod
    def _t(x):
        """TITLE/SUBTITLE μπορεί να είναι str ή (ελληνικά, english)."""
        if isinstance(x, (tuple, list)):
            return i18n.tr(*x)
        return x

    def __init__(self):
        super().__init__()
        root = QVBoxLayout(self)
        root.setContentsMargins(16, 14, 16, 14)
        root.setSpacing(10)

        root.addWidget(theme.heading(self._t(self.TITLE)))
        if self.SUBTITLE:
            root.addWidget(theme.body(self._t(self.SUBTITLE), color=theme.TEXT, size=13))
        root.addWidget(theme.hline())

        content = QHBoxLayout()
        content.setSpacing(14)

        # ----- αριστερό panel ελέγχου (scrollable) -----
        self.control_box = QWidget()
        self.control_form = QFormLayout(self.control_box)
        self.control_form.setSpacing(8)
        self.control_form.setLabelAlignment(Qt.AlignLeft)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setWidget(self.control_box)
        scroll.setMinimumWidth(330)
        scroll.setMaximumWidth(400)

        content.addWidget(scroll)
        self.control_scroll = scroll

        # ----- δεξιά: καμβάς -----
        self.canvas_container = QVBoxLayout()
        content.addLayout(self.canvas_container, stretch=1)

        root.addLayout(content, stretch=1)

        # χτίσιμο από υποκλάση
        self.build_controls(self.control_form)
        self.build_canvas()
        self.update_plot()
        i18n.translate_tree(self)

    # --- απόκρυψη πάνελ ελέγχου (λειτουργία παρουσίασης) ---
    def set_controls_visible(self, visible):
        self.control_scroll.setVisible(visible)

    # --- αναφορά εργαστηρίου -------------------------------------------------
    def page_title(self):
        return i18n.translate(self._t(self.TITLE))

    def collect_parameters(self):
        """Λίστα (όνομα, τιμή) από όλα τα controls του αριστερού πάνελ."""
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
        """Κείμενα ζωντανών αποτελεσμάτων (rich-text labels) χωρίς HTML."""
        import re, html
        res = []
        for w in self.control_box.findChildren(QLabel):
            t = w.text()
            if "<b>" in t and w.objectName() != "ats_value":
                t = re.sub(r"<br\s*/?>", "\n", t)
                t = html.unescape(re.sub(r"<[^>]+>", "", t))
                res.append(t.strip())
        return res

    def figures(self):
        return [c.figure for c in self.findChildren(FigureCanvas)]

    def export_report(self, path, author=""):
        """PDF αναφορά: σελίδα τίτλου με παραμέτρους/αποτελέσματα + όλα τα γραφήματα."""
        import datetime
        from matplotlib.backends.backend_pdf import PdfPages
        from matplotlib.figure import Figure as _Fig
        params = self.collect_parameters()
        reads = self.collect_readouts()
        with PdfPages(path) as pdf:
            cover = _Fig(figsize=(8.27, 11.69))
            ax = cover.add_axes([0.08, 0.05, 0.84, 0.9]); ax.axis("off")
            y = 0.98
            ax.text(0, y, "Antenna Theory Studio", fontsize=11, color="#00a886",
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
        # επαναφορά σκούρου θέματος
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

    # βοηθητικό για να μπει caption/θεωρία κάτω από τα controls
    def add_theory(self, html):
        self.control_form.addRow(theme.hline())
        self.control_form.addRow(theme.body(html, size=12))

    # βοηθητικό: κουμπί εξαγωγής δεδομένων σε CSV
    def add_export_button(self, data_fn, label="⤓ Εξαγωγή CSV"):
        """data_fn() -> (header:list[str], rows:list[tuple]).  Προσθέτει κουμπί
        που ανοίγει διάλογο αποθήκευσης και γράφει CSV. (PNG/PDF από την toolbar.)"""
        from PySide6.QtWidgets import QPushButton, QFileDialog
        import csv
        btn = QPushButton(label)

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
#  Βοηθητικά φόρμας (v3) — δίγλωσσες ετικέτες μέσω i18n.tr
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
    from PySide6.QtWidgets import QPushButton
    b = QPushButton(text)
    if secondary:
        b.setObjectName("secondary")
    b.clicked.connect(lambda *_: on_click())
    form.addRow(b)
    return b


def fslider(form, label, lo, hi, val, decimals=2, suffix="", on_change=None, steps=None):
    """Slider πραγματικών τιμών [lo, hi] (εσωτερικά ακέραιος). Επιστρέφει αντικείμενο
    με .value() σε πραγματικές μονάδες και .setValue(x)."""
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
    # η ετικέτα δείχνει πραγματική τιμή
    def _upd(v):
        lab.setText(("{:." + str(decimals) + "f}").format(lo + v * scale) + suffix)
    s.valueChanged.connect(_upd); _upd(s.value())
    return _F()


class Debounce:
    """Καθυστερημένη κλήση (για βαριούς υπολογισμούς σε sliders)."""

    def __init__(self, fn, ms=160):
        from PySide6.QtCore import QTimer
        self.t = QTimer(); self.t.setSingleShot(True); self.t.setInterval(ms)
        self.t.timeout.connect(fn)

    def __call__(self, *_):
        self.t.start()
