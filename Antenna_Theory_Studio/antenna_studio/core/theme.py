"""
core/theme.py
=============
Μοντέρνο σύστημα σχεδίασης (Design System) για εκπαιδευτική & μηχανική εφαρμογή
RF/Κεραιών — με προσεγμένο Dark & Light mode, ιεραρχία επιφανειών, τυπογραφία
υψηλής αναγνωσιμότητας, monospace τιμές τηλεμετρίας και εκλεπτυσμένα γραφήματα.
"""

from PySide6.QtGui import QPalette, QColor, QFont
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QGroupBox, QLabel, QFrame

UI_FONT = "'Segoe UI Variable', 'Segoe UI', 'Inter', 'Helvetica Neue', sans-serif"
MONO_FONT = "'Cascadia Mono', 'JetBrains Mono', 'Consolas', monospace"

THEMES = {
    "dark": dict(
        # 3-level surface elevation: Canvas (deepest) -> Panel/Card -> Elevated/Hover
        BG="#0f131a",
        BG_PANEL="#171d27",
        BG_CARD="#1c2330",
        BG_BASE="#0b0e14",
        HOVER_BG="#242c3b",
        ACCENT="#14dfb5",          # crisp teal-emerald
        ACCENT_SOFT="rgba(20, 223, 181, 0.14)",
        ACCENT_HOVER="#38f0c8",
        ACCENT_PRESS="#0cb894",
        ACCENT_FG="#071210",
        ACCENT2="#ffb347",         # warm amber
        ACCENT3="#ff5c8a",         # rose-magenta
        ACCENT4="#58a6ff",         # clean sky blue
        TEXT="#edf1f7",
        TEXT_DIM="#8f9bb0",
        TEXT_MUTED="#647087",
        GRID="#293244",
        BORDER="#283142",
        DANGER="#ff5a67",
        GOOD="#2ee59d",
        # Χρώματα υλικών φυσικών κεραιών
        COPPER="#e39449",
        METAL="#9cb0c9",
        SUBSTRATE="#2a6b52",
        DIELECTRIC="#4b84cc",
        GROUND="#6c788c",
    ),
    "light": dict(
        BG="#eef2f8",
        BG_PANEL="#ffffff",
        BG_CARD="#f8fafd",
        BG_BASE="#f2f5fa",
        HOVER_BG="#e4ebf5",
        ACCENT="#00897b",
        ACCENT_SOFT="rgba(0, 137, 123, 0.12)",
        ACCENT_HOVER="#00a393",
        ACCENT_PRESS="#006d62",
        ACCENT_FG="#ffffff",
        ACCENT2="#d97706",
        ACCENT3="#d81b60",
        ACCENT4="#1d6ce0",
        TEXT="#141b29",
        TEXT_DIM="#516078",
        TEXT_MUTED="#7a889e",
        GRID="#d5dde9",
        BORDER="#d2dbe8",
        DANGER="#d6303c",
        GOOD="#158a59",
        COPPER="#bd671a",
        METAL="#52647c",
        SUBSTRATE="#378562",
        DIELECTRIC="#356eb8",
        GROUND="#4c586b",
    ),
}

CURRENT_THEME = "dark"

BG = THEMES["dark"]["BG"]
BG_PANEL = THEMES["dark"]["BG_PANEL"]
BG_CARD = THEMES["dark"]["BG_CARD"]
BG_BASE = THEMES["dark"]["BG_BASE"]
HOVER_BG = THEMES["dark"]["HOVER_BG"]
ACCENT = THEMES["dark"]["ACCENT"]
ACCENT_SOFT = THEMES["dark"]["ACCENT_SOFT"]
ACCENT_HOVER = THEMES["dark"]["ACCENT_HOVER"]
ACCENT_PRESS = THEMES["dark"]["ACCENT_PRESS"]
ACCENT_FG = THEMES["dark"]["ACCENT_FG"]
ACCENT2 = THEMES["dark"]["ACCENT2"]
ACCENT3 = THEMES["dark"]["ACCENT3"]
ACCENT4 = THEMES["dark"]["ACCENT4"]
TEXT = THEMES["dark"]["TEXT"]
TEXT_DIM = THEMES["dark"]["TEXT_DIM"]
TEXT_MUTED = THEMES["dark"]["TEXT_MUTED"]
GRID = THEMES["dark"]["GRID"]
BORDER = THEMES["dark"]["BORDER"]
DANGER = THEMES["dark"]["DANGER"]
GOOD = THEMES["dark"]["GOOD"]
COPPER = THEMES["dark"]["COPPER"]
METAL = THEMES["dark"]["METAL"]
SUBSTRATE = THEMES["dark"]["SUBSTRATE"]
DIELECTRIC = THEMES["dark"]["DIELECTRIC"]
GROUND = THEMES["dark"]["GROUND"]


def is_light():
    return CURRENT_THEME == "light"


def build_stylesheet():
    return f"""
QMainWindow, QWidget {{
    background-color: {BG};
    color: {TEXT};
    font-family: {UI_FONT};
    font-size: 13px;
}}
QMenuBar {{
    background-color: {BG_PANEL};
    color: {TEXT};
    border-bottom: 1px solid {BORDER};
    padding: 3px 6px;
}}
QMenuBar::item {{ padding: 4px 10px; border-radius: 5px; }}
QMenuBar::item:selected {{ background-color: {HOVER_BG}; }}
QMenu {{
    background-color: {BG_PANEL};
    color: {TEXT};
    border: 1px solid {BORDER};
    border-radius: 8px;
    padding: 4px;
}}
QMenu::item {{ padding: 6px 24px 6px 12px; border-radius: 5px; }}
QMenu::item:selected {{ background-color: {ACCENT}; color: {ACCENT_FG}; }}
QMenu::separator {{ height: 1px; background: {BORDER}; margin: 4px 8px; }}

/* Cards & Groups */
QGroupBox {{
    border: 1px solid {BORDER};
    border-radius: 10px;
    margin-top: 14px;
    padding: 12px 10px 10px 10px;
    background-color: {BG_PANEL};
}}
QGroupBox::title {{
    subcontrol-origin: margin;
    left: 12px;
    padding: 0 6px;
    color: {ACCENT};
    font-weight: 600;
    font-size: 12px;
}}
QFrame#PageHeader {{
    background-color: {BG_PANEL};
    border: 1px solid {BORDER};
    border-radius: 10px;
}}
QFrame#SketchCard, QFrame#ControlCard, QFrame#CanvasCard, QFrame#TheoryCard {{
    background-color: {BG_PANEL};
    border: 1px solid {BORDER};
    border-radius: 10px;
}}
QFrame#GuideCard {{
    background-color: {BG_CARD};
    border: 1px solid {BORDER};
    border-left: 3px solid {ACCENT};
    border-radius: 9px;
}}
QFrame#KpiStrip {{
    background-color: {BG_PANEL};
    border: 1px solid {BORDER};
    border-radius: 10px;
}}
QFrame#KpiChip {{
    background-color: {BG_CARD};
    border: 1px solid {BORDER};
    border-radius: 8px;
}}

/* Typography */
QLabel {{ color: {TEXT}; background: transparent; }}
QLabel#ChapterBadge {{
    background-color: {ACCENT_SOFT};
    color: {ACCENT};
    border: 1px solid {ACCENT};
    border-radius: 10px;
    padding: 2px 9px;
    font-size: 11px;
    font-weight: 700;
}}
QLabel#ats_value {{
    color: {ACCENT};
    font-family: {MONO_FONT};
    font-size: 12px;
    font-weight: 700;
    background-color: {BG_CARD};
    border: 1px solid {BORDER};
    border-radius: 5px;
    padding: 1px 6px;
}}
QLabel#KpiKey {{
    color: {TEXT_DIM};
    font-size: 10px;
    font-weight: 600;
}}
QLabel#KpiVal {{
    color: {TEXT};
    font-family: {MONO_FONT};
    font-size: 12px;
    font-weight: 700;
}}

/* Inputs */
QComboBox, QSpinBox, QDoubleSpinBox, QLineEdit {{
    background-color: {BG_BASE};
    border: 1px solid {BORDER};
    border-radius: 7px;
    padding: 5px 8px;
    color: {TEXT};
    min-height: 20px;
}}
QComboBox:hover, QSpinBox:hover, QDoubleSpinBox:hover, QLineEdit:hover {{
    border-color: {TEXT_MUTED};
}}
QComboBox:focus, QSpinBox:focus, QDoubleSpinBox:focus, QLineEdit:focus {{
    border-color: {ACCENT};
}}
QComboBox::drop-down {{
    border: none;
    width: 22px;
}}
QComboBox QAbstractItemView {{
    background-color: {BG_PANEL};
    border: 1px solid {BORDER};
    selection-background-color: {ACCENT};
    selection-color: {ACCENT_FG};
    color: {TEXT};
    padding: 3px;
    outline: none;
}}

/* Buttons */
QPushButton {{
    background-color: {ACCENT};
    color: {ACCENT_FG};
    border: none;
    border-radius: 7px;
    padding: 7px 14px;
    font-weight: 600;
}}
QPushButton:hover {{ background-color: {ACCENT_HOVER}; }}
QPushButton:pressed {{ background-color: {ACCENT_PRESS}; }}
QPushButton#secondary {{
    background-color: {BG_CARD};
    color: {TEXT};
    border: 1px solid {BORDER};
    font-weight: 500;
}}
QPushButton#secondary:hover {{
    background-color: {HOVER_BG};
    border-color: {ACCENT};
}}
QPushButton#pill {{
    background-color: {BG_CARD};
    color: {TEXT_DIM};
    border: 1px solid {BORDER};
    border-radius: 6px;
    padding: 4px 9px;
    font-size: 11px;
    font-weight: 600;
}}
QPushButton#pill:hover {{
    color: {TEXT};
    background-color: {HOVER_BG};
    border-color: {ACCENT};
}}
QPushButton#pill:checked {{
    background-color: {ACCENT_SOFT};
    color: {ACCENT};
    border-color: {ACCENT};
}}
QPushButton#toolbtn {{
    background-color: transparent;
    color: {TEXT_DIM};
    border: 1px solid transparent;
    border-radius: 6px;
    padding: 3px 8px;
    font-size: 11px;
    font-weight: 600;
}}
QPushButton#toolbtn:hover {{
    background-color: {HOVER_BG};
    color: {TEXT};
    border-color: {BORDER};
}}
QPushButton#toolbtn:checked {{
    background-color: {ACCENT_SOFT};
    color: {ACCENT};
    border-color: {ACCENT};
}}

/* Sliders */
QSlider::groove:horizontal {{
    height: 5px;
    background: {GRID};
    border-radius: 3px;
}}
QSlider::handle:horizontal {{
    background: {ACCENT};
    border: 2px solid {BG_PANEL};
    width: 15px;
    height: 15px;
    margin: -6px 0;
    border-radius: 8px;
}}
QSlider::handle:horizontal:hover {{
    background: {ACCENT_HOVER};
}}
QSlider::sub-page:horizontal {{
    background: {ACCENT};
    border-radius: 3px;
}}

/* Navigation Tree & Lists */
QTreeWidget {{
    background-color: transparent;
    border: none;
    outline: 0;
    font-size: 12.5px;
    padding: 2px 0;
}}
QTreeWidget::item {{
    padding: 6px 8px;
    border-radius: 7px;
    margin: 1px 2px;
    color: {TEXT_DIM};
}}
QTreeWidget::item:hover {{
    background-color: {HOVER_BG};
    color: {TEXT};
}}
QTreeWidget::item:selected {{
    background-color: {ACCENT};
    color: {ACCENT_FG};
    font-weight: 600;
}}
QListWidget {{
    background-color: {BG_BASE};
    border: none;
    outline: 0;
    padding: 6px;
    font-size: 13px;
}}
QListWidget::item {{ padding: 8px 12px; border-radius: 7px; margin: 2px 4px; color: {TEXT_DIM}; }}
QListWidget::item:selected {{ background-color: {ACCENT}; color: {ACCENT_FG}; font-weight: 600; }}
QListWidget::item:hover {{ background-color: {HOVER_BG}; }}

/* Checkboxes */
QCheckBox {{ spacing: 8px; color: {TEXT}; }}
QCheckBox::indicator {{
    width: 16px; height: 16px; border-radius: 5px;
    border: 1px solid {BORDER}; background: {BG_BASE};
}}
QCheckBox::indicator:hover {{ border-color: {ACCENT}; }}
QCheckBox::indicator:checked {{ background: {ACCENT}; border: 1px solid {ACCENT}; }}

/* Scrollbars & Splitters */
QScrollArea {{ border: none; background: transparent; }}
QScrollBar:vertical {{ background: transparent; width: 8px; margin: 2px; }}
QScrollBar::handle:vertical {{ background: {GRID}; border-radius: 4px; min-height: 28px; }}
QScrollBar::handle:vertical:hover {{ background: {ACCENT}; }}
QScrollBar::add-line, QScrollBar::sub-line {{ height: 0; }}
QScrollBar:horizontal {{ background: transparent; height: 8px; margin: 2px; }}
QScrollBar::handle:horizontal {{ background: {GRID}; border-radius: 4px; min-width: 28px; }}
QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {{ width: 0; }}

QSplitter::handle {{ background: transparent; }}
QSplitter::handle:hover {{ background: {ACCENT}; border-radius: 2px; }}

/* Tabs */
QTabWidget::pane {{ border: 1px solid {BORDER}; border-radius: 8px; background: {BG_PANEL}; }}
QTabBar::tab {{
    background: {BG_CARD}; color: {TEXT_DIM}; padding: 7px 14px;
    border-top-left-radius: 7px; border-top-right-radius: 7px; margin-right: 3px;
    border: 1px solid {BORDER}; border-bottom: none;
}}
QTabBar::tab:selected {{ background: {ACCENT}; color: {ACCENT_FG}; font-weight: 600; border-color: {ACCENT}; }}
"""


STYLESHEET = build_stylesheet()


def set_theme(name):
    """Ενεργοποιεί το θέμα 'dark' ή 'light' και ενημερώνει όλες τις σταθερές."""
    global CURRENT_THEME, STYLESHEET
    key = "light" if str(name).lower().startswith("l") else "dark"
    CURRENT_THEME = key
    pal = THEMES[key]
    g = globals()
    for k, v in pal.items():
        g[k] = v
    STYLESHEET = build_stylesheet()
    return key


def get_stylesheet():
    return build_stylesheet()


class StudioPalette(QPalette):
    def __init__(self, mode=None):
        super().__init__()
        pal = THEMES["light" if (mode or CURRENT_THEME) == "light" else "dark"]
        self.setColor(QPalette.Window, QColor(pal["BG"]))
        self.setColor(QPalette.WindowText, QColor(pal["TEXT"]))
        self.setColor(QPalette.Base, QColor(pal["BG_BASE"]))
        self.setColor(QPalette.AlternateBase, QColor(pal["BG_PANEL"]))
        self.setColor(QPalette.ToolTipBase, QColor(pal["BG_PANEL"]))
        self.setColor(QPalette.ToolTipText, QColor(pal["TEXT"]))
        self.setColor(QPalette.Text, QColor(pal["TEXT"]))
        self.setColor(QPalette.Button, QColor(pal["BG_PANEL"]))
        self.setColor(QPalette.ButtonText, QColor(pal["TEXT"]))
        self.setColor(QPalette.Highlight, QColor(pal["ACCENT"]))
        self.setColor(QPalette.HighlightedText, QColor(pal["ACCENT_FG"]))
        self.setColor(QPalette.Link, QColor(pal["ACCENT4"]))


class DarkPalette(StudioPalette):
    def __init__(self):
        super().__init__("dark")


class LightPalette(StudioPalette):
    def __init__(self):
        super().__init__("light")


def get_palette():
    return StudioPalette(CURRENT_THEME)


def fdtd_colormap():
    """Προσαρμοσμένος EM χρωματικός χάρτης FDTD: σκοτεινό κέντρο στο Dark mode (όχι λευκό!)."""
    from matplotlib.colors import LinearSegmentedColormap
    if is_light():
        return LinearSegmentedColormap.from_list(
            "ats_fdtd_light",
            ["#9d174d", "#e11d48", "#fb7185", "#f8fafc", "#38bdf8", "#0284c7", "#1e3a8a"],
            N=256,
        )
    return LinearSegmentedColormap.from_list(
        "ats_fdtd_dark",
        ["#ffd166", "#ff4d79", "#8c1d4b", "#10141d", "#0b5c73", "#00d8ff", "#c4ffff"],
        N=256,
    )


def apply_mpl_style(fig, axes=None):
    """Εφαρμόζει καθαρό, μοντέρνο στυλ RF οργάνου σε Figure/Axes."""
    fig.patch.set_facecolor(BG_PANEL)
    if axes is None:
        axes = fig.get_axes()
    if not isinstance(axes, (list, tuple)):
        axes = [axes]
    for ax in axes:
        ax.set_facecolor(BG_BASE)
        is_polar = getattr(ax, "name", "") == "polar"
        for name, spine in ax.spines.items():
            if not is_polar and name in ("top", "right"):
                spine.set_visible(False)
            else:
                spine.set_color(BORDER)
                spine.set_linewidth(0.9)
        ax.tick_params(colors=TEXT_DIM, labelsize=8.5, length=3.5, width=0.8)
        ax.xaxis.label.set_color(TEXT_DIM)
        ax.yaxis.label.set_color(TEXT_DIM)
        ax.xaxis.label.set_fontsize(9)
        ax.yaxis.label.set_fontsize(9)
        ax.title.set_color(TEXT)
        ax.title.set_fontweight("semibold")
        ax.title.set_fontsize(10)
        if hasattr(ax, "zaxis"):
            try:
                ax.zaxis.label.set_color(TEXT_DIM)
                ax.zaxis.set_tick_params(colors=TEXT_DIM, labelsize=8)
                for pane in (ax.xaxis.pane, ax.yaxis.pane, ax.zaxis.pane):
                    pane.set_facecolor(BG_BASE)
                    pane.set_edgecolor(BORDER)
            except Exception:
                pass


def heading(text, size=14, color=None):
    from . import i18n
    c = TEXT if color is None else color
    lbl = QLabel(i18n.translate(text))
    f = QFont()
    f.setPointSize(max(6, int(round(size * i18n.FONT_SCALE))))
    f.setBold(True)
    lbl.setFont(f)
    lbl.setStyleSheet(f"color: {c}; background: transparent;")
    return lbl


def body(text, color=None, size=12, wrap=True):
    from . import i18n
    c = TEXT_DIM if color is None else color
    lbl = QLabel(i18n.translate(text))
    lbl.setWordWrap(wrap)
    lbl.setStyleSheet(f"color: {c}; font-size: {size}px; background: transparent;")
    lbl.setTextFormat(Qt.RichText)
    return lbl


def hline():
    line = QFrame()
    line.setFrameShape(QFrame.HLine)
    line.setStyleSheet(f"color: {BORDER}; background: {BORDER}; margin: 4px 0;")
    line.setFixedHeight(1)
    return line


def group(title):
    return QGroupBox(title)


def readout_label():
    """Τυποποιημένο πλαίσιο ζωντανών αποτελεσμάτων (rich text + καθαρή μορφοποίηση)."""
    lbl = QLabel()
    lbl.setObjectName("ats_readout")
    lbl.setWordWrap(True)
    lbl.setTextFormat(Qt.RichText)
    lbl.setStyleSheet(
        f"font-size:12px; color:{TEXT}; background:{BG_CARD}; border:1px solid {BORDER};"
        f"border-left: 3px solid {ACCENT}; border-radius:8px; padding:9px 10px; margin-top:4px;")
    return lbl


def style_polar(ax, title=None, rmax=None):
    """Κοινή μορφοποίηση πολικού άξονα (θ από τον άξονα z, δεξιόστροφα)."""
    ax.set_theta_zero_location("N")
    ax.set_theta_direction(-1)
    ax.set_facecolor(BG_BASE)
    ax.tick_params(colors=TEXT_DIM, labelsize=8)
    ax.grid(color=GRID, alpha=0.65, linewidth=0.7)
    if rmax is not None:
        ax.set_ylim(0, rmax)
    if title:
        ax.set_title(title, color=TEXT, fontsize=9.5, fontweight="semibold", pad=10)


def legend(ax, **kw):
    kw.setdefault("fontsize", 8)
    kw.setdefault("framealpha", 0.90)
    return ax.legend(facecolor=BG_PANEL, edgecolor=BORDER, labelcolor=TEXT, **kw)


def light_print_style(fig):
    """Μετατρέπει προσωρινά ένα figure σε φωτεινό για εκτύπωση/PDF."""
    from matplotlib.text import Text
    from matplotlib.lines import Line2D
    fig.patch.set_facecolor("white")
    for ax in fig.get_axes():
        ax.set_facecolor("white")
        for sp in ax.spines.values():
            sp.set_color("#555555")
        ax.tick_params(colors="#222222")
        for gl in ax.get_xgridlines() + ax.get_ygridlines():
            gl.set_color("#cccccc")
        leg = ax.get_legend()
        if leg is not None:
            leg.get_frame().set_facecolor("white")
            leg.get_frame().set_edgecolor("#999999")
    light_text_set = {THEMES["dark"]["TEXT"].lower(), THEMES["dark"]["TEXT_DIM"].lower(),
                      "#e6e6e6", "#edf1f7", "w", "white"}
    for t in fig.findobj(Text):
        c = t.get_color()
        if isinstance(c, str) and c.lower() in light_text_set:
            t.set_color("#111111")
        bb = t.get_bbox_patch()
        if bb is not None and isinstance(bb.get_facecolor(), tuple):
            bb.set_facecolor("#f4f4f4")
    for ln in fig.findobj(Line2D):
        c = ln.get_color()
        if isinstance(c, str) and c.lower() in light_text_set:
            ln.set_color("#111111")


def fill(ax, x, y, color=None, alpha=0.2, max_points=720):
    """Γρήγορο γέμισμα περιγράμματος (πολύγωνο απευθείας σε πολικούς άξονες)."""
    c = ACCENT if color is None else color
    if getattr(ax, "name", "") != "polar":
        return ax.fill(x, y, color=c, alpha=alpha)
    from matplotlib.patches import Polygon
    import numpy as _np
    x = _np.asarray(x, dtype=float)
    y = _np.asarray(y, dtype=float)
    step = max(1, len(x) // max_points)
    pts = _np.column_stack([x[::step], y[::step]])
    poly = Polygon(pts, closed=True, facecolor=c, edgecolor="none", alpha=alpha,
                   transform=ax.transData)
    ax.add_artist(poly)
    return [poly]
