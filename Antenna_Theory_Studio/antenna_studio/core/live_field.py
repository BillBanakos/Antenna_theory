"""
core/live_field.py — 60 FPS εγγενής Qt (QImage + QPainter) μηχανή ζωντανών
ηλεκτρομαγνητικών κυμάτων & ρευμάτων για ΟΛΕΣ τις 33 ενότητες κεραιών!

Αντιδραστική λειτουργία (Reactive by default — ΟΧΙ συνεχές τυχαίο loop):
  • Κάθε αλλαγή ολισθητή / παραμέτρου ανανεώνει ΑΜΕΣΑ το ακριβές μιγαδικό πεδίο
    E_c(x, y) από τα πραγματικά δεδομένα της σελίδας και εκτελεί μια ομαλή
    σύντομη διάδοση (~1.1 s) ώστε να φαίνεται ζωντανά η νέα σύνθεση κυμάτων/ρευμάτων
    και μετά σταθεροποιείται καθαρά (με κουμπί ▶/⏸ για συνεχή κίνηση αν θέλεις).
  • Υποστηρίζει αυτόματη υψηλή ανάλυση (280×180) όταν γίνει Swap (⇄) στον κύριο
    καμβά, και σωστή αναλογία 1:1 ώστε οι γωνίες (π.χ. 52° σάρωση) να είναι ακριβείς!
"""

import numpy as np
from PySide6.QtCore import Qt, QTimer, QRectF, QPointF
from PySide6.QtGui import QImage, QPainter, QPen, QColor, QBrush, QFont
from PySide6.QtWidgets import QWidget, QSizePolicy

from . import theme
from .fdtd_widget import _build_lut
from .i18n import tr


def _safe(obj, attr, default):
    w = getattr(obj, attr, None)
    if w is None:
        return default
    for m in ("value", "currentIndex"):
        if hasattr(w, m):
            try:
                return getattr(w, m)()
            except Exception:
                return default
    return default


# Προϋπολογισμένα πλέγματα: compact (180×120) & expanded/swapped (280×186) με 1.5:1 αναλογία
_XLIM = (-1.50, 1.50)
_YLIM = (-1.00, 1.00)
_GRIDS = {}


def _get_grid(hi_res=False):
    key = bool(hi_res)
    if key not in _GRIDS:
        nx, ny = (280, 186) if key else (180, 120)
        xg = np.linspace(_XLIM[0], _XLIM[1], nx, dtype=np.float32)
        yg = np.linspace(_YLIM[1], _YLIM[0], ny, dtype=np.float32)
        _GRIDS[key] = np.meshgrid(xg, yg)
    return _GRIDS[key]


_K = np.float32(2.0 * np.pi * 2.15)


def _dipole_field(XX, YY, L_lam=0.5, x0=0.0, y0=0.0, k=_K):
    dx = XX - x0
    dy = YY - y0
    r = np.hypot(dx, dy) + 0.09
    th = np.arctan2(np.abs(dx), dy)
    kl2 = np.pi * max(L_lam, 0.05)
    st = np.sin(th)
    ct = np.cos(th)
    if L_lam < 0.12:
        pat = st
    else:
        pat = (np.cos(kl2 * ct) - np.cos(kl2)) / np.where(st < 1e-4, 1.0, st)
        pat = np.where(st < 1e-4, 0.0, pat)
    pat = pat / max(float(np.max(np.abs(pat))), 1e-6)
    return (pat * np.exp(-1j * k * r) / np.sqrt(r)).astype(np.complex64)


def _array_field(XX, YY, xs, ys, weights, k=_K):
    E = np.zeros_like(XX, dtype=np.complex64)
    for x0, y0, w in zip(xs, ys, weights):
        if abs(w) < 1e-6:
            continue
        r = np.hypot(XX - x0, YY - y0) + 0.09
        E += (w * np.exp(-1j * k * r) / np.sqrt(r)).astype(np.complex64)
    return E


# ============================================================================
#  Σκηνές φυσικής ανά σελίδα (διαβάζουν ΖΩΝΤΑΝΑ τις παραμέτρους της σελίδας!)
# ============================================================================

def _scene_radiation(page, XX, YY):
    L = _safe(page, "len_slider", _safe(page, "l_slider", 50))
    if L > 5:
        L = L / 100.0
    E = _dipole_field(XX, YY, L)
    hh = float(np.clip(0.24 + 0.28 * L, 0.22, 0.74))
    ov = [
        ("wire", 0, 0.05, 0, hh, 1.0 + 0j, 4.5),
        ("wire", 0, -0.05, 0, -hh, 1.0 + 0j, 4.5),
        ("feed", 0, 0),
        ("text", 0.0, 0.85, f"l = {L:.2f} λ", "text"),
    ]
    return E, ov, tr(f"Κύμα & ρεύμα διπόλου (l={L:.2f}λ)", f"Dipole wave & current (l={L:.2f}λ)")


def _scene_pattern(page, XX, YY):
    idx = int(_safe(page, "pat", 1))
    L = _safe(page, "len_slider", 100) / 100.0 if idx == 2 else (0.1 if idx == 0 else 0.5)
    if idx == 3:
        n = int(_safe(page, "n_slider", 4))
        r = np.hypot(XX, YY + 0.45) + 0.09
        ang = np.arctan2(XX, YY + 0.45)
        pat = np.maximum(np.cos(ang), 0.0) ** max(1.0, n * 0.6)
        E = (pat * np.exp(-1j * _K * r) / np.sqrt(r)).astype(np.complex64)
        t = np.linspace(-0.45, 0.45, 25)
        ov = [("arc_dish", list(zip(t, -0.58 + 0.4 * t ** 2))), ("feed", 0, -0.35)]
        return E, ov, tr(f"Κατευθυντικό κύμα (cos^{n}θ)", f"Directional wave (cos^{n}θ)")
    E = _dipole_field(XX, YY, L)
    hh = float(np.clip(0.24 + 0.28 * L, 0.22, 0.70))
    ov = [("wire", 0, 0.05, 0, hh, 1.0, 4.2), ("wire", 0, -0.05, 0, -hh, 1.0, 4.2), ("feed", 0, 0)]
    return E, ov, tr(f"Κύμα ακτινοβολίας (l={L:.2f}λ)", f"Radiated wave (l={L:.2f}λ)")


def _scene_regions(page, XX, YY):
    E = _dipole_field(XX, YY, 0.5)
    ov = [
        ("circle", 0, 0, 0.28, "accent3", True),
        ("circle", 0, 0, 0.56, "accent2", True),
        ("circle", 0, 0, 0.86, "accent", True),
        ("wire", 0, -0.18, 0, 0.18, 1.0, 4.0),
        ("feed", 0, 0),
        ("text", 0.0, 0.88, "Reactive · Fresnel · Far-Field", "text"),
    ]
    return E, ov, tr("Πεδιακές περιοχές", "Field regions wave")


def _scene_directivity(page, XX, YY):
    r1 = np.hypot(XX + 0.78, YY) + 0.08
    E1 = 0.55 * np.exp(-1j * _K * r1) / np.sqrt(r1)
    r2 = np.hypot(XX - 0.15, YY) + 0.08
    ang = np.arctan2(YY, XX - 0.15)
    pat = np.maximum(np.cos(ang), 0.0) ** 4
    E2 = 1.45 * pat * np.exp(-1j * _K * r2) / np.sqrt(r2)
    E = np.where(XX < -0.15, E1, E2).astype(np.complex64)
    ov = [("feed", -0.78, 0), ("feed", 0.15, 0),
          ("text", -0.78, -0.82, "Isotropic", "dim"),
          ("text", 0.78, -0.82, "Directional", "accent")]
    return E, ov, tr("Ισοτροπικό vs Κατευθυντικό", "Isotropic vs Directional")


def _scene_polarization(page, XX, YY):
    ex = _safe(page, "ex_slider", 100) / 100.0
    ey = _safe(page, "ey_slider", 100) / 100.0
    dphi = np.radians(_safe(page, "dphi_slider", 90))
    env = np.exp(-(YY / 0.58) ** 2)
    E = (env * (ex * np.exp(-1j * _K * XX) + 0.65 * ey * np.exp(1j * (dphi - _K * XX)))).astype(np.complex64)
    ov = [
        ("wire", -1.18, -0.45, -1.18, 0.45, ey * np.exp(1j * dphi), 4.0),
        ("wire", -1.35, -0.22, -1.01, 0.22, ex, 3.5),
        ("feed", -1.18, 0),
        ("arrow", -0.85, 0.78, 1.15, 0.78, "accent", "k →"),
    ]
    return E, ov, tr(f"Κύμα πόλωσης (Δφ={np.degrees(dphi):.0f}°)", f"Polarization wave (Δφ={np.degrees(dphi):.0f}°)")


def _scene_plf(page, XX, YY):
    psi = float(_safe(page, "psi_slider", 30))
    env = np.exp(-(YY / 0.55) ** 2) * (XX >= -1.0) * (XX <= 1.0)
    E = (env * np.exp(-1j * _K * (XX + 1.0))).astype(np.complex64)
    rad = np.radians(psi)
    dx, dy = 0.45 * np.sin(rad), 0.45 * np.cos(rad)
    ov = [
        ("wire", -1.02, -0.45, -1.02, 0.45, 1.0, 4.2),
        ("feed", -1.02, 0),
        ("wire", 1.02 - dx, -dy, 1.02 + dx, dy, np.cos(rad), 4.2),
        ("feed", 1.02, 0),
        ("text", 0.0, 0.80, f"ψ = {psi:.0f}° · PLF = {np.cos(rad)**2:.2f}", "accent"),
    ]
    return E, ov, tr(f"Ζεύξη πόλωσης (ψ={psi:.0f}°)", f"Polarization match (ψ={psi:.0f}°)")


def _scene_friis(page, XX, YY):
    r = np.hypot(XX + 1.05, YY) + 0.08
    ang = np.arctan2(YY, XX + 1.05)
    beam = np.maximum(np.cos(ang), 0.0) ** 3
    E = (beam * np.exp(-1j * _K * r) / np.sqrt(r)).astype(np.complex64)
    t = np.linspace(-0.32, 0.32, 20)
    ov = [("arc_dish", list(zip(-1.18 + 0.45 * t ** 2, t))),
          ("arc_dish", list(zip(1.18 - 0.45 * t ** 2, t))),
          ("feed", -1.02, 0), ("feed", 1.02, 0),
          ("text", -1.05, -0.58, "TX", "accent2"), ("text", 1.05, -0.58, "RX", "accent4")]
    return E, ov, tr("Ζεύξη Friis / Ραντάρ", "Friis / Radar propagation")


def _scene_mom(page, XX, YY):
    geom = int(_safe(page, "geom", 0))
    L = float(_safe(page, "L", 0.5))
    apex = float(_safe(page, "apex", 120.0))
    if geom == 0:
        E = _dipole_field(XX, YY, L)
        hh = float(np.clip(0.24 + 0.30 * L, 0.22, 0.72))
        ov = [("wire", 0, 0.05, 0, hh, 1.0, 4.5), ("wire", 0, -0.05, 0, -hh, 1.0, 4.5), ("feed", 0, 0)]
        return E, ov, tr(f"MoM Δίπολο (l={L:.2f}λ)", f"MoM Dipole (l={L:.2f}λ)")
    if geom == 1:
        ang = np.radians(apex / 2.0)
        arm = float(np.clip(0.35 + 0.5 * L, 0.35, 0.78))
        pts = np.linspace(0.08, arm, 5)
        xs = np.concatenate([pts * np.sin(ang), -pts * np.sin(ang)])
        ys = np.concatenate([0.28 - pts * np.cos(ang), 0.28 - pts * np.cos(ang)])
        ws = np.concatenate([np.sin(np.pi * (1 - pts / arm)), np.sin(np.pi * (1 - pts / arm))])
        E = _array_field(XX, YY, xs, ys, ws)
        ov = [("wire", 0, 0.28, arm * np.sin(ang), 0.28 - arm * np.cos(ang), 1.0, 4.0),
              ("wire", 0, 0.28, -arm * np.sin(ang), 0.28 - arm * np.cos(ang), 1.0, 4.0),
              ("feed", 0, 0.28)]
        return E, ov, f"3D MoM V-Dipole (α={apex:.0f}°, l={L:.2f}λ)"
    if geom == 2:
        E = _dipole_field(XX, YY, max(L, 0.2), 0.0, -0.45)
        E = np.where(YY >= -0.45, E, 0.0).astype(np.complex64)
        hh = float(np.clip(0.38 + 0.52 * L, 0.32, 1.05))
        ov = [("ground", -1.35, -0.45, 1.35, -0.45), ("wire", 0, -0.42, 0, -0.45 + hh, 1.0, 4.5), ("feed", 0, -0.44)]
        return E, ov, tr(f"3D MoM Μονόπολο (H={L/2:.2f}λ)", f"3D MoM Monopole (H={L/2:.2f}λ)")
    if geom == 3:
        E = _dipole_field(XX, YY, L)
        hh = float(np.clip(0.28 + 0.45 * L, 0.30, 0.68)); s = 0.16
        ov = [("wire", -s, -hh, -s, hh, 1.0, 3.4), ("wire", s, -hh, s, hh, 1.0, 3.4),
              ("wire", -s, hh, s, hh, 0.5, 3.0), ("wire", -s, -hh, s, -hh, 0.5, 3.0), ("feed", -s, 0)]
        return E, ov, tr(f"3D MoM Αναδιπλωμένο (l={L:.2f}λ)", f"3D MoM Folded (l={L:.2f}λ)")
    ang = np.linspace(0, 2 * np.pi, 16, endpoint=False)
    R = float(np.clip(0.22 + 0.22 * L, 0.22, 0.56))
    ws = np.cos(ang * max(1.0, L)) if L > 0.4 else np.ones_like(ang)
    E = _array_field(XX, YY, R * np.cos(ang), R * np.sin(ang), ws)
    ov = [("circle", 0, 0, R, "copper", False), ("feed", R, 0)]
    return E, ov, tr(f"3D MoM Βρόχος (C={L:.2f}λ)", f"3D MoM Loop (C={L:.2f}λ)")


def _scene_image(page, XX, YY):
    h = _safe(page, "h_slider", 25) / 100.0
    ori = int(_safe(page, "orient", 0))
    y_src = float(np.clip(0.14 + 0.45 * h, 0.12, 0.72))
    sgn = -1.0 if ori == 0 else +1.0
    gy = -0.32
    y_real = gy + y_src
    y_img = gy - y_src
    k_eff = np.float32(np.clip(2.0 * np.pi * (y_src / max(h, 0.05)), 8.0, 20.0))
    E = _array_field(XX, YY, [0.0, 0.0], [y_real, y_img], [1.0, sgn], k=k_eff)
    E = np.where(YY >= gy, E, 0.22 * E).astype(np.complex64)
    ov = [("ground", -1.4, gy, 1.4, gy)]
    if ori == 0:
        ov += [("wire", -0.28, y_real, 0.28, y_real, 1.0, 4.2),
               ("wire", -0.28, y_img, 0.28, y_img, -1.0, 2.5)]
    else:
        ov += [("wire", 0, y_real - 0.14, 0, y_real + 0.14, 1.0, 4.2),
               ("wire", 0, y_img - 0.14, 0, y_img + 0.14, 1.0, 2.5)]
    ov.append(("feed", 0, y_real))
    return E, ov, tr(f"Είδωλο PEC (h={h:.2f}λ)", f"PEC Image wave (h={h:.2f}λ)")


def _scene_loop(page, XX, YY):
    turns = int(_safe(page, "turns", 1))
    mu = float(_safe(page, "mu", 1.0))
    C = float(_safe(page, "C", 0.1))
    r = np.hypot(XX, YY) + 0.09
    th = np.arctan2(np.abs(XX), YY)
    from scipy.special import j1
    pat = j1(max(C, 0.05) * np.sin(th))
    pat = pat / max(float(np.max(np.abs(pat))), 1e-6)
    E = (pat * np.exp(-1j * _K * r) / np.sqrt(r)).astype(np.complex64)
    ov = [("circle", 0, 0, 0.36, "copper", False), ("feed", 0.36, 0)]
    if turns > 1:
        ov.append(("circle", 0, 0, 0.30, "copper", False))
    if mu > 1.5:
        ov.append(("box", -0.14, -0.44, 0.28, 0.88, "ground", f"μ={mu:.0f}"))
    return E, ov, tr(f"Βρόχος ({turns} σπ., C={C:.2f}λ)", f"Loop ({turns}T, C={C:.2f}λ)")


def _scene_array_generic(page, XX, YY, weights=None, failed=None, title=None):
    N = int(_safe(page, "n_slider", _safe(page, "N", 8)))
    d = float(_safe(page, "d_slider", _safe(page, "d", 0.5)))
    if d > 5:
        d /= 100.0
    n_s = min(max(N, 2), 14)
    # Σταθερή κλίμακα μήκους κύματος ώστε η αλλαγή d να φαίνεται αληθινά γεωμετρικά!
    lam_scr = 0.42
    d_scr = d * lam_scr
    if (n_s - 1) * d_scr > 2.4:
        lam_scr = 2.4 / max((n_s - 1) * d, 1e-3)
        d_scr = d * lam_scr
    k_eff = np.float32(2.0 * np.pi / max(lam_scr, 0.08))
    xs = (np.arange(n_s) - (n_s - 1) / 2.0) * d_scr
    ys = np.full(n_s, -0.48)

    if hasattr(page, "beta_slider") and not hasattr(page, "scan"):
        beta = np.radians(float(_safe(page, "beta_slider", 0.0)))
    elif hasattr(page, "beta") and not hasattr(page, "scan"):
        beta = np.radians(float(_safe(page, "beta", 0.0)))
    else:
        scan = float(_safe(page, "scan", 0.0))
        beta = -2 * np.pi * d * np.sin(np.radians(scan))

    w_amp = np.ones(n_s) if weights is None else np.interp(
        np.linspace(0, 1, n_s), np.linspace(0, 1, len(weights)), np.abs(weights))
    ws = w_amp * np.exp(1j * beta * np.arange(n_s))
    failed_set = set(failed or [])
    for fi in failed_set:
        if 0 <= fi < n_s:
            ws[fi] = 0.0
    E = _array_field(XX, YY, xs, ys, ws, k=k_eff)
    ov = []
    for k_i, (x, w) in enumerate(zip(xs, ws)):
        if k_i in failed_set:
            ov.append(("dead", x, -0.48))
        else:
            ov.append(("wire", x, -0.56, x, -0.40, w, 3.2))
            ov.append(("feed", x, -0.48))
    ttl = title or tr(f"Κύμα διάταξης (N={N}, d={d:.2f}λ)", f"Array wave (N={N}, d={d:.2f}λ)")
    return E, ov, ttl


def _scene_schelkunoff(page, XX, YY):
    from . import arrays as AR
    zs = getattr(page, "zeros", None)
    if zs:
        w = AR.schelkunoff_weights(zs)
        return _scene_array_generic(page, XX, YY, weights=w, title=f"Schelkunoff (N={len(w)})")
    return _scene_array_generic(page, XX, YY, title="Schelkunoff wave")


def _scene_yagi(page, XX, YY):
    res = getattr(page, "_last_res", None)
    if res is not None and len(res.wires) >= 2:
        xs_raw = np.array([w["x"] for w in res.wires], dtype=float)
        span_lam = max(xs_raw[-1] - xs_raw[0], 0.4)
        scale = min(1.8 / span_lam, 1.3)
        xs = (xs_raw - 0.5 * (xs_raw[0] + xs_raw[-1])) * scale - 0.20
        k_eff = np.float32(2.0 * np.pi / max(scale, 0.2))
        I_c = np.array([c[len(c) // 2] for c in res.coeffs], dtype=complex)
        I_c = I_c / max(float(np.max(np.abs(I_c))), 1e-9)
        E = _array_field(XX, YY, xs, np.zeros_like(xs), I_c, k=k_eff)
        ov = [("wire", xs[0] - 0.08, 0, xs[-1] + 0.10, 0, 0.2, 2.5)]
        for k_i, (x, w, ic) in enumerate(zip(xs, res.wires, I_c)):
            hh = float(np.clip(w["L"] * 0.85, 0.24, 0.55))
            ov.append(("wire", x, -hh, x, hh, ic, 3.6))
            if k_i == res.feed_wire:
                ov.append(("feed", x, 0))
        return E, ov, tr(f"Yagi MoM ({len(xs)} στοιχεία)", f"Yagi MoM ({len(xs)} elements)")
    return _scene_array_generic(page, XX, YY, title="Yagi–Uda")


def _scene_lpda(page, XX, YY):
    xs = np.linspace(-1.05, 0.65, 9)
    env = np.exp(-((np.arange(9) - 5.0) / 1.8) ** 2)
    ws = env * np.exp(-1j * np.pi * 0.85 * np.arange(9))
    E = _array_field(XX, YY, xs, np.zeros_like(xs), ws, k=np.float32(13.5))
    ov = [("wire", -1.10, 0, 0.72, 0, 0.2, 2.2)]
    for k_i, (x, w) in enumerate(zip(xs, ws)):
        hh = 0.65 * (0.85 ** k_i)
        ov.append(("wire", x, -hh, x, hh, w, 3.2))
    ov.append(("feed", 0.72, 0))
    return E, ov, tr("LPDA ενεργός περιοχή", "LPDA active region")


def _scene_helix(page, XX, YY):
    N = int(_safe(page, "N", 10))
    C = float(_safe(page, "C", 1.0))
    r = np.hypot(XX + 0.55, YY) + 0.08
    ang = np.arctan2(YY, XX + 0.55)
    if C < 0.5:
        pat = np.abs(np.sin(ang))
    else:
        pat = np.maximum(np.cos(ang), 0.0) ** min(8.0, max(2.0, N * 0.45))
    E = (pat * np.exp(-1j * _K * r) / np.sqrt(r)).astype(np.complex64)
    n_d = min(N, 8)
    ov = [("ground", -1.15, -0.52, -1.15, 0.52), ("feed", -1.12, -0.22)]
    for k_i in range(n_d):
        x0 = -1.08 + k_i * 0.13
        ov.append(("wire", x0, -0.26, x0 + 0.09, 0.26, np.exp(-1j * 0.9 * k_i), 2.8))
    return E, ov, tr(f"Ελικοειδής (N={N}, C={C:.2f}λ)", f"Helical (N={N}, C={C:.2f}λ)")


def _scene_aperture_or_horn(page, XX, YY, is_horn=False):
    n_s = 13
    mouth_h = 0.78 if is_horn else float(np.clip(0.32 + 0.14 * float(_safe(page, "a", 2.0)), 0.35, 0.88))
    ys = np.linspace(-mouth_h / 2, mouth_h / 2, n_s)
    xs = np.full(n_s, -0.45)
    amp = np.cos(np.pi * ys / (mouth_h * 1.05))
    quad_ph = -2.2 * (ys / (mouth_h / 2)) ** 2 if is_horn else np.zeros_like(ys)
    ws = amp * np.exp(1j * quad_ph)
    E = _array_field(XX, YY, xs, ys, ws, k=np.float32(15.0))
    E = np.where(XX >= -0.48, E, 0.18 * E).astype(np.complex64)
    if is_horn:
        ov = [("wire", -1.25, 0.14, -0.95, 0.14, 0.5, 3.0),
              ("wire", -1.25, -0.14, -0.95, -0.14, 0.5, 3.0),
              ("wire", -0.95, 0.14, -0.45, mouth_h / 2, 0.8, 3.2),
              ("wire", -0.95, -0.14, -0.45, -mouth_h / 2, 0.8, 3.2),
              ("feed", -1.12, 0)]
        return E, ov, tr("Κύμα & μέτωπο φάσης χοάνης", "Horn wavefront & phase")
    ov = [("ground", -0.48, mouth_h / 2, -0.48, 0.95),
          ("ground", -0.48, -0.95, -0.48, -mouth_h / 2), ("feed", -0.48, 0)]
    return E, ov, tr("Περίθλαση ανοίγματος (Huygens)", "Aperture diffraction (Huygens)")


def _scene_patch(page, XX, YY):
    d = getattr(page, "_last", None)
    er = d["er"] if isinstance(d, dict) and "er" in d else 4.4
    h_mm = d["h"] * 1e3 if isinstance(d, dict) and "h" in d else 1.6
    fr_ghz = d["fr"] / 1e9 if isinstance(d, dict) and "fr" in d else 2.4
    gy = -0.56
    sub_h = float(np.clip(0.10 + 0.045 * h_mm, 0.10, 0.28))
    py = gy + sub_h
    L_half = float(np.clip(0.62 / np.sqrt(max(er, 1.0)) + 0.22, 0.30, 0.58))
    E_rad = _array_field(XX, YY, [-L_half, L_half], [py, py], [1.0, 1.0], k=np.float32(13.0))
    E_rad = np.where(YY >= py, E_rad, 0.0)
    in_cav = (YY >= gy) & (YY < py) & (np.abs(XX) <= L_half)
    E_cav = np.where(in_cav, 2.2 * np.cos(np.pi * XX / (2 * L_half)), 0.0)
    E = (E_rad + E_cav).astype(np.complex64)
    ov = [("box", -1.15, gy, 2.30, sub_h, "substrate", ""),
          ("ground", -1.25, gy, 1.25, gy),
          ("wire", -L_half, py, L_half, py, 1.0, 4.8),
          ("feed", -L_half, py), ("feed", L_half, py),
          ("text", 0.0, gy - 0.16, f"fr={fr_ghz:.1f} GHz · εr={er:g} · h={h_mm:.2f} mm", "dim")]
    return E, ov, tr("Patch κοιλότητα & 2 σχισμές", "Patch cavity & 2-slot wave")


def _scene_reflector(page, XX, YY):
    fd = float(_safe(page, "fd", 0.4))
    D = 1.45
    f = float(np.clip(fd * D, 0.30, 0.95))
    vx = -1.05
    fx = vx + f
    x_dish = vx + (YY ** 2) / (4 * f)
    in_beam = (np.abs(YY) <= D / 2) & (XX >= x_dish)
    E_plane = np.where(in_beam, 1.15 * np.exp(-1j * _K * (XX - vx)), 0.0)
    r_feed = np.hypot(XX - fx, YY) + 0.08
    E_feed = np.where((XX >= x_dish) & (XX < fx + 0.15), 0.55 * np.exp(-1j * _K * r_feed) / np.sqrt(r_feed), 0.0)
    E = (E_plane + E_feed).astype(np.complex64)
    ys = np.linspace(-D / 2, D / 2, 40)
    xs = vx + (ys ** 2) / (4 * f)
    ov = [("arc_dish", list(zip(xs, ys))), ("feed", fx, 0)]
    return E, ov, tr(f"Παραβολικός (f/D={fd:.2f})", f"Parabolic dish (f/D={fd:.2f})")


def _scene_smith_line(page, XX, YY):
    R = float(_safe(page, "R", 20.0))
    X = float(_safe(page, "X", 30.0))
    Z0 = float(_safe(page, "Z0", 50.0))
    ZL = complex(R, X)
    G = (ZL - Z0) / (ZL + Z0)
    env_top = np.exp(-((YY - 0.44) / 0.24) ** 2)
    env_bot = np.exp(-((YY + 0.44) / 0.24) ** 2)
    k_tl = np.float32(11.5)
    E_unm = env_top * (np.exp(-1j * k_tl * XX) + G * np.exp(1j * k_tl * XX))
    E_mat = env_bot * np.exp(-1j * k_tl * XX)
    E = (E_unm + E_mat).astype(np.complex64)
    vswr = (1 + abs(G)) / max(1 - abs(G), 1e-3)
    ov = [("wire", -1.4, 0.44, 1.4, 0.44, 0.3, 1.4),
          ("wire", -1.4, -0.44, 1.4, -0.44, 0.3, 1.4),
          ("text", 0.0, 0.82, f"Unmatched (VSWR={vswr:.1f})", "accent3"),
          ("text", 0.0, -0.84, "Matched (VSWR=1.0)", "accent")]
    return E, ov, tr(f"Γραμμή μεταφοράς (VSWR={vswr:.1f} → 1.0)", f"Transmission line (VSWR={vswr:.1f} → 1.0)")


def _scene_smart_mimo(page, XX, YY):
    from . import arrays as AR
    N = min(int(_safe(page, "N", 10)), 14)
    d = float(_safe(page, "d", 0.5))
    ts = float(_safe(page, "th_sig", 15.0))
    ti1 = float(_safe(page, "th_int1", -35.0))
    ti2 = float(_safe(page, "th_int2", 32.0))
    snr = float(_safe(page, "snr", 15.0))
    w, _ = AR.mvdr_weights(N, d, ts, [ti1, ti2], snr_db=snr, inr_db=30.0)
    lam_scr = 0.42
    d_scr = d * lam_scr
    if (N - 1) * d_scr > 2.3:
        lam_scr = 2.3 / max((N - 1) * d, 1e-3)
        d_scr = d * lam_scr
    k_eff = np.float32(2.0 * np.pi / max(lam_scr, 0.08))
    xs = (np.arange(N) - (N - 1) / 2.0) * d_scr
    # Υπέρθεση εκπομπής με w* ώστε η δέσμη να στοχεύει +ts και οι μηδενισμοί στα ti1, ti2!
    E = _array_field(XX, YY, xs, np.full(N, -0.58), w.conj(), k=k_eff)
    ov = [("wire", x, -0.64, x, -0.52, wi, 3.0) for x, wi in zip(xs, w.conj())]
    ov += [("feed", x, -0.58) for x in xs]
    # Βέλος SOI (+ts από broadside = +y) και 2 παρεμβολείς (ti1, ti2)
    rs = np.radians(90.0 - ts)
    ov.append(("arrow", 0, -0.54, 1.15 * np.cos(rs), -0.54 + 1.15 * np.sin(rs), "good", f"SOI {ts:.0f}°"))
    for idx_i, ti in enumerate((ti1, ti2), 1):
        ri = np.radians(90.0 - ti)
        ov.append(("arrow", 1.15 * np.cos(ri), -0.54 + 1.15 * np.sin(ri),
                   0.30 * np.cos(ri), -0.54 + 0.30 * np.sin(ri), "danger", f"N{idx_i}"))
    return E, ov, tr(f"MVDR (SOI {ts:.0f}° · Nulls {ti1:.0f}°, {ti2:.0f}°)",
                     f"MVDR (SOI {ts:.0f}° · Nulls {ti1:.0f}°, {ti2:.0f}°)")


def _scene_slot(page, XX, YY):
    L = float(_safe(page, "L", 0.48))
    E = _dipole_field(XX, YY, L)
    hh = float(np.clip(0.24 + 0.28 * L, 0.22, 0.65))
    ov = [("ground", 0, hh, 0, 0.95), ("ground", 0, -0.95, 0, -hh),
          ("wire", 0, -hh, 0, hh, 1.0, 2.5), ("feed", 0, 0),
          ("text", 0.0, -0.84, f"Babinet Slot (l={L:.2f}λ)", "accent2")]
    return E, ov, tr(f"Σχισμοκεραία (l={L:.2f}λ)", f"Slot antenna (l={L:.2f}λ)")


def _scene_measurement(page, XX, YY):
    env = np.exp(-(YY / 0.34) ** 2)
    E = (env * (np.exp(-1j * 12.0 * XX) + 0.22 * np.exp(1j * 12.0 * XX))).astype(np.complex64)
    ov = [("box", -1.40, -0.32, 0.56, 0.64, "accent4", "VNA"),
          ("box", 0.82, -0.30, 0.52, 0.60, "copper", "DUT"),
          ("wire", -0.84, 0, 0.82, 0, 1.0, 2.2)]
    return E, ov, tr("VNA σάρωση & ανάκλαση S11", "VNA sweep & S11 reflection")


LIVE_SCENES = {
    "Chapter1Radiation": _scene_radiation,
    "Chapter2Pattern": _scene_pattern,
    "Chapter2Regions": _scene_regions,
    "Chapter2Directivity": _scene_directivity,
    "Chapter2Polarization": _scene_polarization,
    "Chapter2PLF": _scene_plf,
    "Chapter2Friis": _scene_friis,
    "Chapter4Dipole": _scene_radiation,
    "MoMDipole": _scene_mom,
    "Chapter4Image": _scene_image,
    "LoopAntenna": _scene_loop,
    "Chapter6Array": _scene_array_generic,
    "Chapter6Synthesis": lambda p, X, Y: _scene_array_generic(p, X, Y, title=tr("Σύνθεση taper", "Tapered array wave")),
    "TaylorWoodward": lambda p, X, Y: _scene_array_generic(p, X, Y, title="Taylor / WL wave"),
    "Chapter6PatternMult": lambda p, X, Y: _scene_array_generic(p, X, Y, title=tr("Πολλαπλασιασμός", "Pattern mult. wave")),
    "Chapter6Planar": lambda p, X, Y: _scene_array_generic(p, X, Y, title=tr("Επίπεδη M×N", "Planar M×N wave")),
    "UVSpace": lambda p, X, Y: _scene_array_generic(p, X, Y, title=tr("Χώρος u–v", "u–v space wave")),
    "ArrayImpairments": lambda p, X, Y: _scene_array_generic(p, X, Y, failed=[1, 4], title=tr("Βλάβες στοιχείων", "Failed elements wave")),
    "SchelkunoffSynthesis": _scene_schelkunoff,
    "BeamSquintPage": lambda p, X, Y: _scene_array_generic(p, X, Y, title="Beam Squint wave"),
    "MutualCoupling": lambda p, X, Y: _scene_array_generic(p, X, Y, title=tr("Αμοιβαία σύζευξη", "Mutual coupling wave")),
    "SmithMatching": _scene_smith_line,
    "YagiUda": _scene_yagi,
    "LogPeriodic": _scene_lpda,
    "HelicalAntenna": _scene_helix,
    "ApertureAntenna": lambda p, X, Y: _scene_aperture_or_horn(p, X, Y, is_horn=False),
    "SlotBabinet": _scene_slot,
    "HornDesigner": lambda p, X, Y: _scene_aperture_or_horn(p, X, Y, is_horn=True),
    "Chapter14Patch": _scene_patch,
    "Chapter14Circular": _scene_patch,
    "ReflectorAntenna": _scene_reflector,
    "SmartMIMO": _scene_smart_mimo,
    "MeasurementCompare": _scene_measurement,
}


def has_live_scene(cls_name):
    return cls_name in LIVE_SCENES


# ============================================================================
#  60 FPS Reactive Native Qt Widget (QImage + QPainter)
# ============================================================================

class LiveFieldWidget(QWidget):
    """Αντιδραστικός 60 FPS καμβάς κύματος & ρεύματος:
      • Default (Reactive): σε κάθε αλλαγή παραμέτρου παίζει ένα σύντομο, ομαλό
        κυματικό burst (~1.1 s) δείχνοντας ζωντανά τη νέα σύνθεση και σταθεροποιείται!
      • Continuous Play (▶): προαιρετική συνεχής αναπαραγωγή όποτε το θέλει ο χρήστης.
      • Ακριβής αναλογία 1:1 (ισοτροπική κλίμακα) ώστε οι γωνίες σάρωσης να είναι αληθινές!
    """

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.setMinimumHeight(158)
        self._hi_res = False
        XX, YY = _get_grid(False)
        self._E_re = np.zeros_like(XX, dtype=np.float32)
        self._E_im = np.zeros_like(XX, dtype=np.float32)
        self._vmax = 1.0
        self._overlays = []
        self._title = ""
        self._phase = 0.0
        self._continuous = True      # True = ξεκινά αμέσως σε συνεχή ροή μόλις μπεις στη σελίδα (παύση με ⏸)
        self._burst_frames = 0       # πόσα καρέ απομένουν στο reactive burst (όταν είναι σε παύση)
        self._img_buf = None
        self._qimg = None
        self._last_page = None
        self._sync_lut()

        self._timer = QTimer(self)
        self._timer.setInterval(16)  # 60 FPS
        self._timer.timeout.connect(self._tick)

    def _sync_lut(self):
        self._theme_key = theme.CURRENT_THEME
        self._lut = _build_lut(theme.fdtd_colormap())

    def set_hi_res(self, hi: bool):
        hi = bool(hi)
        if hi != self._hi_res:
            self._hi_res = hi
            if self._last_page is not None:
                self.update_scene(self._last_page, trigger_burst=False)

    def set_continuous(self, on: bool):
        self._continuous = bool(on)
        if self._continuous and self.isVisible():
            self._timer.start()
        elif self._burst_frames <= 0:
            self._timer.stop()

    def showEvent(self, ev):
        super().showEvent(ev)
        if self._continuous or self._burst_frames > 0:
            self._timer.start()

    def hideEvent(self, ev):
        super().hideEvent(ev)
        self._timer.stop()

    def update_scene(self, page, trigger_burst=True):
        """Ανανεώνει ΑΜΕΣΑ το πεδίο με τις νέες παραμέτρους και ξεκινά σύντομο reactive burst."""
        fn = LIVE_SCENES.get(type(page).__name__)
        if fn is None:
            return
        self._last_page = page
        XX, YY = _get_grid(self._hi_res)
        try:
            Ec, overlays, title = fn(page, XX, YY)
        except Exception:
            return
        self._E_re = np.real(Ec).astype(np.float32)
        self._E_im = np.imag(Ec).astype(np.float32)
        mag = np.hypot(self._E_re, self._E_im)
        self._vmax = max(float(np.percentile(mag, 96.5)), 1e-4)
        self._overlays = overlays
        self._title = title
        if trigger_burst:
            # ~1.1 s (65 καρέ @ 60 FPS ≈ 1.65 περίοδοι κύματος) ζωντανή επίδειξη αν είναι σε παύση
            self._burst_frames = 65
        if (self._continuous or trigger_burst) and self.isVisible():
            self._timer.start()
        self._render_qimage()
        self.update()

    def _tick(self):
        self._phase = (self._phase + 0.16) % (2.0 * np.pi)
        self._render_qimage()
        self.update()
        if not self._continuous:
            self._burst_frames = max(0, self._burst_frames - 1)
            if self._burst_frames == 0:
                self._timer.stop()

    def _render_qimage(self):
        if self._theme_key != theme.CURRENT_THEME:
            self._sync_lut()
        c = np.float32(np.cos(self._phase))
        s = np.float32(np.sin(self._phase))
        field = self._E_re * c - self._E_im * s
        idx = np.clip(((field / self._vmax) * 127.5 + 127.5).astype(np.int32), 0, 255)
        self._img_buf = np.ascontiguousarray(self._lut[idx])
        h, w, _ = self._img_buf.shape
        self._qimg = QImage(self._img_buf.data, w, h, w * 4, QImage.Format_ARGB32)

    def _fit_rect(self):
        """Διατηρεί ακριβή αναλογία 3:2 (1:1 γεωμετρική κλίμακα ώστε οι γωνίες να είναι αληθινές!)."""
        pad = 3
        aw = max(1.0, self.width() - 2 * pad)
        ah = max(1.0, self.height() - 2 * pad)
        aspect = (_XLIM[1] - _XLIM[0]) / (_YLIM[1] - _YLIM[0])  # 1.5
        if aw / ah > aspect:
            h = ah
            w = h * aspect
        else:
            w = aw
            h = w / aspect
        return QRectF((self.width() - w) / 2.0, (self.height() - h) / 2.0, w, h)

    def _xy_to_px(self, x, y, r: QRectF):
        u = (x - _XLIM[0]) / (_XLIM[1] - _XLIM[0])
        v = (_YLIM[1] - y) / (_YLIM[1] - _YLIM[0])
        return QPointF(r.left() + u * r.width(), r.top() + v * r.height())

    def _color(self, key):
        m = {
            "accent": theme.ACCENT, "accent2": theme.ACCENT2, "accent3": theme.ACCENT3,
            "accent4": theme.ACCENT4, "copper": theme.COPPER, "ground": theme.GROUND,
            "substrate": theme.SUBSTRATE, "good": theme.GOOD, "danger": theme.DANGER,
            "text": theme.TEXT, "dim": theme.TEXT_DIM,
        }
        return QColor(m.get(key, theme.TEXT))

    def paintEvent(self, ev):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing, True)
        p.setRenderHint(QPainter.SmoothPixmapTransform, True)
        p.fillRect(self.rect(), QColor(theme.BG_PANEL))

        r = self._fit_rect()
        if self._qimg is not None:
            p.drawImage(r, self._qimg)
        else:
            p.fillRect(r, QColor(theme.BG_BASE))

        c_ph = np.cos(self._phase)
        s_ph = np.sin(self._phase)
        scale_f = max(1.0, min(1.8, r.width() / 320.0))
        for item in self._overlays:
            kind = item[0]
            if kind == "wire":
                _, x1, y1, x2, y2, amp, lw = item
                p1, p2 = self._xy_to_px(x1, y1, r), self._xy_to_px(x2, y2, r)
                p.setPen(QPen(QColor(theme.COPPER), (lw + 1.3) * scale_f, Qt.SolidLine, Qt.RoundCap))
                p.drawLine(p1, p2)
                ac = complex(amp)
                it = float(ac.real * c_ph - ac.imag * s_ph)
                glow = QColor("#38f8ff" if it >= 0 else "#ff5c8a")
                glow.setAlpha(int(min(240, 45 + 195 * min(abs(it), 1.0))))
                p.setPen(QPen(glow, max(1.6, lw * 0.65 * scale_f), Qt.SolidLine, Qt.RoundCap))
                p.drawLine(p1, p2)
            elif kind == "ground":
                _, x1, y1, x2, y2 = item
                p.setPen(QPen(QColor("#b0bac9" if not theme.is_light() else "#374151"), 2.6 * scale_f))
                p.drawLine(self._xy_to_px(x1, y1, r), self._xy_to_px(x2, y2, r))
            elif kind == "arc_dish":
                pts = [self._xy_to_px(x, y, r) for x, y in item[1]]
                p.setPen(QPen(QColor("#dce4f0" if not theme.is_light() else "#374151"),
                              3.2 * scale_f, Qt.SolidLine, Qt.RoundCap))
                for a, b in zip(pts, pts[1:]):
                    p.drawLine(a, b)
            elif kind == "box":
                _, x, y, w, h, ck, lab = item
                tl = self._xy_to_px(x, y + h, r)
                br = self._xy_to_px(x + w, y, r)
                col = self._color(ck)
                fill = QColor(col); fill.setAlpha(155)
                p.setPen(QPen(col, 1.4))
                p.setBrush(QBrush(fill))
                br_rect = QRectF(tl, br)
                p.drawRoundedRect(br_rect, 3, 3)
                if lab:
                    p.setPen(QColor("#ffffff"))
                    p.setFont(QFont("Segoe UI", int(8 * scale_f), QFont.Bold))
                    p.drawText(br_rect, Qt.AlignCenter, lab)
            elif kind == "circle":
                _, cx, cy, rad, ck, dashed = item
                pc = self._xy_to_px(cx, cy, r)
                rx = rad / (_XLIM[1] - _XLIM[0]) * r.width()
                ry = rad / (_YLIM[1] - _YLIM[0]) * r.height()
                p.setPen(QPen(self._color(ck), (2.2 if not dashed else 1.2) * scale_f,
                              Qt.DashLine if dashed else Qt.SolidLine))
                p.setBrush(Qt.NoBrush)
                p.drawEllipse(pc, rx, ry)
            elif kind == "feed":
                _, fx, fy = item
                pt = self._xy_to_px(fx, fy, r)
                p.setPen(QPen(QColor("#ffffff"), 1.3))
                p.setBrush(QBrush(QColor(theme.ACCENT3)))
                p.drawEllipse(pt, 3.6 * scale_f, 3.6 * scale_f)
            elif kind == "dead":
                _, fx, fy = item
                pt = self._xy_to_px(fx, fy, r)
                d_px = 4.2 * scale_f
                p.setPen(QPen(QColor(theme.DANGER), 2.2 * scale_f))
                p.drawLine(pt + QPointF(-d_px, -d_px), pt + QPointF(d_px, d_px))
                p.drawLine(pt + QPointF(-d_px, d_px), pt + QPointF(d_px, -d_px))
            elif kind == "arrow":
                _, x1, y1, x2, y2, ck, lab = item
                p1, p2 = self._xy_to_px(x1, y1, r), self._xy_to_px(x2, y2, r)
                col = self._color(ck)
                p.setPen(QPen(col, 2.0 * scale_f))
                p.drawLine(p1, p2)
                if lab:
                    p.setFont(QFont("Segoe UI", int(8.5 * scale_f), QFont.Bold))
                    p.drawText(p2 + QPointF(4, 0), lab)
            elif kind == "text":
                _, tx, ty, txt, ck = item
                pt = self._xy_to_px(tx, ty, r)
                p.setFont(QFont("Segoe UI", int(8.5 * scale_f), QFont.Bold))
                p.setPen(self._color(ck))
                p.drawText(QRectF(pt.x() - 160, pt.y() - 10, 320, 20), Qt.AlignCenter, txt)

        p.setPen(QPen(QColor(theme.BORDER), 1.0))
        p.setBrush(Qt.NoBrush)
        p.drawRoundedRect(r, 6, 6)
        p.end()

    def to_matplotlib_figure(self):
        from matplotlib.figure import Figure
        fig = Figure(figsize=(4.2, 2.8))
        ax = fig.add_axes([0.04, 0.04, 0.92, 0.86])
        c = np.float32(np.cos(self._phase))
        s = np.float32(np.sin(self._phase))
        field = self._E_re * c - self._E_im * s
        ax.imshow(field, cmap=theme.fdtd_colormap(), vmin=-self._vmax, vmax=self._vmax,
                  extent=[_XLIM[0], _XLIM[1], _YLIM[0], _YLIM[1]], aspect="auto")
        ax.set_xticks([]); ax.set_yticks([])
        ax.set_title(self._title or "Live EM Field", fontsize=9)
        return fig
