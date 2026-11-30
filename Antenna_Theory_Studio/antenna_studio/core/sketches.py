"""
core/sketches.py — Παραμετρική μηχανή φυσικών σκαριφημάτων κεραιών (live engineering views).

Κάθε σελίδα προσομοίωσης αποκτά ζωντανή οπτικοποίηση της ΠΡΑΓΜΑΤΙΚΗΣ κεραίας
ή διάταξης που προσομοιώνεται (χάλκινοι αγωγοί, υποστρώματα PCB, γραμμές
τροφοδοσίας, κυματοδηγοί, ανακλαστήρες, κύματα, διαστάσεις), πλήρως προσαρμοσμένη
στο ενεργό θέμα (Dark / Light) και στους ολισθητές της σελίδας.
"""

import numpy as np
from matplotlib.patches import Rectangle, Polygon, Circle, FancyArrowPatch, Arc, Wedge

from . import theme
from .i18n import tr


# ---------------------------------------------------------------------------
#  Βοηθητικά σχεδίασης (επίπεδο γείωσης, τροφοδοσία, πηνίο, πυκνωτής, κύματα)
# ---------------------------------------------------------------------------

def _setup(ax, xlim=(-1.4, 1.4), ylim=(-1.0, 1.0), title=None):
    ax.set_xlim(*xlim)
    ax.set_ylim(*ylim)
    ax.set_aspect("equal", adjustable="box")
    ax.set_xticks([])
    ax.set_yticks([])
    if title:
        ax.set_title(title, color=theme.TEXT, fontsize=8.5, pad=3)


def _ground_plane(ax, x0, x1, y, hatch_h=0.14):
    ax.plot([x0, x1], [y, y], color=theme.GROUND, lw=2.2)
    xs = np.linspace(x0 + 0.08, x1 - 0.04, 14)
    for x in xs:
        ax.plot([x, x - hatch_h * 0.7], [y, y - hatch_h], color=theme.GROUND, lw=0.9, alpha=0.8)


def _feed_source(ax, x, y, r=0.065):
    ax.add_patch(Circle((x, y), r, fc=theme.BG_PANEL, ec=theme.ACCENT3, lw=1.6, zorder=8))
    ax.plot(x, y, "o", color=theme.ACCENT3, ms=2.5, zorder=9)


def _wave_arcs(ax, x, y, ang_deg=0.0, radii=(0.35, 0.55, 0.75), span=55, color=None):
    c = color or theme.ACCENT
    for k, r in enumerate(radii):
        arc = Arc((x, y), 2 * r, 2 * r, angle=0, theta1=ang_deg - span / 2,
                  theta2=ang_deg + span / 2, color=c, lw=1.3, alpha=0.85 - 0.2 * k)
        ax.add_patch(arc)


def _beam_arrow(ax, x0, y0, ang_deg, length=0.75, color=None, label=None):
    c = color or theme.ACCENT
    rad = np.radians(ang_deg)
    x1, y1 = x0 + length * np.cos(rad), y0 + length * np.sin(rad)
    ax.annotate("", xy=(x1, y1), xytext=(x0, y0),
                arrowprops=dict(arrowstyle="-|>", color=c, lw=2.0))
    if label:
        ax.text(x1 + 0.06 * np.cos(rad), y1 + 0.06 * np.sin(rad), label,
                color=c, fontsize=7.5, ha="center", va="center", weight="bold")


def _safe_val(obj, attr, default):
    w = getattr(obj, attr, None)
    if w is None:
        return default
    if hasattr(w, "value"):
        try:
            return w.value()
        except Exception:
            return default
    if hasattr(w, "currentIndex"):
        try:
            return w.currentIndex()
        except Exception:
            return default
    return default


def _inductor(ax, x0, y0, x1, y1, n_coils=4, amp=0.07, color=None):
    c = color or theme.ACCENT2
    t = np.linspace(0, 1, 80)
    dx, dy = x1 - x0, y1 - y0
    L = np.hypot(dx, dy)
    if L < 1e-6:
        return
    ux, uy = dx / L, dy / L
    nx, ny = -uy, ux
    # Ακριανά ευθύγραμμα τμήματα + τόξα
    w = np.where((t > 0.12) & (t < 0.88), np.abs(np.sin(n_coils * np.pi * (t - 0.12) / 0.76)) * amp, 0.0)
    xs = x0 + t * dx + w * nx
    ys = y0 + t * dy + w * ny
    ax.plot(xs, ys, color=c, lw=1.8)


def _capacitor(ax, x0, y0, x1, y1, gap=0.07, plate=0.14, color=None):
    c = color or theme.ACCENT4
    dx, dy = x1 - x0, y1 - y0
    L = np.hypot(dx, dy)
    if L < 1e-6:
        return
    ux, uy = dx / L, dy / L
    nx, ny = -uy, ux
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2
    p1x, p1y = mx - ux * gap / 2, my - uy * gap / 2
    p2x, p2y = mx + ux * gap / 2, my + uy * gap / 2
    ax.plot([x0, p1x], [y0, p1y], color=c, lw=1.6)
    ax.plot([p2x, x1], [p2y, y1], color=c, lw=1.6)
    ax.plot([p1x - nx * plate, p1x + nx * plate], [p1y - ny * plate, p1y + ny * plate], color=c, lw=2.2)
    ax.plot([p2x - nx * plate, p2x + nx * plate], [p2y - ny * plate, p2y + ny * plate], color=c, lw=2.2)


# ---------------------------------------------------------------------------
#  Σκαριφήματα ανά σελίδα (με παραμέτρους από τα controls της σελίδας!)
# ---------------------------------------------------------------------------

def sketch_radiation(page, ax):
    _setup(ax, (-1.4, 1.4), (-0.85, 0.85), tr("Δίγραμμη → Ανοικτό δίπολο", "Two-wire → Flared dipole"))
    # Γραμμή μεταφοράς που ανοίγει σε δίπολο
    ax.plot([-1.25, -0.35, -0.15], [0.10, 0.10, 0.62], color=theme.COPPER, lw=3.0)
    ax.plot([-1.25, -0.35, -0.15], [-0.10, -0.10, -0.62], color=theme.COPPER, lw=3.0)
    _feed_source(ax, -1.25, 0.0, 0.08)
    # Αποσπώμενοι βρόχοι ηλεκτρικού πεδίου (κύματα)
    for k, (cx, rx, ry) in enumerate([(0.32, 0.24, 0.44), (0.85, 0.30, 0.58)]):
        t = np.linspace(0, 2 * np.pi, 60)
        ax.plot(cx + rx * np.cos(t), ry * np.sin(t), color=theme.ACCENT, lw=1.5 - 0.3 * k, alpha=0.85 - 0.2 * k)
    ax.text(0.85, 0.68, "E-field loops", color=theme.ACCENT, fontsize=7.5, ha="center")
    ax.text(-0.8, 0.25, "TL", color=theme.COPPER, fontsize=7.5, ha="center")


def sketch_pattern(page, ax):
    idx = _safe_val(page, "pat", 1)
    L = _safe_val(page, "len_slider", 100) / 100.0 if idx == 2 else 0.5
    _setup(ax, (-1.35, 1.35), (-0.95, 0.95), tr("Κεραία & άξονας θ", "Antenna & θ axis"))
    # Άξονας z (θ=0)
    ax.annotate("", xy=(0, 0.86), xytext=(0, -0.82),
                arrowprops=dict(arrowstyle="-|>", color=theme.GRID, lw=1.0, ls="--"))
    ax.text(0.08, 0.80, "z (θ=0°)", color=theme.TEXT_DIM, fontsize=7.5)
    if idx == 3:  # cos^n directional aperture/dish
        t = np.linspace(-0.55, 0.55, 40)
        ax.plot(t, -0.2 + 0.35 * t ** 2, color=theme.METAL, lw=3.5)
        ax.plot([0, 0], [-0.2, 0.15], color=theme.COPPER, lw=2)
        _feed_source(ax, 0, 0.15, 0.055)
        _wave_arcs(ax, 0, 0.15, 90, (0.30, 0.50, 0.68), span=45)
    else:
        hh = np.clip(0.25 + 0.32 * L, 0.22, 0.72) if idx != 0 else 0.22
        ax.plot([0, 0], [0.06, hh], color=theme.COPPER, lw=3.8, solid_capstyle="round")
        ax.plot([0, 0], [-0.06, -hh], color=theme.COPPER, lw=3.8, solid_capstyle="round")
        ax.plot([-0.55, -0.05], [0, 0], color=theme.METAL, lw=2.0)
        _feed_source(ax, 0, 0, 0.06)
        _wave_arcs(ax, 0, 0, 0, (0.35, 0.58, 0.80), span=70)
        _wave_arcs(ax, 0, 0, 180, (0.35, 0.58), span=60)
        ax.text(0.12, hh * 0.55, f"l={L:.2f}λ" if idx == 2 else ("l≪λ" if idx == 0 else "l=λ/2"),
                color=theme.COPPER, fontsize=7.5)


def sketch_regions(page, ax):
    _setup(ax, (-1.45, 1.45), (-0.90, 0.90), tr("Πεδιακές ζώνες γύρω από D", "Field zones around D"))
    # Ομόκεντροι δίσκοι: Reactive / Fresnel / Fraunhofer
    for r, col, lab in [(0.82, theme.ACCENT, "Fraunhofer"),
                        (0.55, theme.ACCENT2, "Fresnel"),
                        (0.28, theme.ACCENT3, "Reactive")]:
        ax.add_patch(Circle((0, 0), r, fc=col, ec=col, alpha=0.14, lw=1.2))
        ax.add_patch(Circle((0, 0), r, fc="none", ec=col, ls="--", lw=1.0))
        ax.text(r * 0.78, -r * 0.68 if r < 0.8 else 0.74, lab, color=col, fontsize=7, ha="center")
    # Κεραία μεγέθους D στο κέντρο
    ax.plot([0, 0], [-0.18, 0.18], color=theme.COPPER, lw=4.0)
    _feed_source(ax, 0, 0, 0.045)
    ax.text(-0.22, 0.0, "D", color=theme.COPPER, fontsize=8, weight="bold")


def sketch_directivity(page, ax):
    _setup(ax, (-1.45, 1.45), (-0.88, 0.88), tr("Ισοτροπική vs Κατευθυντική", "Isotropic vs Directional"))
    # Αριστερά: ισοτροπική σφαίρα
    ax.add_patch(Circle((-0.72, 0), 0.45, fc=theme.TEXT_DIM, alpha=0.12, ec=theme.TEXT_DIM, ls="--", lw=1.2))
    ax.plot(-0.72, 0, "o", color=theme.TEXT_DIM, ms=5)
    ax.text(-0.72, -0.62, "D = 1 (0 dBi)", color=theme.TEXT_DIM, fontsize=7.5, ha="center")
    # Δεξιά: δέσμη με στερεά γωνία Ω_A
    hpbw = np.clip(_safe_val(page, "hpbw1", 30) if hasattr(page, "hpbw1") else 35, 10, 85)
    ax.add_patch(Wedge((0.25, 0), 0.95, -hpbw / 2, hpbw / 2, fc=theme.ACCENT, alpha=0.28, ec=theme.ACCENT, lw=1.5))
    ax.plot([0.18, 0.28, 0.18], [0.18, 0, -0.18], color=theme.COPPER, lw=2.5)
    ax.text(0.75, -0.62, "Ω_A", color=theme.ACCENT, fontsize=8, ha="center", weight="bold")


def sketch_polarization(page, ax):
    _setup(ax, (-1.45, 1.45), (-0.88, 0.88), tr("Σταυρωμένο δίπολο & κύμα", "Crossed dipole & wave"))
    # Σταυρωμένο δίπολο (H + V) αριστερά
    x0 = -0.92
    ax.plot([x0, x0], [-0.42, 0.42], color=theme.COPPER, lw=3.2)
    ax.plot([x0 - 0.22, x0 + 0.22], [-0.15, 0.15], color=theme.ACCENT4, lw=2.8)
    _feed_source(ax, x0, 0, 0.06)
    # Διαδιδόμενο κύμα κατά +z
    z = np.linspace(-0.6, 1.25, 90)
    dphi = np.radians(_safe_val(page, "phase_slider", 90))
    ex = _safe_val(page, "ex_slider", 10) / 10.0
    ey = _safe_val(page, "ey_slider", 10) / 10.0
    m = max(ex, ey, 0.2)
    y_e = 0.42 * (ey / m) * np.sin(5.2 * (z + 0.6) + dphi)
    x_e = 0.22 * (ex / m) * np.sin(5.2 * (z + 0.6))
    ax.plot([-0.6, 1.3], [0, 0], color=theme.GRID, lw=1.0, ls="--")
    ax.plot(z, y_e, color=theme.ACCENT, lw=1.8, label="Ey")
    ax.plot(z + 0.18 * x_e, 0.45 * x_e, color=theme.ACCENT2, lw=1.5, ls="--", label="Ex")
    ax.text(0.35, 0.65, tr("Διάδοση k →", "Propagation k →"), color=theme.TEXT_DIM, fontsize=7.5, ha="center")


def sketch_plf(page, ax):
    _setup(ax, (-1.45, 1.45), (-0.88, 0.88), tr("Ευθυγράμμιση πόλωσης TX → RX", "TX → RX polarization alignment"))
    psi = _safe_val(page, "psi_slider", 30)
    # TX κάθετο δίπολο
    ax.plot([-0.92, -0.92], [-0.45, 0.45], color=theme.COPPER, lw=3.4)
    _feed_source(ax, -0.92, 0, 0.055)
    ax.text(-0.92, -0.66, "TX", color=theme.COPPER, fontsize=8, ha="center", weight="bold")
    _wave_arcs(ax, -0.82, 0, 0, (0.35, 0.58, 0.80), span=40)
    # RX δίπολο περιστραμμένο κατά ψ
    rad = np.radians(psi)
    dx, dy = 0.45 * np.sin(rad), 0.45 * np.cos(rad)
    ax.plot([0.88 - dx, 0.88 + dx], [-dy, dy], color=theme.ACCENT2, lw=3.4)
    _feed_source(ax, 0.88, 0, 0.055)
    ax.text(0.88, -0.66, f"RX (ψ={psi:.0f}°)", color=theme.ACCENT2, fontsize=8, ha="center", weight="bold")


def sketch_friis(page, ax):
    _setup(ax, (-1.5, 1.5), (-0.88, 0.88), tr("Ζεύξη Friis / Ραντάρ", "Friis link / Radar path"))
    _ground_plane(ax, -1.42, 1.42, -0.62, 0.10)
    # TX Πύργος + πιάτο
    ax.plot([-1.05, -1.05], [-0.62, 0.12], color=theme.METAL, lw=2.5)
    t = np.linspace(-0.26, 0.26, 25)
    ax.plot(-1.05 + 0.45 * t ** 2, 0.22 + t, color=theme.COPPER, lw=3.0)
    ax.text(-1.05, 0.62, "TX (Gt)", color=theme.COPPER, fontsize=7.5, ha="center", weight="bold")
    # RX Πύργος + πιάτο
    ax.plot([1.05, 1.05], [-0.62, 0.12], color=theme.METAL, lw=2.5)
    ax.plot(1.05 - 0.45 * t ** 2, 0.22 + t, color=theme.ACCENT4, lw=3.0)
    ax.text(1.05, 0.62, "RX / Target", color=theme.ACCENT4, fontsize=7.5, ha="center", weight="bold")
    # Διαδρομή R
    ax.annotate("", xy=(0.82, 0.22), xytext=(-0.82, 0.22),
                arrowprops=dict(arrowstyle="<->", color=theme.ACCENT, lw=1.6, ls="--"))
    _wave_arcs(ax, -0.82, 0.22, 0, (0.32, 0.55, 0.78), span=32)
    ax.text(0.0, 0.36, "R (FSL)", color=theme.ACCENT, fontsize=8, ha="center", weight="bold")


def sketch_dipole(page, ax):
    L = _safe_val(page, "l_slider", 50) / 100.0
    if L > 5:
        L = L / 100.0
    _setup(ax, (-1.4, 1.4), (-0.95, 0.95), tr(f"Δίπολο l = {L:.2f} λ", f"Dipole l = {L:.2f} λ"))
    hh = np.clip(0.25 + 0.34 * L, 0.22, 0.78)
    # Χάλκινοι βραχίονες διπόλου
    ax.plot([0, 0], [0.06, hh], color=theme.COPPER, lw=4.5, solid_capstyle="round")
    ax.plot([0, 0], [-0.06, -hh], color=theme.COPPER, lw=4.5, solid_capstyle="round")
    # Ομοαξονικό καλώδιο + balun
    ax.plot([-0.95, -0.08], [0, 0], color=theme.METAL, lw=3.0)
    ax.plot([-0.95, -0.08], [0, 0], color=theme.BG_BASE, lw=0.8)
    _feed_source(ax, 0, 0, 0.06)
    # Καμπύλη ρεύματος I(z) πάνω στο σύρμα
    z = np.linspace(-hh, hh, 80)
    I = np.sin(2 * np.pi * max(L, 0.05) * (0.5 - np.abs(z) / (2 * hh)))
    I = I / max(np.max(np.abs(I)), 1e-6)
    ax.plot(0.14 + 0.48 * np.abs(I), z, color=theme.ACCENT, lw=1.8)
    ax.fill_betweenx(z, 0.14, 0.14 + 0.48 * np.abs(I), color=theme.ACCENT, alpha=0.18)
    ax.text(0.55, hh * 0.7, "|I(z)|", color=theme.ACCENT, fontsize=8, weight="bold")
    # Διάσταση l
    ax.annotate("", xy=(-0.38, hh), xytext=(-0.38, -hh),
                arrowprops=dict(arrowstyle="<->", color=theme.TEXT_DIM, lw=1.0))
    ax.text(-0.56, 0.25, "l", color=theme.TEXT_DIM, fontsize=8, ha="center")


def sketch_mom_3d(page, ax):
    geom = _safe_val(page, "geom", 0)
    L = _safe_val(page, "L", 0.5)
    apex = _safe_val(page, "apex", 120.0)
    names = [tr("Ευθύ δίπολο", "Straight dipole"), "V-Dipole / Inv-V",
             tr("Μονόπολο + PEC", "Monopole + PEC"), tr("Αναδιπλωμένο", "Folded dipole"),
             tr("Κυκλικός βρόχος", "Circular loop")]
    _setup(ax, (-1.35, 1.35), (-0.95, 0.95), names[min(geom, len(names) - 1)])
    if geom == 0:
        hh = np.clip(0.25 + 0.35 * L, 0.22, 0.78)
        ax.plot([0, 0], [0.06, hh], color=theme.COPPER, lw=4.2)
        ax.plot([0, 0], [-0.06, -hh], color=theme.COPPER, lw=4.2)
        _feed_source(ax, 0, 0, 0.06)
        _wave_arcs(ax, 0, 0, 0, (0.35, 0.62), span=65)
    elif geom == 1:
        ang = np.radians(apex / 2.0)
        arm = 0.78
        ax.plot([0, arm * np.sin(ang)], [0.35, 0.35 - arm * np.cos(ang)], color=theme.COPPER, lw=3.8)
        ax.plot([0, -arm * np.sin(ang)], [0.35, 0.35 - arm * np.cos(ang)], color=theme.COPPER, lw=3.8)
        _feed_source(ax, 0, 0.35, 0.06)
        ax.text(0, 0.56, f"α = {apex:.0f}°", color=theme.ACCENT2, fontsize=8, ha="center")
    elif geom == 2:
        _ground_plane(ax, -1.1, 1.1, -0.45, 0.14)
        hh = np.clip(0.45 + 0.8 * L, 0.35, 1.1)
        ax.plot([0, 0], [-0.40, -0.45 + hh], color=theme.COPPER, lw=4.2)
        _feed_source(ax, 0, -0.43, 0.06)
        ax.text(0.45, -0.30, "PEC ground", color=theme.GROUND, fontsize=7.5)
    elif geom == 3:
        hh = 0.68; s = 0.22
        ax.plot([-s, -s, s, s, -s], [-hh, hh, hh, -hh, -hh], color=theme.COPPER, lw=3.2)
        _feed_source(ax, -s, 0, 0.06)
        ax.text(0.55, 0, "Z ≈ 4×Zd", color=theme.ACCENT, fontsize=8)
    else:
        t = np.linspace(0, 2 * np.pi, 90)
        ax.plot(0.62 * np.cos(t), 0.62 * np.sin(t), color=theme.COPPER, lw=3.5)
        _feed_source(ax, 0.62, 0, 0.06)
        ax.text(0, 0, f"C={L:.2f}λ", color=theme.ACCENT, fontsize=8, ha="center")


def sketch_image(page, ax):
    h = _safe_val(page, "h_slider", 25) / 100.0
    ori = _safe_val(page, "orient", 0)
    _setup(ax, (-1.4, 1.4), (-0.95, 0.95), tr(f"Είδωλο (h = {h:.2f} λ)", f"Image theory (h = {h:.2f} λ)"))
    _ground_plane(ax, -1.25, 1.25, 0.0, 0.12)
    y = np.clip(0.18 + 0.42 * h, 0.18, 0.72)
    if ori == 0:  # Οριζόντιο δίπολο (αντίστροφο είδωλο −I)
        ax.plot([-0.38, 0.38], [y, y], color=theme.COPPER, lw=4.0)
        ax.plot([-0.38, 0.38], [-y, -y], color=theme.ACCENT4, lw=3.0, ls="--", alpha=0.8)
        ax.text(0.62, y, "+I", color=theme.COPPER, fontsize=8, weight="bold")
        ax.text(0.62, -y, "−I (image)", color=theme.ACCENT4, fontsize=8)
    else:  # Κατακόρυφο δίπολο (ίδιο είδωλο +I)
        ax.plot([0, 0], [y - 0.16, y + 0.16], color=theme.COPPER, lw=4.0)
        ax.plot([0, 0], [-y - 0.16, -y + 0.16], color=theme.ACCENT4, lw=3.0, ls="--", alpha=0.8)
        ax.text(0.35, y, "+I", color=theme.COPPER, fontsize=8, weight="bold")
        ax.text(0.35, -y, "+I (image)", color=theme.ACCENT4, fontsize=8)
    _feed_source(ax, 0, y, 0.05)


def sketch_loop(page, ax):
    turns = int(_safe_val(page, "turns", 1))
    mu = float(_safe_val(page, "mu", 1.0))
    _setup(ax, (-1.35, 1.35), (-0.90, 0.90), tr(f"Βρόχος (N={turns} σπ.)", f"Loop (N={turns} turns)"))
    t = np.linspace(0, 2 * np.pi, 90)
    # Αν έχει φερρίτη, σχεδίασε ράβδο φερρίτη
    if mu > 1.5:
        ax.add_patch(Rectangle((-0.24, -0.68), 0.48, 1.36, fc=theme.GROUND, ec=theme.TEXT_DIM, alpha=0.55))
        ax.text(0, 0.72, f"Ferrite μ={mu:.0f}", color=theme.TEXT_DIM, fontsize=7, ha="center")
    n_draw = min(turns, 6)
    for k in range(n_draw):
        r = 0.56 - 0.045 * k
        ax.plot(r * np.cos(t), r * np.sin(t), color=theme.COPPER, lw=2.4)
    ax.plot([0.56, 0.95], [0.06, 0.06], color=theme.METAL, lw=1.8)
    ax.plot([0.56, 0.95], [-0.06, -0.06], color=theme.METAL, lw=1.8)
    _feed_source(ax, 0.95, 0, 0.06)


def sketch_linear_array(page, ax, weights=None, failed=None, title=None):
    N = int(_safe_val(page, "n_slider", _safe_val(page, "N", 8)))
    d = float(_safe_val(page, "d_slider", _safe_val(page, "d", 0.5)))
    if d > 5:
        d /= 100.0
    scan = float(_safe_val(page, "scan", _safe_val(page, "beta_slider", 0.0)))
    # Για Chapter6Array όπου beta_slider είναι φάση σε μοίρες
    if hasattr(page, "beta_slider") and not hasattr(page, "scan"):
        sin_th = np.clip(-scan / max(360.0 * d, 1.0), -0.95, 0.95)
        beam_deg = np.degrees(np.arcsin(sin_th))
    else:
        beam_deg = scan
    ttl = title or tr(f"Γραμμική διάταξη (N={N}, d={d:.2f}λ)", f"Linear array (N={N}, d={d:.2f}λ)")
    _setup(ax, (-1.45, 1.45), (-0.90, 0.90), ttl)
    n_show = min(N, 12)
    xs = np.linspace(-1.05, 1.05, n_show) if n_show > 1 else np.array([0.0])
    # Δίκτυο τροφοδοσίας (feed bus)
    ax.plot([xs[0], xs[-1]], [-0.45, -0.45], color=theme.METAL, lw=2.0)
    failed_set = set(failed or [])
    for k, x in enumerate(xs):
        w_rel = 1.0 if weights is None else float(weights[min(k, len(weights) - 1)])
        is_dead = k in failed_set
        col = theme.DANGER if is_dead else theme.COPPER
        h = 0.16 + 0.24 * np.clip(w_rel, 0.15, 1.0)
        ax.plot([x, x], [-0.45, -0.15], color=theme.METAL, lw=1.2)
        ax.add_patch(Rectangle((x - 0.045, -0.20), 0.09, 0.08, fc=theme.BG_PANEL, ec=col, lw=1.1))
        ax.plot([x, x], [-0.12, -0.12 + h], color=col, lw=3.0)
        if is_dead:
            ax.plot(x, -0.12 + h + 0.08, "x", color=theme.DANGER, ms=6, mew=2)
    # Βέλος κύριας δέσμης (από broadside = +90°)
    _beam_arrow(ax, 0.0, 0.18, 90.0 - np.clip(beam_deg, -75, 75), 0.65, theme.ACCENT)
    _wave_arcs(ax, 0.0, 0.18, 90.0 - np.clip(beam_deg, -75, 75), (0.35, 0.55), span=38)


def sketch_planar_array(page, ax):
    M = int(_safe_val(page, "m_slider", _safe_val(page, "M", 4)))
    N = int(_safe_val(page, "n_slider", _safe_val(page, "N", 4)))
    lat = _safe_val(page, "lat", 0)
    _setup(ax, (-1.45, 1.45), (-0.95, 0.95), tr(f"Επίπεδη {M}×{N}", f"Planar {M}×{N} array"))
    # Ισομετρική πλάκα γείωσης
    poly = [(-1.15, -0.25), (0.0, -0.78), (1.15, -0.25), (0.0, 0.28)]
    ax.add_patch(Polygon(poly, closed=True, fc=theme.SUBSTRATE, ec=theme.GRID, alpha=0.35, lw=1.2))
    m_s, n_s = min(M, 7), min(N, 7)
    us = np.linspace(-0.75, 0.75, m_s) if m_s > 1 else [0.0]
    vs = np.linspace(-0.75, 0.75, n_s) if n_s > 1 else [0.0]
    for j, v in enumerate(vs):
        shift = (0.12 if (lat == 1 and j % 2 == 1) else 0.0)
        for u in us:
            uu = u + shift
            px = 0.62 * (uu - v)
            py = -0.25 + 0.30 * (uu + v)
            ax.add_patch(Rectangle((px - 0.055, py - 0.03), 0.11, 0.06, fc=theme.COPPER, ec=theme.TEXT, lw=0.5))
    _beam_arrow(ax, 0.0, -0.18, 82, 0.95, theme.ACCENT, "Beam")


def sketch_coupling(page, ax):
    N = int(_safe_val(page, "N", 5))
    d = float(_safe_val(page, "d", 0.5))
    _setup(ax, (-1.4, 1.4), (-0.90, 0.90), tr(f"Αμοιβαία σύζευξη (d={d:.2f}λ)", f"Mutual coupling (d={d:.2f}λ)"))
    n_s = min(N, 7)
    xs = np.linspace(-0.95, 0.95, n_s) if n_s > 1 else [0.0]
    for x in xs:
        ax.plot([x, x], [-0.42, 0.42], color=theme.COPPER, lw=3.4)
        _feed_source(ax, x, 0, 0.045)
    # Τόξα σύζευξης Z12 μεταξύ γειτόνων
    for k in range(len(xs) - 1):
        xm = 0.5 * (xs[k] + xs[k + 1])
        w = xs[k + 1] - xs[k]
        ax.add_patch(Arc((xm, 0.42), w * 0.9, 0.32, theta1=0, theta2=180, color=theme.ACCENT3, lw=1.4, ls="--"))
    ax.text(0, 0.68, "Z₁₂, Z₁₃ …", color=theme.ACCENT3, fontsize=8, ha="center", weight="bold")


def sketch_smith(page, ax):
    nidx = _safe_val(page, "net", 0)
    _setup(ax, (-1.5, 1.5), (-0.85, 0.85), tr("Κύκλωμα προσαρμογής", "Matching circuit"))
    # Θύρα Z0 αριστερά & Φορτίο ZL δεξιά
    ax.plot([-1.32, -0.82], [0.22, 0.22], color=theme.METAL, lw=2.0)
    ax.plot([-1.32, 1.05], [-0.38, -0.38], color=theme.GROUND, lw=2.0)
    ax.text(-1.25, 0.36, "Z₀", color=theme.ACCENT, fontsize=8, weight="bold")
    # Κουτί φορτίου ZL
    ax.add_patch(Rectangle((0.88, -0.38), 0.36, 0.60, fc=theme.BG_PANEL, ec=theme.ACCENT3, lw=1.8))
    ax.text(1.06, -0.08, "Z_L", color=theme.ACCENT3, fontsize=8.5, ha="center", va="center", weight="bold")

    if nidx in (0, 1):  # L-network
        _inductor(ax, -0.78, 0.22, 0.08, 0.22, color=theme.ACCENT2)
        ax.plot([0.08, 0.88], [0.22, 0.22], color=theme.METAL, lw=2.0)
        _capacitor(ax, 0.32, 0.22, 0.32, -0.38, color=theme.ACCENT4)
        ax.text(0.0, 0.50, "L-network (jX / jB)", color=theme.TEXT_DIM, fontsize=7.5, ha="center")
    elif nidx in (2, 3, 4, 5):  # Single stub
        ax.plot([-0.82, 0.88], [0.22, 0.22], color=theme.ACCENT2, lw=3.0)
        ax.plot([-0.15, -0.15], [0.22, -0.26], color=theme.ACCENT4, lw=3.0)
        if nidx in (2, 3):  # short
            ax.plot([-0.26, -0.04], [-0.26, -0.26], color=theme.GROUND, lw=2.4)
        ax.text(0.35, 0.36, "d", color=theme.ACCENT2, fontsize=8, ha="center")
        ax.text(-0.32, -0.08, "l", color=theme.ACCENT4, fontsize=8, ha="center")
    elif nidx in (6, 7):  # Double stub
        ax.plot([-0.82, 0.88], [0.22, 0.22], color=theme.ACCENT2, lw=3.0)
        for sx in (-0.42, 0.32):
            ax.plot([sx, sx], [0.22, -0.26], color=theme.ACCENT4, lw=3.0)
            ax.plot([sx - 0.1, sx + 0.1], [-0.26, -0.26], color=theme.GROUND, lw=2.0)
        ax.text(-0.05, 0.40, "sep (λ/8)", color=theme.ACCENT2, fontsize=7.5, ha="center")
    else:  # Quarter-wave / multi-section
        ax.add_patch(Rectangle((-0.68, 0.12), 0.46, 0.20, fc=theme.ACCENT2, ec=theme.TEXT, alpha=0.8))
        ax.add_patch(Rectangle((-0.20, 0.15), 0.46, 0.14, fc=theme.ACCENT4, ec=theme.TEXT, alpha=0.8))
        ax.plot([0.26, 0.88], [0.22, 0.22], color=theme.METAL, lw=2.2)
        ax.text(-0.18, 0.48, "λ/4 transformer(s)", color=theme.ACCENT2, fontsize=7.5, ha="center")


def sketch_yagi(page, ax):
    nd = int(_safe_val(page, "nd", 1))
    _setup(ax, (-1.45, 1.45), (-0.88, 0.88), tr(f"Yagi–Uda ({nd + 2} στοιχεία)", f"Yagi–Uda ({nd + 2} el.)"))
    n_tot = min(nd, 8) + 2
    xs = np.linspace(-1.05, 0.85, n_tot)
    # Boom
    ax.plot([xs[0] - 0.08, xs[-1] + 0.12], [0, 0], color=theme.METAL, lw=3.2)
    for k, x in enumerate(xs):
        if k == 0:
            col, h = theme.ACCENT3, 0.66
        elif k == 1:
            col, h = theme.ACCENT2, 0.60
            _feed_source(ax, x, 0, 0.055)
        else:
            col, h = theme.COPPER, max(0.38, 0.54 - 0.015 * k)
        ax.plot([x, x], [-h, h], color=col, lw=3.0)
    _beam_arrow(ax, xs[-1] + 0.16, 0, 0, 0.36, theme.ACCENT)


def sketch_lpda(page, ax):
    _setup(ax, (-1.45, 1.45), (-0.88, 0.88), "LPDA (Carrel)")
    xs = np.linspace(-1.1, 0.8, 9)
    ax.plot([-1.15, 0.92], [0.05, 0.05], color=theme.METAL, lw=2.0)
    ax.plot([-1.15, 0.92], [-0.05, -0.05], color=theme.METAL, lw=2.0)
    for k, x in enumerate(xs):
        h = 0.72 * (0.86 ** k)
        ax.plot([x, x], [-h, h], color=theme.COPPER, lw=2.6)
    _feed_source(ax, 0.92, 0, 0.06)
    _beam_arrow(ax, 0.98, 0, 0, 0.35, theme.ACCENT)


def sketch_helix(page, ax):
    N = int(_safe_val(page, "N", 8))
    C = float(_safe_val(page, "C", 1.0))
    _setup(ax, (-1.45, 1.45), (-0.90, 0.90), tr(f"Ελικοειδής (N={N}, C={C:.2f}λ)", f"Helix (N={N}, C={C:.2f}λ)"))
    # Κύπελλο γείωσης αριστερά
    ax.add_patch(Rectangle((-1.15, -0.58), 0.12, 1.16, fc=theme.GROUND, ec=theme.TEXT_DIM, lw=1.2))
    _feed_source(ax, -1.03, -0.25, 0.05)
    # Προβολή 3D έλικας (πίσω σπείρες πιο αχνές, μπροστά πιο φωτεινές)
    n_draw = min(N, 10)
    t = np.linspace(0, n_draw * 2 * np.pi, 320)
    R = np.clip(0.22 + 0.18 * C, 0.16, 0.48)
    x = -0.98 + (1.72 / (n_draw * 2 * np.pi)) * t
    y = R * np.sin(t)
    z_depth = np.cos(t)
    # Διαχωρισμός πίσω/μπροστά για 3D αίσθηση
    ax.plot(x, y, color=theme.COPPER, lw=1.6, alpha=0.45)
    yf = np.where(z_depth >= 0, y, np.nan)
    ax.plot(x, yf, color=theme.COPPER, lw=2.8)
    _beam_arrow(ax, 0.80, 0, 0, 0.45, theme.ACCENT, "CP")


def sketch_aperture(page, ax):
    _setup(ax, (-1.4, 1.4), (-0.90, 0.90), tr("Άνοιγμα κυματοδηγού", "Waveguide aperture"))
    # Μεταλλικό επίπεδο γείωσης με ορθογώνιο/κυκλικό άνοιγμα σε 3D προοπτική
    ax.add_patch(Rectangle((-0.95, -0.68), 1.90, 1.36, fc=theme.GROUND, ec=theme.TEXT_DIM, alpha=0.35, lw=1.2))
    ax.add_patch(Rectangle((-0.55, -0.32), 1.10, 0.64, fc=theme.BG_BASE, ec=theme.COPPER, lw=2.6))
    # Βέλη ηλεκτρικού πεδίου TE10 μέσα στο άνοιγμα
    for x in (-0.32, 0.0, 0.32):
        amp = 0.24 * np.cos(np.pi * x / 1.1)
        ax.annotate("", xy=(x, amp), xytext=(x, -amp),
                    arrowprops=dict(arrowstyle="-|>", color=theme.ACCENT, lw=1.8))
    ax.text(0, -0.50, "a × b (TE₁₀)", color=theme.COPPER, fontsize=8, ha="center", weight="bold")


def sketch_slot(page, ax):
    _setup(ax, (-1.45, 1.45), (-0.88, 0.88), tr("Δυϊκότητα Babinet: Δίπολο ↔ Σχισμή", "Babinet duality: Dipole ↔ Slot"))
    # Αριστερά: Δίπολο
    ax.plot([-0.82, -0.82], [-0.48, 0.48], color=theme.COPPER, lw=4.5)
    _feed_source(ax, -0.82, 0, 0.05)
    ax.text(-0.82, -0.68, "Z_d", color=theme.COPPER, fontsize=8, ha="center", weight="bold")
    ax.text(0.0, 0.0, "↔", color=theme.ACCENT, fontsize=14, ha="center", va="center", weight="bold")
    # Δεξιά: Μεταλλικό φύλλο με σχισμή
    ax.add_patch(Rectangle((0.32, -0.58), 0.96, 1.16, fc=theme.METAL, ec=theme.TEXT_DIM, alpha=0.55, lw=1.4))
    ax.add_patch(Rectangle((0.75, -0.44), 0.10, 0.88, fc=theme.BG_BASE, ec=theme.ACCENT2, lw=1.6))
    _feed_source(ax, 0.80, 0, 0.045)
    ax.text(0.80, -0.72, "Z_s = η²/(4Z_d)", color=theme.ACCENT2, fontsize=7.5, ha="center", weight="bold")


def sketch_horn(page, ax):
    _setup(ax, (-1.45, 1.45), (-0.90, 0.90), tr("Πυραμιδική χοάνη (3D όψη)", "Pyramidal horn (3D view)"))
    # Κυματοδηγός εισόδου → κωνικό σώμα → άνοιγμα a1×b1
    wg = [(-1.25, -0.18), (-0.75, -0.18), (-0.75, 0.18), (-1.25, 0.18)]
    body = [(-0.75, -0.18), (0.55, -0.62), (0.55, 0.62), (-0.75, 0.18)]
    mouth = [(0.55, -0.62), (0.85, -0.46), (0.85, 0.74), (0.55, 0.62)]
    ax.add_patch(Polygon(wg, closed=True, fc=theme.METAL, ec=theme.COPPER, alpha=0.6, lw=1.6))
    ax.add_patch(Polygon(body, closed=True, fc=theme.COPPER, ec=theme.TEXT, alpha=0.45, lw=1.6))
    ax.add_patch(Polygon(mouth, closed=True, fc=theme.BG_BASE, ec=theme.COPPER, lw=2.2))
    _wave_arcs(ax, 0.72, 0.08, 0, (0.28, 0.48), span=55)
    ax.text(-1.0, -0.38, "a×b", color=theme.TEXT_DIM, fontsize=7.5, ha="center")
    ax.text(0.70, -0.74, "a₁×b₁", color=theme.COPPER, fontsize=8, ha="center", weight="bold")


def sketch_patch_3d(page, ax):
    _setup(ax, (-1.45, 1.45), (-0.92, 0.92), tr("Microstrip Patch (3D PCB)", "Microstrip Patch (3D PCB)"))
    # Πλακέτα PCB (διηλεκτρικό + κάτω χαλκός γείωσης) σε ισομετρική όψη
    top = [(-1.15, -0.05), (0.05, -0.58), (1.15, -0.05), (-0.05, 0.48)]
    front_l = [(-1.15, -0.05), (0.05, -0.58), (0.05, -0.74), (-1.15, -0.21)]
    front_r = [(0.05, -0.58), (1.15, -0.05), (1.15, -0.21), (0.05, -0.74)]
    ax.add_patch(Polygon(front_l, closed=True, fc=theme.SUBSTRATE, ec=theme.GRID, alpha=0.85, lw=1.0))
    ax.add_patch(Polygon(front_r, closed=True, fc=theme.SUBSTRATE, ec=theme.GRID, alpha=0.65, lw=1.0))
    ax.add_patch(Polygon(top, closed=True, fc=theme.SUBSTRATE, ec=theme.GRID, alpha=0.45, lw=1.2))
    # Χάλκινο patch πάνω στο υπόστρωμα
    patch = [(-0.56, -0.02), (0.02, -0.28), (0.58, -0.02), (0.0, 0.24)]
    ax.add_patch(Polygon(patch, closed=True, fc=theme.COPPER, ec=theme.ACCENT2, alpha=0.92, lw=1.5))
    # Γραμμή τροφοδοσίας microstrip 50 Ω
    feed = [(-0.08, -0.23), (0.05, -0.29), (-0.42, -0.50), (-0.54, -0.44)]
    ax.add_patch(Polygon(feed, closed=True, fc=theme.COPPER, ec=theme.ACCENT2, alpha=0.92, lw=1.0))
    # Τόξα κροσσών (fringing E-fields) & δέσμη broadside
    _beam_arrow(ax, 0.0, 0.06, 90, 0.72, theme.ACCENT, "Broadside")
    ax.text(-0.92, -0.62, "εr, h", color=theme.TEXT_DIM, fontsize=7.5)


def sketch_circular_patch(page, ax):
    _setup(ax, (-1.45, 1.45), (-0.92, 0.92), tr("Κυκλικό Patch (3D PCB)", "Circular Patch (3D PCB)"))
    top = [(-1.10, -0.08), (0.0, -0.58), (1.10, -0.08), (0.0, 0.42)]
    ax.add_patch(Polygon(top, closed=True, fc=theme.SUBSTRATE, ec=theme.GRID, alpha=0.45, lw=1.2))
    t = np.linspace(0, 2 * np.pi, 80)
    ax.fill(0.55 * np.cos(t), -0.08 + 0.28 * np.sin(t), fc=theme.COPPER, ec=theme.ACCENT2, alpha=0.9, lw=1.6)
    _feed_source(ax, 0.20, -0.14, 0.045)
    _beam_arrow(ax, 0.0, -0.02, 90, 0.75, theme.ACCENT, "TM₁₁₀")


def sketch_reflector(page, ax):
    fd = float(_safe_val(page, "fd", 0.4))
    _setup(ax, (-1.4, 1.4), (-0.92, 0.92), tr(f"Παραβολικός (f/D = {fd:.2f})", f"Parabolic dish (f/D = {fd:.2f})"))
    D = 1.45
    f = np.clip(fd * D, 0.28, 1.1)
    y = np.linspace(-D / 2, D / 2, 70)
    x = -0.95 + (y ** 2) / (4 * f)
    ax.plot(x, y, color=theme.METAL, lw=4.0)
    fx = -0.95 + f
    # Ακτίνες από την εστία → ανάκλαση σε παράλληλη δέσμη
    for yy in (-0.52, -0.25, 0.25, 0.52):
        xx = -0.95 + (yy ** 2) / (4 * f)
        ax.plot([fx, xx, 1.2], [0, yy, yy], color=theme.ACCENT, lw=1.0, alpha=0.75)
    _feed_source(ax, fx, 0, 0.065)
    ax.text(fx, -0.22, "Feed (F)", color=theme.ACCENT3, fontsize=7.5, ha="center")


def sketch_squint(page, ax):
    _setup(ax, (-1.45, 1.45), (-0.90, 0.90), tr("Phase Shifter vs True-Time Delay", "Phase Shifter vs True-Time Delay"))
    xs = np.linspace(-0.95, 0.95, 6)
    ax.plot([-1.0, 1.0], [-0.45, -0.45], color=theme.METAL, lw=2.0)
    for k, x in enumerate(xs):
        ax.plot([x, x], [-0.45, -0.12], color=theme.ACCENT2, lw=1.5)
        ax.plot([x, x], [-0.12, 0.08], color=theme.COPPER, lw=3.0)
    # Διασπορά συχνοτήτων (beam squint)
    scan = float(_safe_val(page, "scan", 45.0))
    base = 90 - scan
    _beam_arrow(ax, 0, 0.10, base - 10, 0.68, theme.ACCENT3, "f_hi")
    _beam_arrow(ax, 0, 0.10, base, 0.72, theme.ACCENT, "f₀")
    _beam_arrow(ax, 0, 0.10, base + 12, 0.68, theme.ACCENT4, "f_lo")


def sketch_smart_mimo(page, ax):
    _setup(ax, (-1.45, 1.45), (-0.90, 0.90), tr("Έξυπνη διάταξη: Σήμα + Μηδενισμοί", "Smart array: Signal + Nulls"))
    xs = np.linspace(-0.85, 0.85, 6)
    for x in xs:
        ax.plot([x, x], [-0.62, -0.35], color=theme.COPPER, lw=3.2)
    ax.plot([-0.92, 0.92], [-0.62, -0.62], color=theme.METAL, lw=2.0)
    th_s = float(_safe_val(page, "th_sig", 15.0))
    th_i = float(_safe_val(page, "th_int1", -35.0))
    _beam_arrow(ax, 0, -0.32, 90 - th_s, 0.92, theme.GOOD, "SOI ✓")
    # Παρεμβολέας με κόκκινο X
    rad = np.radians(90 - th_i)
    ax.annotate("", xy=(0.15 * np.cos(rad), -0.32 + 0.15 * np.sin(rad)),
                xytext=(0.95 * np.cos(rad), -0.32 + 0.95 * np.sin(rad)),
                arrowprops=dict(arrowstyle="-|>", color=theme.DANGER, lw=1.8, ls="--"))
    ax.text(0.95 * np.cos(rad), -0.32 + 0.95 * np.sin(rad) + 0.08, "INT ✗",
            color=theme.DANGER, fontsize=7.5, ha="center", weight="bold")


def sketch_measurement(page, ax):
    _setup(ax, (-1.45, 1.45), (-0.88, 0.88), tr("Πάγκος VNA & Κεραία (DUT)", "VNA Bench & Antenna (DUT)"))
    # Κουτί VNA αριστερά
    ax.add_patch(Rectangle((-1.28, -0.38), 0.72, 0.74, fc=theme.BG_PANEL, ec=theme.ACCENT4, lw=1.8))
    ax.add_patch(Rectangle((-1.20, -0.05), 0.56, 0.32, fc=theme.BG_BASE, ec=theme.GRID, lw=1.0))
    t = np.linspace(-1.16, -0.68, 30)
    ax.plot(t, 0.15 - 0.16 * np.exp(-((t + 0.92) / 0.07) ** 2), color=theme.ACCENT, lw=1.5)
    ax.text(-0.92, -0.24, "VNA", color=theme.ACCENT4, fontsize=8, ha="center", weight="bold")
    # Ομοαξονικό καλώδιο (καθυστέρηση τ)
    cx = np.linspace(-0.56, 0.52, 40)
    cy = -0.10 - 0.16 * np.sin(np.pi * (cx + 0.56) / 1.08)
    ax.plot(cx, cy, color=theme.METAL, lw=2.4)
    ax.text(0.0, -0.44, "Coax (τ)", color=theme.TEXT_DIM, fontsize=7.5, ha="center")
    # DUT (Patch / Dipole)
    ax.add_patch(Rectangle((0.52, -0.28), 0.58, 0.56, fc=theme.SUBSTRATE, ec=theme.COPPER, lw=2.0, alpha=0.8))
    ax.add_patch(Rectangle((0.64, -0.16), 0.34, 0.32, fc=theme.COPPER, ec=theme.ACCENT2, lw=1.2))
    _wave_arcs(ax, 1.12, 0, 0, (0.16, 0.28), span=65)
    ax.text(0.81, 0.42, "DUT", color=theme.COPPER, fontsize=8, ha="center", weight="bold")


# Μητρώο αντιστοίχισης κλάσης σελίδας → συνάρτησης σκαριφήματος
REGISTRY = {
    "Chapter1Radiation": sketch_radiation,
    "Chapter2Pattern": sketch_pattern,
    "Chapter2Regions": sketch_regions,
    "Chapter2Directivity": sketch_directivity,
    "Chapter2Polarization": sketch_polarization,
    "Chapter2PLF": sketch_plf,
    "Chapter2Friis": sketch_friis,
    "Chapter4Dipole": sketch_dipole,
    "MoMDipole": sketch_mom_3d,
    "Chapter4Image": sketch_image,
    "LoopAntenna": sketch_loop,
    "Chapter6Array": sketch_linear_array,
    "Chapter6Synthesis": lambda p, ax: sketch_linear_array(p, ax, title=tr("Σύνθεση πλατών (taper)", "Tapered array")),
    "TaylorWoodward": lambda p, ax: sketch_linear_array(p, ax, title="Taylor / Woodward–Lawson"),
    "Chapter6PatternMult": lambda p, ax: sketch_linear_array(p, ax, title=tr("Πολλαπλασιασμός διαγραμμάτων", "Pattern multiplication")),
    "Chapter6Planar": sketch_planar_array,
    "UVSpace": sketch_planar_array,
    "ArrayImpairments": lambda p, ax: sketch_linear_array(p, ax, failed=[1, 4], title=tr("Κβάντιση φάσης & βλάβες", "Phase quant. & failures")),
    "SchelkunoffSynthesis": lambda p, ax: sketch_linear_array(p, ax, title=tr("Διάταξη Schelkunoff", "Schelkunoff array")),
    "BeamSquintPage": sketch_squint,
    "MutualCoupling": sketch_coupling,
    "SmithMatching": sketch_smith,
    "YagiUda": sketch_yagi,
    "LogPeriodic": sketch_lpda,
    "HelicalAntenna": sketch_helix,
    "ApertureAntenna": sketch_aperture,
    "SlotBabinet": sketch_slot,
    "HornDesigner": sketch_horn,
    "Chapter14Patch": sketch_patch_3d,
    "Chapter14Circular": sketch_circular_patch,
    "ReflectorAntenna": sketch_reflector,
    "SmartMIMO": sketch_smart_mimo,
    "MeasurementCompare": sketch_measurement,
}


def has_sketch(cls_name):
    return cls_name in REGISTRY


def draw_for_page(page, ax):
    fn = REGISTRY.get(type(page).__name__)
    if fn is not None:
        fn(page, ax)
