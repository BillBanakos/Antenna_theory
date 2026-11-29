"""
Antenna Theory Studio — κεντρικό παράθυρο.

Πλευρική πλοήγηση ανά κεφάλαιο (Balanis) + στοίβα σελίδων που φορτώνονται
lazy. Μενού: γλώσσα (EL/EN), λειτουργία παρουσίασης, απόκρυψη πάνελ,
εξαγωγή αναφοράς PDF, αναζήτηση σελίδας.

Εκτέλεση:  python -m antenna_studio.main   ή   python run.py
"""

import importlib
import sys
import traceback

from PySide6.QtWidgets import (QApplication, QMainWindow, QWidget, QHBoxLayout,
                               QVBoxLayout, QListWidget, QListWidgetItem,
                               QStackedWidget, QLabel, QLineEdit, QFileDialog,
                               QInputDialog, QMessageBox, QTextEdit)
from PySide6.QtCore import Qt, QSettings
from PySide6.QtGui import QFont, QAction, QKeySequence, QActionGroup

from . import __version__
from .core import theme, i18n
from .core.theme import DarkPalette, STYLESHEET
from .core.i18n import tr

# Δομή πλοήγησης: ((ελ, en), [((ελ, en), "module:Class"), ...])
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
        (("MoM — πραγματικό ρεύμα & Zin", "MoM — true current & Zin"), "ch4_mom:MoMDipole"),
        (("Θεωρία ειδώλων", "Image theory"), "ch4_image:Chapter4Image"),
    ]),
    (("ΚΕΦ. 5 — Βρόχοι", "CH. 5 — Loop Antennas"), [
        (("Μικρός & μεγάλος βρόχος", "Small & large loop"), "ch5_loop:LoopAntenna"),
    ]),
    (("ΚΕΦ. 6–7 — Στοιχειοκεραίες", "CH. 6–7 — Arrays"), [
        (("Ομοιόμορφη — Beamsteering", "Uniform — beamsteering"), "ch6_array:Chapter6Array"),
        (("Σύνθεση (Binomial/Dolph)", "Synthesis (Binomial/Dolph)"), "ch6_synthesis:Chapter6Synthesis"),
        (("Taylor & Woodward–Lawson", "Taylor & Woodward–Lawson"), "ch6_taylor_wl:TaylorWoodward"),
        (("Πολλαπλασιασμός διαγραμμάτων", "Pattern multiplication"), "ch6_pattern_mult:Chapter6PatternMult"),
        (("Επίπεδη M×N", "Planar M×N"), "ch6_planar:Chapter6Planar"),
        (("Χώρος u–v & grating lobes", "u–v space & grating lobes"), "ch6_uv:UVSpace"),
        (("Κβάντιση φάσης & βλάβες", "Phase quantization & failures"), "ch6_impairments:ArrayImpairments"),
    ]),
    (("ΚΕΦ. 8–9 — Σύζευξη & Προσαρμογή", "CH. 8–9 — Coupling & Matching"), [
        (("Αμοιβαία σύζευξη & Z σάρωσης", "Mutual coupling & scan Z"), "ch8_coupling:MutualCoupling"),
        (("Smith chart & προσαρμογή", "Smith chart & matching"), "ch9_smith:SmithMatching"),
    ]),
    (("ΚΕΦ. 10–11 — Yagi & Log-periodic", "CH. 10–11 — Yagi & Log-periodic"), [
        (("Yagi–Uda (MoM)", "Yagi–Uda (MoM)"), "ch10_yagi:YagiUda"),
        (("Log-periodic δίπολα (LPDA)", "Log-periodic dipoles (LPDA)"), "ch11_lpda:LogPeriodic"),
    ]),
    (("ΚΕΦ. 12–13 — Ανοίγματα & Χοάνες", "CH. 12–13 — Apertures & Horns"), [
        (("Ορθογώνιο άνοιγμα", "Rectangular aperture"), "ch12_aperture:ApertureAntenna"),
        (("Σχεδιαστής πυραμιδικής χοάνης", "Pyramidal horn designer"), "ch13_horn:HornDesigner"),
    ]),
    (("ΚΕΦ. 14 — Μικροταινίας", "CH. 14 — Microstrip"), [
        (("Σχεδιαστής patch", "Patch designer"), "ch14_patch:Chapter14Patch"),
        (("Κυκλικό patch", "Circular patch"), "ch14_circular:Chapter14Circular"),
    ]),
    (("ΚΕΦ. 15 — Ανακλαστήρες", "CH. 15 — Reflectors"), [
        (("Παραβολικός ανακλαστήρας", "Parabolic reflector"), "ch15_reflector:ReflectorAntenna"),
    ]),
    (("ΠΡΟΣΟΜΟΙΩΣΗ & ΜΕΤΡΗΣΕΙΣ", "SIMULATION & MEASUREMENT"), [
        (("FDTD 2D — ζωντανή διάδοση", "FDTD 2D — live waves"), "fdtd_sandbox:FDTDSandbox"),
        (("Μέτρηση vs θεωρία (S11/διάγραμμα)", "Measurement vs theory (S11/pattern)"), "measurement:MeasurementCompare"),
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
        self.resize(1500, 940)
        self._presentation = False
        self._controls_visible = True

        central = QWidget()
        self.setCentralWidget(central)
        root = QHBoxLayout(central)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        self.side = QWidget()
        self.side.setObjectName("Sidebar")
        self.side.setStyleSheet(f"#Sidebar {{ background:{theme.BG_PANEL}; }}")
        self.side.setFixedWidth(300)
        side_l = QVBoxLayout(self.side)
        side_l.setContentsMargins(12, 14, 12, 12)
        self.title_lbl = QLabel()
        self.title_lbl.setStyleSheet(f"color:{theme.ACCENT}; font-size:16px; font-weight:700;")
        side_l.addWidget(self.title_lbl)
        self.sub_lbl = QLabel()
        self.sub_lbl.setStyleSheet(f"color:{theme.TEXT_DIM}; font-size:11px; margin-bottom:6px;")
        side_l.addWidget(self.sub_lbl)
        self.search = QLineEdit()
        self.search.setClearButtonEnabled(True)
        self.search.textChanged.connect(self._filter)
        side_l.addWidget(self.search)

        self.nav = QListWidget()
        self.nav.setStyleSheet(
            f"QListWidget {{ background:{theme.BG_PANEL}; border:none; outline:none; }}")
        side_l.addWidget(self.nav, stretch=1)
        self.stack = QStackedWidget()
        root.addWidget(self.side)
        root.addWidget(self.stack, stretch=1)

        self.nav.currentRowChanged.connect(self._navigate)
        self._build_menus()
        self._build_nav()

    # ------------------------------------------------------------------ menus
    def _build_menus(self):
        mb = self.menuBar()
        mb.clear()
        m_file = mb.addMenu(tr("&Αρχείο", "&File"))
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
        a.triggered.connect(lambda: self.side.setVisible(not self.side.isVisible()))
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
        a = QAction(tr("Συντομεύσεις", "Shortcuts"), self); a.triggered.connect(self._shortcuts)
        m_help.addAction(a)
        a = QAction(tr("Σχετικά", "About"), self); a.triggered.connect(self._about)
        m_help.addAction(a)

    # -------------------------------------------------------------------- nav
    def _build_nav(self, keep_spec=None):
        self.setWindowTitle(f"Antenna Theory Studio {__version__} — "
                            + tr("Θεωρία Κεραιών (Balanis)", "Antenna Theory (Balanis)"))
        self.title_lbl.setText("📡 Antenna Theory Studio")
        self.sub_lbl.setText(tr("Διαδραστική οπτικοποίηση θεωρίας", "Interactive theory visualization"))
        self.search.setPlaceholderText(tr("🔍 Αναζήτηση σελίδας… (Ctrl+F)", "🔍 Find page… (Ctrl+F)"))
        self.nav.blockSignals(True)
        self.nav.clear()
        while self.stack.count():
            w = self.stack.widget(0); self.stack.removeWidget(w); w.deleteLater()
        self._row_to_stack, self._factories, self._pages, self._specs = {}, {}, {}, {}
        self._headers = {}
        for header, items in NAV:
            hdr = QListWidgetItem(tr(*header))
            hdr.setFlags(Qt.NoItemFlags)
            f = QFont(); f.setBold(True); f.setPointSize(max(7, int(9 * i18n.FONT_SCALE)))
            hdr.setFont(f); hdr.setForeground(Qt.gray)
            self.nav.addItem(hdr)
            hrow = self.nav.row(hdr)
            self._headers[hrow] = []
            for label, spec in items:
                it = QListWidgetItem("   " + tr(*label))
                it.setData(Qt.UserRole, " ".join(label).lower())
                self.nav.addItem(it)
                row = self.nav.row(it)
                self._headers[hrow].append(row)
                self._row_to_stack[row] = self.stack.count()
                self.stack.addWidget(QWidget())
                self._factories[row] = spec
                self._specs[spec] = row
            sp = QListWidgetItem(""); sp.setFlags(Qt.NoItemFlags); self.nav.addItem(sp)
        self.nav.blockSignals(False)
        target = self._specs.get(keep_spec) if keep_spec else None
        if target is None:
            target = self._specs.get(self.settings.value("last_page", ""), min(self._factories))
        self.nav.setCurrentRow(target)
        self._navigate(target)

    def _filter(self, text):
        t = text.strip().lower()
        for hrow, rows in self._headers.items():
            any_vis = False
            for r in rows:
                it = self.nav.item(r)
                vis = (not t) or (t in it.data(Qt.UserRole)) or (t in it.text().lower())
                it.setHidden(not vis); any_vis |= vis
            self.nav.item(hrow).setHidden(not any_vis)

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
        self.stack.setCurrentIndex(self._row_to_stack[row])
        self.settings.setValue("last_page", spec)

    def current_page(self):
        return self.stack.currentWidget()

    def current_spec(self):
        return self._factories.get(self.nav.currentRow())

    # ---------------------------------------------------------------- actions
    def _restyle_app(self):
        app = QApplication.instance()
        app.setStyleSheet(i18n.scale_css(STYLESHEET))

    def set_language(self, code):
        i18n.set_language(code)
        self.settings.setValue("lang", i18n.LANG)
        spec = self.current_spec()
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

    def toggle_controls(self):
        self._controls_visible = not self._controls_visible
        for p in self._pages.values():
            if hasattr(p, "set_controls_visible"):
                p.set_controls_visible(self._controls_visible)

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
            "F5  λειτουργία παρουσίασης\nF6  απόκρυψη πάνελ ελέγχου\nF7  απόκρυψη πλοήγησης\n"
            "F11 πλήρης οθόνη\nCtrl+F αναζήτηση σελίδας\nCtrl+P αναφορά PDF\nCtrl+E εξαγωγή PNG",
            "F5  presentation mode\nF6  hide control panel\nF7  hide navigation\n"
            "F11 full screen\nCtrl+F find page\nCtrl+P PDF report\nCtrl+E export PNG"))

    def _about(self):
        QMessageBox.about(self, "Antenna Theory Studio", (
            f"<b>Antenna Theory Studio {__version__}</b><br>"
            + tr("Διαδραστικό εκπαιδευτικό εργαλείο θεωρίας κεραιών (Balanis).",
                 "Interactive teaching tool for antenna theory (Balanis).")
            + "<br>Vasileios Banakos · MIT License"))


def main():
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    settings = QSettings("AntennaTheoryStudio", "ATS")
    i18n.set_language(settings.value("lang", "el"))
    i18n.install_hooks()
    app.setPalette(DarkPalette())
    app.setStyleSheet(STYLESHEET)
    win = MainWindow()
    win.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
