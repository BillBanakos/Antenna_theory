"""
core/i18n.py — Δίγλωσσο UI (Ελληνικά / English) χωρίς αλλαγή των υπαρχουσών σελίδων.

Δύο μηχανισμοί:
  1. tr(el, en)  — ρητή επιλογή κειμένου (χρησιμοποιείται στις νέες σελίδες).
  2. Ζωντανή μετάφραση: αγκίστρια (hooks) στα setText/addItem των Qt widgets και
     στο Figure.draw της matplotlib μεταφράζουν ελληνικές φράσεις μέσω του
     λεξικού core/i18n_en.py (μακρύτερη φράση πρώτα, με όρια ελληνικών λέξεων).

Επιπλέον εδώ ζει η κλίμακα γραμματοσειράς για τη λειτουργία παρουσίασης
(projector), ώστε να εφαρμόζεται ομοιόμορφα σε Qt stylesheets και matplotlib.
"""

import re
from functools import lru_cache

from .i18n_en import EN

LANG = "el"            # "el" | "en"
FONT_SCALE = 1.0       # 1.0 κανονικό, ~1.45 παρουσίαση

_GREEK = "Ά-ώΑ-Ωα-ωϊϋΐΰ"
GREEK_RE = re.compile(f"[{_GREEK}]{{2,}}")
_keys = sorted(EN, key=len, reverse=True)
_PHRASES = re.compile(
    rf"(?<![{_GREEK}])(?:" + "|".join(re.escape(k) for k in _keys) + rf")(?![{_GREEK}])")
_FONT_PX = re.compile(r"font-size\s*:\s*(\d+(?:\.\d+)?)px")
_HOOKED = False


def set_language(lang):
    global LANG
    LANG = "en" if str(lang).lower().startswith("en") else "el"
    translate.cache_clear()


def set_font_scale(scale):
    global FONT_SCALE
    FONT_SCALE = float(scale)


def tr(el, en):
    """Επιστρέφει το κείμενο της ενεργής γλώσσας."""
    return en if LANG == "en" else el


@lru_cache(maxsize=8192)
def _translate_cached(text):
    out = _PHRASES.sub(lambda m: EN[m.group(0)], text)
    out = re.sub(r"[ \t]{2,}", " ", out)
    out = re.sub(r" ([,.:;)])", r"\1", out)
    out = re.sub(r"\( ", "(", out)
    return out


def translate(text):
    """Μεταφράζει ελληνικές φράσεις σε αγγλικά (μόνο όταν LANG == 'en')."""
    if LANG != "en" or not isinstance(text, str) or not GREEK_RE.search(text):
        return text
    return _translate_cached(text)


translate.cache_clear = _translate_cached.cache_clear


def scale_css(css):
    """Κλιμακώνει τα font-size:Npx ενός stylesheet κατά FONT_SCALE."""
    if FONT_SCALE == 1.0 or not isinstance(css, str) or "font-size" not in css:
        return css
    return _FONT_PX.sub(lambda m: f"font-size:{float(m.group(1)) * FONT_SCALE:.0f}px", css)


# ----------------------------------------------------------------------------
#  Αγκίστρια Qt + matplotlib
# ----------------------------------------------------------------------------

def install_hooks():
    """Εγκαθίσταται μία φορά, πριν δημιουργηθούν σελίδες."""
    global _HOOKED
    if _HOOKED:
        return
    _HOOKED = True
    from PySide6.QtWidgets import (QLabel, QAbstractButton, QGroupBox, QComboBox,
                                   QWidget, QTabWidget, QListWidgetItem)

    def wrap1(cls, name, fn=translate):
        orig = getattr(cls, name)

        def method(self, text, *a):
            return orig(self, fn(text), *a)
        setattr(cls, name, method)

    wrap1(QLabel, "setText")
    wrap1(QAbstractButton, "setText")
    wrap1(QGroupBox, "setTitle")
    wrap1(QWidget, "setToolTip")
    wrap1(QWidget, "setStyleSheet", scale_css)
    wrap1(QListWidgetItem, "setText")

    # QComboBox: εμφανίζεται η μετάφραση, αλλά ο κώδικας (currentText/itemText)
    # βλέπει το αρχικό κείμενο — οι σελίδες χρησιμοποιούν το κείμενο ως κλειδί.
    def _remember(box, original):
        shown = translate(original)
        if shown != original:
            if not hasattr(box, "_ats_orig"):
                box._ats_orig = {}
            box._ats_orig[shown] = original
        return shown

    def _orig_of(box, shown):
        return getattr(box, "_ats_orig", {}).get(shown, shown)

    orig_item = QComboBox.addItem

    def add_item(self, *args):
        args = list(args)
        for i, a in enumerate(args):
            if isinstance(a, str):
                args[i] = _remember(self, a)
                break
        return orig_item(self, *args)
    QComboBox.addItem = add_item

    orig_items = QComboBox.addItems
    QComboBox.addItems = lambda self, items: orig_items(self, [_remember(self, t) for t in items])
    orig_set_item = QComboBox.setItemText
    QComboBox.setItemText = lambda self, i, t: orig_set_item(self, i, _remember(self, _orig_of(self, t)))
    orig_cur = QComboBox.currentText
    QComboBox.currentText = lambda self: _orig_of(self, orig_cur(self))
    orig_it = QComboBox.itemText
    QComboBox.itemText = lambda self, i: _orig_of(self, orig_it(self, i))
    orig_find = QComboBox.findText
    QComboBox.findText = lambda self, t, *a: orig_find(self, translate(t), *a)
    orig_setcur = QComboBox.setCurrentText
    QComboBox.setCurrentText = lambda self, t: orig_setcur(self, translate(t))
    QComboBox._ats_shown_text = lambda self: orig_cur(self)
    QComboBox._ats_shown_item = lambda self, i: orig_it(self, i)

    orig_tab = QTabWidget.addTab

    def add_tab(self, w, *args):
        args = [translate(a) if isinstance(a, str) else a for a in args]
        return orig_tab(self, w, *args)
    QTabWidget.addTab = add_tab

    # --- matplotlib: μετάφραση + κλιμάκωση ΠΡΙΝ από το layout ---
    from matplotlib.figure import Figure
    from matplotlib.text import Text
    orig_draw = Figure.draw

    def fig_draw(self, renderer):
        try:
            prepare_figure(self)
        except Exception:
            pass
        return orig_draw(self, renderer)
    Figure.draw = fig_draw

    # εφεδρεία για κείμενα που δημιουργούνται κατά το draw (π.χ. κατηγορικά ticks)
    orig_tdraw = Text.draw

    def text_draw(self, renderer):
        if LANG == "en":
            s = self.get_text()
            if s and GREEK_RE.search(s):
                self.set_text(translate(s))
        return orig_tdraw(self, renderer)
    Text.draw = text_draw

    from matplotlib.axis import Axis
    orig_stl = Axis.set_ticklabels

    def set_ticklabels(self, labels, *a, **k):
        if LANG == "en":
            labels = [translate(t) if isinstance(t, str) else t for t in labels]
        return orig_stl(self, labels, *a, **k)
    Axis.set_ticklabels = set_ticklabels


def prepare_figure(fig):
    """Μεταφράζει και (σε παρουσίαση) μεγεθύνει όλα τα κείμενα μιας εικόνας."""
    from matplotlib.text import Text
    if LANG != "en" and FONT_SCALE == 1.0:
        return
    for t in fig.findobj(Text):
        if LANG == "en":
            s = t.get_text()
            if s and GREEK_RE.search(s):
                t.set_text(translate(s))
        if FONT_SCALE != 1.0 and getattr(t, "_ats_scale", 1.0) != FONT_SCALE:
            base = t.get_fontsize() / getattr(t, "_ats_scale", 1.0)
            t.set_fontsize(base * FONT_SCALE)
            t._ats_scale = FONT_SCALE


def translate_tree(root):
    """Μεταφράζει κείμενα widgets που ορίστηκαν μέσω constructor (π.χ. QLabel("…"))."""
    if LANG != "en":
        return
    from PySide6.QtWidgets import QLabel, QAbstractButton, QGroupBox, QComboBox, QTabWidget
    for w in root.findChildren(QLabel):
        t = w.text()
        if GREEK_RE.search(t):
            w.setText(t)
    for w in root.findChildren(QAbstractButton):
        t = w.text()
        if GREEK_RE.search(t):
            w.setText(t)
    for w in root.findChildren(QGroupBox):
        if GREEK_RE.search(w.title()):
            w.setTitle(w.title())
    for w in root.findChildren(QComboBox):
        for i in range(w.count()):
            if GREEK_RE.search(w.itemText(i)):
                w.setItemText(i, w.itemText(i))
    for w in root.findChildren(QTabWidget):
        for i in range(w.count()):
            w.setTabText(i, translate(w.tabText(i)))
