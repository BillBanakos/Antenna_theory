"""Headless smoke test: κάθε σελίδα του GUI δημιουργείται χωρίς σφάλμα,
και στις δύο γλώσσες (EL/EN) και στα δύο θέματα (Dark/Light), διατηρώντας
την κατάσταση των controls."""

import os
import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
pytest.importorskip("PySide6")


@pytest.fixture(scope="module")
def app():
    from PySide6.QtWidgets import QApplication
    return QApplication.instance() or QApplication([])


@pytest.mark.parametrize("lang", ["el", "en"])
@pytest.mark.parametrize("mode", ["dark", "light"])
def test_every_page_builds(app, lang, mode):
    from antenna_studio.core import i18n, theme
    from antenna_studio import main as M
    theme.set_theme(mode)
    i18n.set_language(lang)
    win = M.MainWindow()
    for row in sorted(win._factories):
        win.nav.setCurrentRow(row)
        app.processEvents()
        assert row in win._pages, win._factories[row]
        page = win._pages[row]
        assert not isinstance(page, M.ErrorPage), getattr(page, "_ats_error", "")
    win.close()
    theme.set_theme("dark")
    i18n.set_language("el")


def test_theme_state_preservation_and_report(app, tmp_path):
    from antenna_studio import main as M
    from antenna_studio.core import theme
    win = M.MainWindow()
    win.nav.setCurrentRow(win._specs["ch14_patch:Chapter14Patch"])
    app.processEvents()
    # Αλλαγή slider και έλεγχος ότι διατηρείται κατά την εναλλαγή Dark -> Light!
    win.current_page().fr_slider.setValue(58)
    app.processEvents()
    win.set_theme("light")
    app.processEvents()
    assert theme.is_light()
    assert win.current_page().fr_slider.value() == 58
    win.current_page().export_report(str(tmp_path / "r.pdf"), "pytest")
    assert (tmp_path / "r.pdf").stat().st_size > 5000
    win.toggle_presentation(True)
    app.processEvents()
    assert not isinstance(win.current_page(), M.ErrorPage)
    win.toggle_presentation(False)
    win.set_theme("dark")
    win.close()
