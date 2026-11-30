"""
Antenna Theory Studio v4 — κεντρικό παράθυρο.

Επαγγελματική διάταξη RF Studio με αναδιπλούμενο δέντρο κεφαλαίων (accordion),
άμεσες συντομεύσεις (Dark/Light, EL/EN, Φυσική όψη, PDF), 40 σελίδες με lazy
φόρτωση, presets JSON (Ctrl+S / Ctrl+O) και πλήρη διατήρηση κατάστασης.

Εκτέλεση:  python -m antenna_studio.main   ή   python run.py
"""

import importlib
import json
import sys
import traceback

from PySide6.QtWidgets import (QApplication, QMainWindow, QWidget, QHBoxLayout,
                               QVBoxLayout, QTreeWidget, QTreeWidgetItem,
                               QStackedWidget, QLabel, QLineEdit, QFileDialog,
                               QInputDialog, QMessageBox, QTextEdit, QPushButton,
                               QFrame)
from PySide6.QtCore import Qt, QSettings, Signal
from PySide6.QtGui import QFont, QAction, QKeySequence, QActionGroup

from . import __version__
from .core import theme, i18n
from .core.i18n import tr

# Εικονίδια ανά ενότητα για άμεση οπτική αναγνώριση στο sidebar
SECTION_ICONS = [
    "⚡", "🌐", "📏", "⭕", "📶", "🎛", "📡", "📣", "🟧", "🛰", "🌊", "🎓"
]

# Δομή πλοήγησης (ακριβώς οι 40 σελίδες — καμία προσθήκη/αφαίρεση):
NAV = [
    (("ΚΕΦ. 1 — Κεραίες", "CH. 1 — Antennas"), [
        (("Μηχανισμός & ρεύμα", "Mechanism & current"), "ch1_radiation:Chapter1Radiation"),
    ]),
    (("ΚΕΦ. 2 — Θεμελιώδεις Παράμετροι", "CH. 2 — Fundamental Parameters"), [
        (("Διάγραμμα ακτινοβολίας", "Radiation pattern"), "ch2_pattern:Chapter2Pattern"),
        (("Πεδιακές περιοχές", "Field regions"), "ch2_regions:Chapter2Regions"),
        (("Κατευθυντικότητα", "Directivity"), "ch2_directivity:Chapter2Directivity"),
        (("Πόλωση (ζωντανή)", "Polarization (live)"), "ch2_polarization:Chapter2Polarization"),
        (("PLF — σύζευξη πόλωσης", "PLF — polarization match"), "ch2_plf:Chapter2PLF"),
        (("Friis & Ραντάρ (RCS)", "Friis & Radar (RCS)"), "ch2_friis:Chapter2Friis"),
    ]),
    (("ΚΕΦ. 4 — Γραμμικές Κεραίες", "CH. 4 — Linear Wire Antennas"), [
        (("Δίπολο & αντίσταση", "Dipole & resistance"), "ch4_dipole:Chapter4Dipole"),
        (("MoM 3D — πραγματικό ρεύμα & Zin", "MoM 3D — true current & Zin"), "ch4_mom:MoMDipole"),
        (("Θεωρία ειδώλων", "Image theory"), "ch4_image:Chapter4Image"),
    ]),
    (("ΚΕΦ. 5 — Βρόχοι", "CH. 5 — Loop Antennas"), [
        (("Μικρός & μεγάλος βρόχος", "Small & large loop"), "ch5_loop:LoopAntenna"),
    ]),
    (("ΚΕΦ. 6–7 — Στοιχειοκεραίες", "CH. 6–7 — Arrays"), [
        (("Ομοιόμορφη — Beamsteering", "Uniform — beamsteering"), "ch6_array:Chapter6Array"),
        (("Σύνθεση (Binomial/Dolph)", "Synthesis (Binomial/Dolph)"), "ch6_synthesis:Chapter6Synthesis"),
        (("Taylor & Woodward–Lawson", "Taylor & Woodward–Lawson"), "ch6_taylor_wl:TaylorWoodward"),
        (("Schelkunoff (μοναδιαίος κύκλος)", "Schelkunoff (unit circle)"), "ch6_schelkunoff:SchelkunoffSynthesis"),
        (("Beam Squint (Phase vs TTD)", "Beam Squint (Phase vs TTD)"), "ch6_squint:BeamSquintPage"),
        (("Πολλαπλασιασμός διαγραμμάτων", "Pattern multiplication"), "ch6_pattern_mult:Chapter6PatternMult"),
        (("Επίπεδη M×N", "Planar M×N"), "ch6_planar:Chapter6Planar"),
        (("Χώρος u–v & grating lobes", "u–v space & grating lobes"), "ch6_uv:UVSpace"),
        (("Κβάντιση φάσης & βλάβες", "Phase quantization & failures"), "ch6_impairments:ArrayImpairments"),
    ]),
    (("ΚΕΦ. 8–9 — Σύζευξη & Προσαρμογή", "CH. 8–9 — Coupling & Matching"), [
        (("Αμοιβαία σύζευξη & Z σάρωσης", "Mutual coupling & scan Z"), "ch8_coupling:MutualCoupling"),
        (("Smith chart & προσαρμογή", "Smith chart & matching"), "ch9_smith:SmithMatching"),
    ]),
    (("ΚΕΦ. 10–11 — Yagi, Helix & LPDA", "CH. 10–11 — Yagi, Helix & LPDA"), [
        (("Yagi–Uda (MoM + Optimizer)", "Yagi–Uda (MoM + Optimizer)"), "ch10_yagi:YagiUda"),
        (("Ελικοειδής κεραία (Helix CP)", "Helical antenna (CP)"), "ch10_helix:HelicalAntenna"),
        (("Log-periodic δίπολα (LPDA)", "Log-periodic dipoles (LPDA)"), "ch11_lpda:LogPeriodic"),
    ]),
    (("ΚΕΦ. 12–13 — Ανοίγματα, Σχισμές & Χοάνες", "CH. 12–13 — Apertures, Slots & Horns"), [
        (("Ορθογώνιο άνοιγμα", "Rectangular aperture"), "ch12_aperture:ApertureAntenna"),
        (("Σχισμοκεραία & Babinet", "Slot antenna & Babinet"), "ch12_slot:SlotBabinet"),
        (("Σχεδιαστής πυραμιδικής χοάνης", "Pyramidal horn designer"), "ch13_horn:HornDesigner"),
    ]),
    (("ΚΕΦ. 14 — Μικροταινίας", "CH. 14 — Microstrip"), [
        (("Σχεδιαστής patch (S11 & CAD)", "Patch designer (S11 & CAD)"), "ch14_patch:Chapter14Patch"),
        (("Κυκλικό patch", "Circular patch"), "ch14_circular:Chapter14Circular"),
    ]),
    (("ΚΕΦ. 15–16 — Ανακλαστήρες & Έξυπνες", "CH. 15–16 — Reflectors & Smart/5G"), [
        (("Παραβολικός ανακλαστήρας", "Parabolic reflector"), "ch15_reflector:ReflectorAntenna"),
        (("Έξυπνες κεραίες (MVDR/MUSIC/MIMO)", "Smart antennas (MVDR/MUSIC/MIMO)"), "ch16_smart_mimo:SmartMIMO"),
    ]),
    (("ΠΡΟΣΟΜΟΙΩΣΗ & ΜΕΤΡΗΣΕΙΣ", "SIMULATION & MEASUREMENT"), [
        (("FDTD 2D — διαδραστικά κύματα", "FDTD 2D — interactive waves"), "fdtd_sandbox:FDTDSandbox"),
        (("Μέτρηση vs θεωρία (VNA/TDR/CSV)", "Measurement vs theory (VNA/TDR/CSV)"), "measurement:MeasurementCompare"),
    ]),
    (("ΔΙΔΑΣΚΑΛΙΑ", "TEACHING"), [
        (("Καθοδηγούμενα εργαστήρια", "Guided labs"), "labs:GuidedLabs"),
        (("Πρόβλεψη → αποκάλυψη", "Predict → reveal"), "predict:PredictReveal"),
        (("Γεννήτρια ασκήσεων", "Problem generator"), "problems_page:ProblemGenerator"),
        (("Βήμα-προς-βήμα (LaTeX)", "Step-by-step (LaTeX)"), "derivation:DerivationStudio"),
        (("Quiz — εξάσκηση", "Quiz — practice"), "quiz:QuizMode"),
        (("Οπτικοποιητής εννοιών (MCQ)", "Concept visualizer (MCQ)"), "mcq:MCQGallery"),
    ]),
]


def load_class(spec):
    mod, cls = spec.split(":")
    return getattr(importlib.import_module(f".modules.{mod}", __package__), cls)


class ChapterNavTree(QTreeWidget):
    """Αναδιπλούμενο δέντρο κεφαλαίων (accordion) χωρίς οριζόντιο scrollbar,
    με συμβατότητα setCurrentRow / currentRow για τα tests."""

    pageSelected = Signal(int)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setHeaderHidden(True)
        self.setIndentation(14)
        self.setAnimated(True)
        self.setExpandsOnDoubleClick(False)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.setTextElideMode(Qt.ElideRight)
        self._row_to_item = {}
        self._current_row = -1
        self.itemClicked.connect(self._on_clicked)
        self.currentItemChanged.connect(self._on_current_changed)

    def register_leaf(self, row_id, item):
        self._row_to_item[row_id] = item
        item.setData(0, Qt.UserRole + 1, row_id)

    def clear_entries(self):
        self.clear()
        self._row_to_item.clear()
        self._current_row = -1

    def _on_clicked(self, item, _col):
        if item.childCount() > 0:
            item.setExpanded(not item.isExpanded())

    def _on_current_changed(self, cur, _prev):
        if cur is None:
            return
        row_id = cur.data(0, Qt.UserRole + 1)
        if row_id is not None:
            self._current_row = int(row_id)
            self.pageSelected.emit(self._current_row)

    def setCurrentRow(self, row_id):
        it = self._row_to_item.get(row_id)
        if it is None:
            return
        parent = it.parent()
        if parent is not None:
            parent.setExpanded(True)
        self._current_row = int(row_id)
        self.setCurrentItem(it)
        self.scrollToItem(it)

    def currentRow(self):
        return self._current_row


class ErrorPage(QWidget):
    """Εμφανίζεται αν μια σελίδα αποτύχει να φορτώσει — η εφαρμογή δεν κλείνει."""

    def __init__(self, spec, tb):
        super().__init__()
        self._ats_error = tb
        lay = QVBoxLayout(self)
        lay.addWidget(theme.heading(tr("Σφάλμα φόρτωσης σελίδας", "Page failed to load"),
                                    color=theme.DANGER))
        lay.addWidget(theme.body(spec))
        box = QTextEdit(); box.setReadOnly(True); box.setPlainText(tb)
        lay.addWidget(box)


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        i18n.install_hooks()
        self.settings = QSettings("AntennaTheoryStudio", "ATS")
        self.resize(1520, 950)
        self._presentation = False
        self._controls_visible = True
        self._sketch_visible = str(self.settings.value("show_sketch", "true")).lower() != "false"
        self._saved_states = {}

        central = QWidget()
        self.setCentralWidget(central)
        root = QHBoxLayout(central)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        # ----- Sidebar (Company-grade collapsible chapter rail) -----
        self.side = QFrame()
        self.side.setObjectName("Sidebar")
        self.side.setFixedWidth(248)
        side_l = QVBoxLayout(self.side)
        side_l.setContentsMargins(12, 12, 12, 10)
        side_l.setSpacing(8)

        # Brand row + version badge
        brand_row = QHBoxLayout()
        brand_row.setContentsMargins(0, 0, 0, 0)
        brand_row.setSpacing(6)
        self.title_lbl = QLabel()
        brand_row.addWidget(self.title_lbl, stretch=1)
        self.ver_pill = QLabel(f"v{__version__.split('.')[0]}")
        self.ver_pill.setObjectName("ChapterBadge")
        brand_row.addWidget(self.ver_pill)
        side_l.addLayout(brand_row)

        self.sub_lbl = QLabel()
        side_l.addWidget(self.sub_lbl)

        self.search = QLineEdit()
        self.search.setClearButtonEnabled(True)
        self.search.textChanged.connect(self._filter)
        side_l.addWidget(self.search)

        self.nav = ChapterNavTree()
        side_l.addWidget(self.nav, stretch=1)

        # Κάτω μπάρα γρήγορων εργαλείων (Theme · EL/EN · Sketch · PDF)
        side_l.addWidget(theme.hline())
        quick = QHBoxLayout()
        quick.setContentsMargins(0, 2, 0, 0)
        quick.setSpacing(5)
        self.theme_btn = QPushButton()
        self.theme_btn.setObjectName("pill")
        self.theme_btn.setCursor(Qt.PointingHandCursor)
        self.theme_btn.clicked.connect(self.toggle_theme)
        quick.addWidget(self.theme_btn, stretch=1)

        self.lang_btn = QPushButton()
        self.lang_btn.setObjectName("pill")
        self.lang_btn.setCursor(Qt.PointingHandCursor)
        self.lang_btn.clicked.connect(lambda: self.set_language("en" if i18n.LANG == "el" else "el"))
        quick.addWidget(self.lang_btn)

        self.sketch_btn = QPushButton("📐")
        self.sketch_btn.setObjectName("pill")
        self.sketch_btn.setCheckable(True)
        self.sketch_btn.setChecked(self._sketch_visible)
        self.sketch_btn.setCursor(Qt.PointingHandCursor)
        self.sketch_btn.clicked.connect(self.toggle_sketch)
        quick.addWidget(self.sketch_btn)

        self.pdf_btn = QPushButton("PDF")
        self.pdf_btn.setObjectName("pill")
        self.pdf_btn.setCursor(Qt.PointingHandCursor)
        self.pdf_btn.clicked.connect(self.export_report)
        quick.addWidget(self.pdf_btn)
        side_l.addLayout(quick)

        self.stack = QStackedWidget()
        root.addWidget(self.side)
        root.addWidget(self.stack, stretch=1)

        self.nav.pageSelected.connect(self._navigate)
        self._style_sidebar()
        self._build_menus()
        self._build_nav()

    def _style_sidebar(self):
        self.side.setStyleSheet(
            f"#Sidebar {{ background:{theme.BG_PANEL}; border-right:1px solid {theme.BORDER}; }}")
        self.title_lbl.setStyleSheet(
            f"color:{theme.TEXT}; font-size:15px; font-weight:700; background:transparent;")
        self.sub_lbl.setStyleSheet(
            f"color:{theme.TEXT_DIM}; font-size:11px; margin-bottom:2px; background:transparent;")
        self.theme_btn.setText(tr("☀ Φωτεινό", "☀ Light") if not theme.is_light() else tr("🌙 Σκούρο", "🌙 Dark"))
        self.theme_btn.setToolTip(tr("Εναλλαγή Dark / Light (Ctrl+T)", "Toggle Dark / Light (Ctrl+T)"))
        self.lang_btn.setText("EN" if i18n.LANG == "el" else "EL")
        self.lang_btn.setToolTip(tr("Αλλαγή γλώσσας (EL / EN)", "Switch language (EL / EN)"))
        self.sketch_btn.setChecked(self._sketch_visible)
        self.sketch_btn.setToolTip(tr("Φυσική όψη κεραίας (F8)", "Physical antenna view (F8)"))
        self.pdf_btn.setToolTip(tr("Εξαγωγή αναφοράς PDF (Ctrl+P)", "Export PDF report (Ctrl+P)"))

    # ------------------------------------------------------------------ menus
    def _build_menus(self):
        mb = self.menuBar()
        mb.clear()
        m_file = mb.addMenu(tr("&Αρχείο", "&File"))
        a = QAction(tr("Αποθήκευση preset (JSON)…", "Save preset (JSON)…"), self)
        a.setShortcut(QKeySequence("Ctrl+S")); a.triggered.connect(self.save_preset)
        m_file.addAction(a)
        a = QAction(tr("Φόρτωση preset (JSON)…", "Load preset (JSON)…"), self)
        a.setShortcut(QKeySequence("Ctrl+O")); a.triggered.connect(self.load_preset)
        m_file.addAction(a)
        m_file.addSeparator()
        a = QAction(tr("Εξαγωγή αναφοράς PDF…", "Export PDF report…"), self)
        a.setShortcut(QKeySequence("Ctrl+P")); a.triggered.connect(self.export_report)
        m_file.addAction(a)
        a = QAction(tr("Εξαγωγή γραφήματος PNG…", "Export figure PNG…"), self)
        a.setShortcut(QKeySequence("Ctrl+E")); a.triggered.connect(self.export_png)
        m_file.addAction(a)
        m_file.addSeparator()
        a = QAction(tr("Έξοδος", "Quit"), self)
        a.setShortcut(QKeySequence("Ctrl+Q")); a.triggered.connect(self.close)
        m_file.addAction(a)

        m_view = mb.addMenu(tr("&Προβολή", "&View"))
        self.act_theme = QAction(tr("Φωτεινό θέμα (Light mode)", "Light mode"), self)
        self.act_theme.setCheckable(True); self.act_theme.setChecked(theme.is_light())
        self.act_theme.setShortcut(QKeySequence("Ctrl+T"))
        self.act_theme.triggered.connect(lambda checked: self.set_theme("light" if checked else "dark"))
        m_view.addAction(self.act_theme)

        self.act_sketch = QAction(tr("Ζωντανή φυσική όψη κεραίας", "Live physical antenna sketch"), self)
        self.act_sketch.setCheckable(True); self.act_sketch.setChecked(self._sketch_visible)
        self.act_sketch.setShortcut(QKeySequence("F8"))
        self.act_sketch.triggered.connect(self.toggle_sketch)
        m_view.addAction(self.act_sketch)

        a = QAction(tr("Ανταλλαγή θέσης: Ζωντανό κύμα ↔ Γραφήματα", "Swap position: Live wave ↔ Plots"), self)
        a.setShortcut(QKeySequence("F9"))
        a.triggered.connect(self.toggle_swap_view)
        m_view.addAction(a)
        m_view.addSeparator()

        self.act_present = QAction(tr("Λειτουργία παρουσίασης (projector)", "Presentation mode (projector)"), self)
        self.act_present.setCheckable(True); self.act_present.setChecked(self._presentation)
        self.act_present.setShortcut(QKeySequence("F5"))
        self.act_present.triggered.connect(self.toggle_presentation)
        m_view.addAction(self.act_present)
        a = QAction(tr("Απόκρυψη/εμφάνιση πάνελ ελέγχου", "Hide/show control panel"), self)
        a.setShortcut(QKeySequence("F6")); a.triggered.connect(self.toggle_controls)
        m_view.addAction(a)
        a = QAction(tr("Απόκρυψη/εμφάνιση πλοήγησης", "Hide/show navigation"), self)
        a.setShortcut(QKeySequence("F7"))
        a.triggered.connect(self.toggle_sidebar)
        m_view.addAction(a)
        a = QAction(tr("Πλήρης οθόνη", "Full screen"), self)
        a.setShortcut(QKeySequence("F11"))
        a.triggered.connect(lambda: self.showNormal() if self.isFullScreen() else self.showFullScreen())
        m_view.addAction(a)
        a = QAction(tr("Αναζήτηση σελίδας", "Find page"), self)
        a.setShortcut(QKeySequence("Ctrl+F")); a.triggered.connect(self.search.setFocus)
        m_view.addAction(a)

        m_lang = mb.addMenu(tr("&Γλώσσα", "&Language"))
        grp = QActionGroup(self)
        for code, name in (("el", "Ελληνικά"), ("en", "English")):
            act = QAction(name, self, checkable=True)
            act.setChecked(i18n.LANG == code)
            act.triggered.connect(lambda _=False, c=code: self.set_language(c))
            grp.addAction(act); m_lang.addAction(act)

        m_help = mb.addMenu(tr("&Βοήθεια", "&Help"))
        a = QAction(tr("Οδηγός τρέχουσας σελίδας (?)", "Current page guide (?)"), self)
        a.setShortcut(QKeySequence("F1"))
        a.triggered.connect(self.toggle_page_guide)
        m_help.addAction(a)
        m_help.addSeparator()
        a = QAction(tr("Συντομεύσεις", "Shortcuts"), self); a.triggered.connect(self._shortcuts)
        m_help.addAction(a)
        a = QAction(tr("Σχετικά", "About"), self); a.triggered.connect(self._about)
        m_help.addAction(a)

    # -------------------------------------------------------------------- nav
    def _snapshot_states(self):
        for row, page in getattr(self, "_pages", {}).items():
            spec = self._factories.get(row)
            if spec and hasattr(page, "save_state"):
                try:
                    self._saved_states[spec] = page.save_state()
                except Exception:
                    pass

    def _build_nav(self, keep_spec=None):
        self._snapshot_states()
        self.setWindowTitle(f"Antenna Theory Studio {__version__} — "
                            + tr("Θεωρία Κεραιών (Balanis)", "Antenna Theory (Balanis)"))
        self.title_lbl.setText("📡 Antenna Studio")
        self.sub_lbl.setText(tr("Θεωρία & Σχεδίαση Κεραιών", "Antenna Theory & Design Studio"))
        self.search.setPlaceholderText(tr("🔍 Αναζήτηση ενότητας… (Ctrl+F)", "🔍 Search modules… (Ctrl+F)"))
        self.search.setToolTip(tr("Πληκτρολόγησε λέξη-κλειδί (π.χ. patch, Smith, Yagi, MIMO) για γρήγορο φιλτράρισμα",
                                  "Type a keyword (e.g. patch, Smith, Yagi, MIMO) to filter modules"))
        self.nav.blockSignals(True)
        self.nav.clear_entries()
        while self.stack.count():
            w = self.stack.widget(0); self.stack.removeWidget(w); w.deleteLater()
        self._row_to_stack, self._factories, self._pages, self._specs = {}, {}, {}, {}
        self._chapter_items = []

        row_id = 0
        for s_idx, (header, items) in enumerate(NAV):
            icon = SECTION_ICONS[s_idx % len(SECTION_ICONS)]
            hdr = QTreeWidgetItem(self.nav, [f"{icon}  {tr(*header)}"])
            hdr.setFlags(Qt.ItemIsEnabled)
            f = QFont(); f.setBold(True); f.setPointSize(max(7, int(9 * i18n.FONT_SCALE)))
            hdr.setFont(0, f)
            hdr.setData(0, Qt.UserRole, " ".join(header).lower())
            self._chapter_items.append(hdr)
            for label, spec in items:
                leaf = QTreeWidgetItem(hdr, [tr(*label)])
                leaf.setData(0, Qt.UserRole, (" ".join(label) + " " + " ".join(header)).lower())
                self.nav.register_leaf(row_id, leaf)
                self._row_to_stack[row_id] = self.stack.count()
                self.stack.addWidget(QWidget())
                self._factories[row_id] = spec
                self._specs[spec] = row_id
                row_id += 1
            hdr.setExpanded(False)

        self.nav.blockSignals(False)
        target = self._specs.get(keep_spec) if keep_spec else None
        if target is None:
            target = self._specs.get(self.settings.value("last_page", ""), min(self._factories))
        self.nav.setCurrentRow(target)
        self._navigate(target)

    def _filter(self, text):
        t = text.strip().lower()
        for hdr in self._chapter_items:
            any_vis = False
            for i in range(hdr.childCount()):
                child = hdr.child(i)
                vis = (not t) or (t in child.data(0, Qt.UserRole)) or (t in child.text(0).lower())
                child.setHidden(not vis)
                any_vis |= vis
            hdr.setHidden(not any_vis)
            if t and any_vis:
                hdr.setExpanded(True)

    def _navigate(self, row):
        if row not in self._factories:
            return
        spec = self._factories[row]
        stack_idx = self._row_to_stack[row]
        if row not in self._pages:
            try:
                page = load_class(spec)()
            except Exception:
                page = ErrorPage(spec, traceback.format_exc())
                traceback.print_exc()
            self._pages[row] = page
            old = self.stack.widget(stack_idx)
            self.stack.insertWidget(stack_idx, page)
            self.stack.removeWidget(old); old.deleteLater()
            self._row_to_stack[row] = self.stack.indexOf(page)
            if hasattr(page, "set_controls_visible"):
                page.set_controls_visible(self._controls_visible)
            if hasattr(page, "set_sketch_visible"):
                page.set_sketch_visible(self._sketch_visible)
            if spec in self._saved_states and hasattr(page, "load_state"):
                page.load_state(self._saved_states[spec])
        self.stack.setCurrentIndex(self._row_to_stack[row])
        self.settings.setValue("last_page", spec)

    def current_page(self):
        return self.stack.currentWidget()

    def current_spec(self):
        return self._factories.get(self.nav.currentRow())

    # ---------------------------------------------------------------- actions
    def _restyle_app(self):
        app = QApplication.instance()
        app.setPalette(theme.get_palette())
        app.setStyleSheet(i18n.scale_css(theme.get_stylesheet()))
        self._style_sidebar()

    def set_theme(self, mode):
        theme.set_theme(mode)
        self.settings.setValue("theme", theme.CURRENT_THEME)
        spec = self.current_spec()
        self._restyle_app()
        self._build_menus()
        self._build_nav(keep_spec=spec)

    def toggle_theme(self):
        self.set_theme("dark" if theme.is_light() else "light")

    def toggle_sketch(self, checked=None):
        self._sketch_visible = (not self._sketch_visible) if checked is None else bool(checked)
        self.settings.setValue("show_sketch", "true" if self._sketch_visible else "false")
        if hasattr(self, "act_sketch"):
            self.act_sketch.setChecked(self._sketch_visible)
        if hasattr(self, "sketch_btn"):
            self.sketch_btn.setChecked(self._sketch_visible)
        for p in self._pages.values():
            if hasattr(p, "set_sketch_visible"):
                p.set_sketch_visible(self._sketch_visible)

    def set_language(self, code):
        i18n.set_language(code)
        self.settings.setValue("lang", i18n.LANG)
        spec = self.current_spec()
        self._style_sidebar()
        self._build_menus()
        self._build_nav(keep_spec=spec)

    def toggle_presentation(self, on=None):
        self._presentation = (not self._presentation) if on is None else bool(on)
        i18n.set_font_scale(1.45 if self._presentation else 1.0)
        self._restyle_app()
        spec = self.current_spec()
        self._build_menus()
        self._build_nav(keep_spec=spec)
        if self._presentation:
            self.showFullScreen()
        else:
            self.showNormal()

    def toggle_swap_view(self):
        p = self.current_page()
        if hasattr(p, "toggle_swap_views"):
            p.toggle_swap_views()

    def toggle_page_guide(self):
        p = self.current_page()
        if hasattr(p, "toggle_guide"):
            p.toggle_guide()
        elif p is not None:
            from .core import guides
            QMessageBox.information(
                self,
                tr("? Οδηγός σελίδας", "? Page Guide"),
                guides.build_guide_html(type(p).__name__),
            )

    def toggle_sidebar(self):
        self.side.setVisible(not self.side.isVisible())

    def toggle_controls(self):
        self._controls_visible = not self._controls_visible
        for p in self._pages.values():
            if hasattr(p, "set_controls_visible"):
                p.set_controls_visible(self._controls_visible)

    def save_preset(self):
        page = self.current_page()
        spec = self.current_spec()
        if not hasattr(page, "save_state"):
            return
        path, _ = QFileDialog.getSaveFileName(self, tr("Αποθήκευση preset", "Save preset"),
                                              "antenna_preset.json", "JSON (*.json)")
        if not path:
            return
        payload = {"version": __version__, "page": spec, "theme": theme.CURRENT_THEME,
                   "state": page.save_state()}
        with open(path, "w", encoding="utf-8") as fh:
            json.dump(payload, fh, indent=2, ensure_ascii=False)

    def load_preset(self):
        path, _ = QFileDialog.getOpenFileName(self, tr("Φόρτωση preset", "Load preset"),
                                              "", "JSON (*.json)")
        if not path:
            return
        try:
            with open(path, encoding="utf-8") as fh:
                payload = json.load(fh)
            spec = payload.get("page")
            if spec in self._specs:
                self._saved_states[spec] = payload.get("state", {})
                row = self._specs[spec]
                self.nav.setCurrentRow(row)
                page = self.current_page()
                if hasattr(page, "load_state"):
                    page.load_state(payload.get("state", {}))
        except Exception as exc:
            QMessageBox.warning(self, tr("Σφάλμα", "Error"), str(exc))

    def export_report(self):
        page = self.current_page()
        if not hasattr(page, "export_report"):
            QMessageBox.information(self, "PDF", tr("Η σελίδα δεν υποστηρίζει αναφορά.",
                                                    "This page does not support reports."))
            return
        name, ok = QInputDialog.getText(self, tr("Αναφορά", "Report"),
                                        tr("Όνομα / ΑΜ (προαιρετικά):", "Name / ID (optional):"),
                                        text=self.settings.value("author", ""))
        if not ok:
            return
        self.settings.setValue("author", name)
        path, _ = QFileDialog.getSaveFileName(self, tr("Αποθήκευση αναφοράς", "Save report"),
                                              "report.pdf", "PDF (*.pdf)")
        if path:
            page.export_report(path, name)

    def export_png(self):
        page = self.current_page()
        figs = page.figures() if hasattr(page, "figures") else []
        if not figs:
            return
        path, _ = QFileDialog.getSaveFileName(self, "PNG", "figure.png", "PNG (*.png)")
        if path:
            figs[0].savefig(path, dpi=200, facecolor=figs[0].get_facecolor())

    def _shortcuts(self):
        QMessageBox.information(self, tr("Συντομεύσεις", "Shortcuts"), tr(
            "F1      άνοιγμα/κλείσιμο Οδηγού σελίδας (? Guide)\n"
            "F9      ανταλλαγή θέσης: Ζωντανό κύμα ↔ Γραφήματα\n"
            "Ctrl+T  εναλλαγή Dark / Light θέματος\n"
            "F8      εμφάνιση/απόκρυψη ζωντανού κύματος & σκαριφήματος\n"
            "F5      λειτουργία παρουσίασης\n"
            "F6      απόκρυψη πάνελ ελέγχου\n"
            "F7      απόκρυψη πλοήγησης\n"
            "F11     πλήρης οθόνη\n"
            "Ctrl+F  αναζήτηση σελίδας\n"
            "Ctrl+S / Ctrl+O  αποθήκευση / φόρτωση preset JSON\n"
            "Ctrl+P  αναφορά PDF\nCtrl+E  εξαγωγή PNG",
            "F1      toggle page Student Guide (? Guide)\n"
            "F9      swap position: Live wave ↔ Plots\n"
            "Ctrl+T  toggle Dark / Light theme\n"
            "F8      toggle live wave & antenna sketch\n"
            "F5      presentation mode\n"
            "F6      hide control panel\n"
            "F7      hide navigation\n"
            "F11     full screen\n"
            "Ctrl+F  find page\n"
            "Ctrl+S / Ctrl+O  save / load JSON preset\n"
            "Ctrl+P  PDF report\nCtrl+E  export PNG"))

    def _about(self):
        QMessageBox.about(self, "Antenna Theory Studio", (
            f"<b>Antenna Theory Studio {__version__}</b><br>"
            + tr("Διαδραστικό εκπαιδευτικό & σχεδιαστικό στούντιο θεωρίας κεραιών (Balanis Κεφ. 1–16).",
                 "Interactive teaching & design studio for antenna theory (Balanis Ch. 1–16).")
            + "<br>© 2026 Vasileios Banakos · "
            + tr("Άδεια Μη Εμπορικής Χρήσης (All Rights Reserved)",
                 "Non-Commercial Source-Available License (All Rights Reserved)")))


def main():
    import os
    from PySide6.QtGui import QIcon
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    icon_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", "app_icon.png")
    if os.path.exists(icon_path):
        app.setWindowIcon(QIcon(icon_path))
    settings = QSettings("AntennaTheoryStudio", "ATS")
    i18n.set_language(settings.value("lang", "el"))
    theme.set_theme(settings.value("theme", "dark"))
    i18n.install_hooks()
    app.setPalette(theme.get_palette())
    app.setStyleSheet(theme.get_stylesheet())
    win = MainWindow()
    win.show()
    # Κλείσιμο PyInstaller splash screen μόλις ανοίξει το παράθυρο (αν τρέχει από .exe)
    try:
        import pyi_splash
        pyi_splash.close()
    except Exception:
        pass
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
