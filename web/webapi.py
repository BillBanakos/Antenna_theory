"""
web/webapi.py — Λεπτό στρώμα JSON πάνω στο ίδιο core (formulas, mom, arrays, …)
για την έκδοση browser (Pyodide). Κάθε συνάρτηση επιστρέφει dict με λίστες,
ώστε το JavaScript να τα σχεδιάζει με Plotly.
"""

import json
import random

import numpy as np

from antenna_studio.core import formulas as F, mom, arrays as AR, aperture as AP
from antenna_studio.core import matching as M, problems as P, i18n


def _c(z):
    """Μιγαδικός → [Re, Im]· μη πεπερασμένα → None (το JSON δεν έχει Infinity)."""
    z = complex(z)
    if not (np.isfinite(z.real) and np.isfinite(z.imag)):
        return None
    return [z.real, z.imag]


def set_lang(lang):
    i18n.set_language(lang)


def dipole(L, a, nseg):
    r = mom.solve_dipole(float(L), float(a), int(nseg))
    z, I = r.z[0], r.I[0]
    Is = np.abs(mom.sinusoidal_current(z, L))
    th = np.linspace(0, np.pi, 181)
    S = np.abs(r.radiation_vector(th, 0.0)); S = S / max(S.max(), 1e-12)
    Ft = F.finite_dipole_pattern(th, L); Ft = Ft / max(Ft.max(), 1e-12)
    D, _, _ = r.max_directivity(41)
    Ze = F.dipole_input_impedance(L, a)
    return json.dumps(dict(z=z.tolist(), I=(np.abs(I) / np.abs(I).max()).tolist(),
                           Is=(Is / max(Is.max(), 1e-12)).tolist(), th=np.degrees(th).tolist(),
                           S=S.tolist(), Ft=Ft.tolist(), Zin=_c(r.Zin), Zemf=_c(Ze),
                           D=float(10 * np.log10(D)), seg=len(r.nodes[0]) + 1))


def array(N, d, scan, taper, sll):
    N = int(N)
    if taper == "uniform":
        w = np.ones(N)
    elif taper == "binomial":
        w = F.binomial_coeffs(N)
    elif taper == "dolph":
        w = F.dolph_tschebyscheff_coeffs(N, sll)[0]
    else:
        w = AR.taylor_coeffs(N, sll, 5)
    ww = w * AR.steering(N, d, 90 - scan)
    th = np.linspace(0, np.pi, 1801)
    AF = np.abs(AR.array_factor(th, ww, AR.positions(N, d))); AF = AF / AF.max()
    s = F.sidelobe_level_db(th, AF)
    D = AR.directivity_from_af(th, AF)
    hp = F.hpbw_from_pattern(th, AF ** 2)
    return json.dumps(dict(ang=(90 - np.degrees(th)).tolist(), db=(20 * np.log10(np.maximum(AF, 1e-5))).tolist(),
                           w=(w / w.max()).tolist(), sll=float(s) if np.isfinite(s) else None,
                           D=float(10 * np.log10(D)), hpbw=float(np.degrees(hp)) if hp else None,
                           dmax=float(1 / (1 + abs(np.sin(np.radians(scan)))))))


def patch(f_ghz, er, h_mm, R_target):
    d = F.patch_design(f_ghz * 1e9, er, h_mm * 1e-3)
    y0 = F.inset_feed_position(d["Rin"], R_target, d["L"])
    yy = np.linspace(0, d["L"] / 2, 120)
    out = {k: float(v) for k, v in d.items()}
    out.update(y0=float(y0), yy=(yy * 1e3).tolist(),
               Ry=F.inset_resistance_curve(d["Rin"], d["L"], yy).tolist())
    return json.dumps(out)


def horn(G0, f_ghz, a_mm, b_mm):
    lam = F.C0 / (f_ghz * 1e9) * 1e3
    r = AP.optimum_horn_design(G0, a_mm / lam, b_mm / lam)
    Dp = AP.directivity_pyramidal(a_mm / lam, b_mm / lam, r["a1"], r["b1"], r["rho1"], r["rho2"])
    out = {k: float(v) * (lam if k in ("a1", "b1", "rho_e", "rho_h", "pe", "ph", "rho1", "rho2") else 1)
           for k, v in r.items()}
    out.update(lam=lam, Dp_dB=float(10 * np.log10(Dp)))
    return json.dumps(out)


def match(R, X, Z0, f_mhz):
    ZL = complex(R, X)
    t = np.linspace(0, 1, 60)
    sols = []
    for s in M.l_network(ZL, Z0):
        if s["topology"] == "shunt-first":
            p1 = 1 / (1 / ZL + 1j * t * s["B"]); p2 = p1[-1] + 1j * t * s["X"]
        else:
            p1 = ZL + 1j * t * s["X"]; p2 = 1 / (1 / p1[-1] + 1j * t * s["B"])
        g = M.gamma(np.r_[p1, p2], Z0)
        lv = M.lumped_values(s["X"], s["B"], f_mhz * 1e6)
        sols.append(dict(kind="L", topo=s["topology"], X=float(s["X"]), B=float(s["B"]),
                         series=[lv["series"][0], float(lv["series"][1])],
                         shunt=[lv["shunt"][0], float(lv["shunt"][1])],
                         gr=g.real.tolist(), gi=g.imag.tolist()))
    for st in ("short", "open"):
        for s in M.single_stub_shunt(ZL, Z0, st):
            p1 = np.array([M.zin_line(ZL, Z0, 2 * np.pi * s["d"] * x) for x in t])
            Bs = -(1 / p1[-1]).imag
            p2 = 1 / (1 / p1[-1] + 1j * t * Bs)
            g = M.gamma(np.r_[p1, p2], Z0)
            sols.append(dict(kind="stub", stub=st, d=float(s["d"]), l=float(s["l"]),
                             gr=g.real.tolist(), gi=g.imag.tolist()))
    G = M.gamma(ZL, Z0)
    return json.dumps(dict(G=_c(G), vswr=float(M.vswr(G)), sols=sols))


def problem(chapter, seed):
    p = P.generate(None if chapter == "all" else chapter, int(seed))[0]
    return json.dumps(dict(chapter=p.chapter, title=p.title, text=p.text, answer=p.answer, unit=p.unit,
                           tol=p.tol, steps=[s for s, _ in p.steps]))


def problem_set(chapter, seed, n, kind):
    ps = P.generate(None if chapter == "all" else chapter, int(seed), int(n))
    return P.to_moodle_xml(ps) if kind == "xml" else P.to_gift(ps)


def new_seed():
    return random.randint(0, 99999)
