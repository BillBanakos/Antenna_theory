"""
Έλεγχοι διδακτικών λειτουργιών: τα εργαστήρια είναι επιλύσιμα εντός των ορίων τους,
οι περισπασμοί του «πρόβλεψη → αποκάλυψη» διαφέρουν από το σωστό, οι ασκήσεις
εξάγονται σε έγκυρα XML/GIFT/PDF.
"""

import os
import random
import xml.dom.minidom

import numpy as np
import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
pytest.importorskip("PySide6")

from matplotlib.figure import Figure  # noqa: E402

from antenna_studio.core import problems as P, formulas as F, matching as M  # noqa: E402


def _lab(name):
    from antenna_studio.modules import labs
    return dict((f.__name__, f) for f in labs.LABS)[name]()


def _within(lab, p):
    for key, _l, lo, hi, *_ in lab["params"]:
        assert lo <= p[key] <= hi, (key, p[key])


def _solve(name, p):
    lab = _lab(name)
    _within(lab, p)
    checks = lab["evaluate"](p, Figure())
    assert all(ok for _, ok in checks), checks


def test_lab_array_solvable():
    _solve("_lab_array", dict(N=32, d=0.6, sll=30, scan=30))


def test_lab_patch_solvable():
    from scipy.optimize import brentq
    f0, er, h = 2.45e9, 4.4, 1.6e-3
    W = F.C0 / (2 * f0) * np.sqrt(2 / (er + 1))
    def fr(L):
        e = F.eps_reff(er, W, h)
        return F.C0 / (2 * (L + 2 * F.delta_L(e, W, h)) * np.sqrt(e)) - f0
    L = brentq(fr, 0.02, 0.04)
    lam = F.C0 / f0
    R0 = 1 / (2 * (F.slot_conductance(W, lam) + F.slot_mutual_conductance(W, L, lam)))
    y0 = F.inset_feed_position(R0, 50, L)
    _solve("_lab_patch", dict(W=W * 1e3, L=L * 1e3, y0=y0 * 1e3))


def test_lab_dipole_solvable():
    from scipy.optimize import brentq
    from antenna_studio.core import mom
    L = brentq(lambda x: mom.solve_dipole(x, 0.001, 30).Zin.imag, 0.42, 0.5)
    _solve("_lab_dipole", dict(L=L))


def test_lab_link_solvable():
    lam = F.C0 / 5.8e9
    need = -82 - 20 + 20 * np.log10(4 * np.pi * 2e3 / lam)
    _solve("_lab_link", dict(Gt=need / 2 + 0.3, Gr=need / 2 + 0.3, psi=0))


def test_lab_yagi_solvable():
    _solve("_lab_yagi", dict(Lr=0.49, Ld=0.517 if 0.517 <= 0.53 else 0.53, Lk=0.44, sr=0.18, sd=0.194))


def test_lab_match_solvable():
    s = [x for x in M.l_network(25 - 40j, 50) if x["topology"] == "series-first"][0]
    _solve("_lab_match", dict(topo=0, X=s["X"], B=s["B"] * 1e3))


@pytest.mark.parametrize("seed", range(25))
def test_predict_distractors_are_distinct(seed):
    from antenna_studio.modules import predict
    rng = random.Random(seed)
    for _n, _e, fn in predict.SCENARIOS:
        _text, opts, _expl = fn(rng)
        good = opts[0][0]
        for p, why in opts[1:]:
            assert why, "every distractor needs a misconception note"
            assert np.sqrt(np.mean((p - good) ** 2)) > 0.03


def test_problem_exports(tmp_path):
    ps = P.generate(seed=7, n=30)
    xml.dom.minidom.parseString(P.to_moodle_xml(ps).encode("utf-8"))
    gift = P.to_gift(ps)
    assert gift.count("{#") == 30
    P.to_pdf(ps, str(tmp_path / "set.pdf"))
    assert (tmp_path / "set.pdf").stat().st_size > 5000


def test_every_generator_is_self_consistent():
    for gens in P.GENERATORS.values():
        for g in gens:
            for s in range(15):
                p = g(random.Random(s))
                assert np.isfinite(p.answer)
                assert p.check(p.answer) and not p.check(p.answer * 1.5 + 1)


def test_mcq_export():
    from antenna_studio.modules.problems_page import mcq_to_moodle_xml
    from antenna_studio.modules.quiz import ALL_GENS
    random.seed(1)
    x = mcq_to_moodle_xml([g() for g in ALL_GENS])
    xml.dom.minidom.parseString(x.encode("utf-8"))
    assert x.count('fraction="100"') == len(ALL_GENS)
