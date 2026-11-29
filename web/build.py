"""
web/build.py — Συναρμολογεί την έκδοση browser σε ΕΝΑ αρχείο HTML.

Ενσωματώνει τον κώδικα Python του core (ίδιος με την εφαρμογή desktop) μέσα στο
web/app.html, ώστε το αποτέλεσμα να ανοίγει και ως αρχείο (file://) και από
GitHub Pages χωρίς διακομιστή.

    python web/build.py            ->  web/_build/index.html
"""

import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent
PKG = ROOT.parent / "Antenna_Theory_Studio" / "antenna_studio"
CORE = ["formulas", "mom", "arrays", "aperture", "wire_antennas", "matching", "problems", "i18n", "i18n_en"]


def build(out_dir=ROOT / "_build"):
    src = {
        "antenna_studio/__init__.py": (PKG / "__init__.py").read_text(encoding="utf-8"),
        "antenna_studio/core/__init__.py": (PKG / "core" / "__init__.py").read_text(encoding="utf-8"),
        "webapi.py": (ROOT / "webapi.py").read_text(encoding="utf-8"),
    }
    for m in CORE:
        src[f"antenna_studio/core/{m}.py"] = (PKG / "core" / f"{m}.py").read_text(encoding="utf-8")
    payload = json.dumps(src, ensure_ascii=False).replace("</", "<\\/")
    html = (ROOT / "app.html").read_text(encoding="utf-8").replace("__PY_SOURCES__", payload)
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "index.html").write_text(html, encoding="utf-8")
    (out_dir / ".nojekyll").write_text("", encoding="utf-8")
    return out_dir / "index.html"


if __name__ == "__main__":
    p = build()
    print(f"built {p} ({p.stat().st_size / 1024:.0f} KiB)")
