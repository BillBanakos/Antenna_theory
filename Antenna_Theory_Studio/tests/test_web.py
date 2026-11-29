"""Έκδοση browser: το bundle χτίζεται, περιέχει τον κώδικα core, και κάθε
συνάρτηση του webapi επιστρέφει έγκυρο JSON (χωρίς NaN/Infinity)."""

import json
import pathlib
import sys

import pytest

WEB = pathlib.Path(__file__).resolve().parents[2] / "web"
pytestmark = pytest.mark.skipif(not (WEB / "build.py").exists(), reason="web/ not present")


@pytest.fixture(scope="module")
def webapi():
    sys.path.insert(0, str(WEB))
    import webapi as w
    return w


def test_bundle_builds(tmp_path):
    sys.path.insert(0, str(WEB))
    import build
    out = build.build(tmp_path)
    html = out.read_text(encoding="utf-8")
    src = html.split('<script id="pysrc" type="application/json">')[1].split("</script>")[0]
    files = json.loads(src)
    assert "antenna_studio/core/mom.py" in files and "webapi.py" in files
    assert "__PY_SOURCES__" not in html


@pytest.mark.parametrize("call", [
    ("dipole", (0.5, 0.001, 30)), ("dipole", (1.0, 0.001, 30)), ("dipole", (2.0, 0.005, 20)),
    ("array", (16, 0.5, 30, "taylor", 30)), ("array", (8, 1.2, 0, "uniform", 30)),
    ("array", (10, 0.5, 0, "binomial", 30)), ("array", (10, 0.5, -45, "dolph", 25)),
    ("patch", (2.45, 4.4, 1.6, 50)), ("horn", (22.6, 11, 22.86, 10.16)),
    ("match", (25, -40, 50, 2400)), ("match", (200, 100, 50, 900)), ("problem", ("all", 5)),
])
def test_webapi_returns_strict_json(webapi, call):
    fn, args = call
    out = getattr(webapi, fn)(*args)
    json.loads(out, parse_constant=lambda c: pytest.fail(f"non-finite {c} in {fn}{args}"))
