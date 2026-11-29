"""Headless smoke test: κάθε σελίδα του GUI δημιουργείται χωρίς σφάλμα,
και στις δύο γλώσσες. Παραλείπεται αν δεν υπάρχει PySide6."""

import os
import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
pytest.importorskip("PySide6")


@pytest.fixture(scope="module")
def app():
    from PySide6.QtWidgets import QApplication
    return QApplication.instance() or QApplication([])


@pytest.mark.parametrize("lang", ["el", "en"])
def test_every_page_builds(app, lang):
    from antenna_studio.core import i18n
    from antenna_studio import main as M
    i18n.set_language(lang)
    win = M.MainWindow()
    for row in sorted(win._factories):
        win.nav.setCurrentRow(row)
        app.processEvents()
        assert row in win._pages, win._factories[row]
        page = win._pages[row]
        assert not isinstance(page, M.ErrorPage), getattr(page, "_ats_error", "")
    win.close()
    i18n.set_language("el")


def test_presentation_and_report(app, tmp_path):
    from antenna_studio import main as M
    win = M.MainWindow()
    win.nav.setCurrentRow(win._specs["ch14_patch:Chapter14Patch"])
    app.processEvents()
    win.current_page().export_report(str(tmp_path / "r.pdf"), "pytest")
    assert (tmp_path / "r.pdf").stat().st_size > 5000
    win.toggle_presentation(True)
    app.processEvents()
    assert not isinstance(win.current_page(), M.ErrorPage)
    win.toggle_presentation(False)
    win.close()
