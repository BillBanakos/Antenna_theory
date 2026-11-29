"""
Διδασκαλία — Καθοδηγούμενα εργαστήρια σχεδίασης: στόχος, ελεύθερος σχεδιασμός,
αυτόματος έλεγχος προδιαγραφών, σταδιακές υποδείξεις, καταγραφή προόδου.
Όλοι οι έλεγχοι γίνονται με τους ίδιους επιλυτές (formulas / MoM / matching).
"""

import numpy as np
from PySide6.QtWidgets import QWidget, QFormLayout, QLabel
from PySide6.QtCore import QSettings

from ..core.mpl_canvas import (MplCanvas, ModulePage, StyledNavToolbar, combo, button, fslider, ispin, Debounce)
from ..core import theme, mom
from ..core import formulas as F
from ..core import arrays as AR
from ..core import matching as M
from ..core.i18n import tr

C0 = F.C0


# ============================================================================
#  Ορισμοί εργαστηρίων
# ============================================================================

def _lab_array():
    def evaluate(p, fig):
        N, d, s, scan = int(p["N"]), p["d"], p["sll"], p["scan"]
        w = (np.ones(N) if s <= 13.5 else AR.taylor_coeffs(N, s, 5)) * AR.steering(N, d, 90 - scan)
        th = np.linspace(0, np.pi, 8001)
        AF = np.abs(AR.array_factor(th, w, AR.positions(N, d))); AF /= AF.max()
        ang = 90 - np.degrees(th)
        peak = ang[np.argmax(AF)]
        sll = F.sidelobe_level_db(th, AF)
        D = AR.directivity_from_af(th, AF)
        gl = any((AF[i] > 0.7) and abs(ang[i] - peak) > 10 for i in range(1, len(AF) - 1)
                 if AF[i] >= AF[i - 1] and AF[i] >= AF[i + 1])
        ax = fig.add_subplot(111)
        ax.plot(ang, 20 * np.log10(np.maximum(AF, 1e-5)), color=theme.ACCENT, lw=2)
        ax.axhline(-25, color=theme.ACCENT2, ls="--", lw=1); ax.axvline(30, color=theme.ACCENT3, ls=":", lw=1)
        ax.set_ylim(-60, 2); ax.set_xlim(-90, 90); ax.set_xlabel(tr("γωνία από broadside (°)", "angle from broadside (°)"))
        ax.set_ylabel("dB"); ax.grid(color=theme.GRID, alpha=0.3)
        checks = [(tr("SLL ≤ −25 dB", "SLL ≤ −25 dB") + f"  ({sll:.1f})", sll <= -25),
                  (tr("Δέσμη στις 30° ±1°", "Beam at 30° ±1°") + f"  ({peak:.1f}°)", abs(peak - 30) <= 1),
                  (tr("Χωρίς grating lobes", "No grating lobes"), not gl),
                  ("D₀ ≥ 15 dBi" + f"  ({10*np.log10(D):.2f})", 10 * np.log10(D) >= 15)]
        return checks
    return dict(
        title=tr("1 · Στοιχειοκεραία σάρωσης", "1 · Scanning array"),
        goal=tr("Σχεδίασε γραμμική στοιχειοκεραία με δέσμη στις 30° από broadside, SLL ≤ −25 dB, "
                "χωρίς grating lobes και D₀ ≥ 15 dBi — με όσο το δυνατόν λιγότερα στοιχεία.",
                "Design a linear array with its beam at 30° from broadside, SLL ≤ −25 dB, no grating "
                "lobes and D₀ ≥ 15 dBi — with as few elements as possible."),
        hints=[tr("Η ομοιόμορφη δίνει πάντα −13.5 dB: χρειάζεσαι taper (Taylor).", "Uniform always gives −13.5 dB: you need a taper (Taylor)."),
               tr("Χωρίς grating lobes στις 30°: d < λ/(1+sin30°) = 0.667λ.", "No grating lobes at 30°: d < λ/(1+sin30°) = 0.667λ."),
               tr("D₀ ≈ 2Nd/λ·η_taper — αύξησε N·d.", "D₀ ≈ 2Nd/λ·η_taper — increase N·d.")],
        params=[("N", tr("Στοιχεία N", "Elements N"), 4, 48, 12, 0, ""),
                ("d", tr("Απόσταση d", "Spacing d"), 0.2, 1.0, 0.5, 2, " λ"),
                ("sll", tr("Σχεδίαση Taylor (13.5 = ομοιόμορφη)", "Taylor design (13.5 = uniform)"), 13.5, 45, 13.5, 1, " dB"),
                ("scan", tr("Σάρωση", "Scan"), 0, 60, 0, 1, "°")],
        evaluate=evaluate)


def _lab_patch():
    f0, er, h = 2.45e9, 4.4, 1.6e-3

    def evaluate(p, fig):
        W, L, y0 = p["W"] / 1e3, p["L"] / 1e3, p["y0"] / 1e3
        ere = F.eps_reff(er, W, h)
        dL = F.delta_L(ere, W, h)
        fr = C0 / (2 * (L + 2 * dL) * np.sqrt(ere))
        lam = C0 / f0
        G1 = F.slot_conductance(W, lam); G12 = F.slot_mutual_conductance(W, L, lam)
        R0 = 1 / (2 * (G1 + G12))
        Rin = R0 * np.cos(np.pi * y0 / L) ** 2
        Wopt = C0 / (2 * f0) * np.sqrt(2 / (er + 1))
        ax = fig.add_subplot(121)
        ax.add_patch(__import__("matplotlib").patches.Rectangle((-W / 2 * 1e3, 0), W * 1e3, L * 1e3,
                                                                   color=theme.ACCENT2, alpha=0.5))
        ax.add_patch(__import__("matplotlib").patches.Rectangle((-1.5, -8), 3, 8 + y0 * 1e3, color=theme.ACCENT))
        ax.set_aspect("equal"); ax.set_xlim(-40, 40); ax.set_ylim(-10, 45)
        ax.set_title(tr("Κάτοψη (mm)", "Top view (mm)"), color=theme.TEXT, fontsize=10)
        ax.grid(color=theme.GRID, alpha=0.25)
        ax2 = fig.add_subplot(122)
        yy = np.linspace(0, L / 2, 200)
        ax2.plot(yy * 1e3, R0 * np.cos(np.pi * yy / L) ** 2, color=theme.ACCENT, lw=2)
        ax2.axhline(50, color=theme.ACCENT2, ls="--"); ax2.scatter([y0 * 1e3], [Rin], color=theme.ACCENT3, zorder=5)
        ax2.set_xlabel("y₀ (mm)"); ax2.set_ylabel("Rin (Ω)"); ax2.grid(color=theme.GRID, alpha=0.3)
        return [(f"f_r = 2.45 GHz ±1%  ({fr/1e9:.3f} GHz)", abs(fr / f0 - 1) < 0.01),
                (f"Rin = 50 ± 5 Ω  ({Rin:.1f} Ω)", abs(Rin - 50) <= 5),
                (tr("W κοντά στο βέλτιστο (±20%)", "W near optimum (±20%)") + f"  ({W*1e3:.1f} mm)",
                 0.8 < W / Wopt < 1.2)]
    return dict(
        title=tr("2 · Patch 2.45 GHz σε FR-4", "2 · 2.45 GHz patch on FR-4"),
        goal=tr("Ορθογώνιο patch σε FR-4 (εr = 4.4, h = 1.6 mm) για 2.45 GHz, με inset feed 50 Ω.",
                "Rectangular patch on FR-4 (εr = 4.4, h = 1.6 mm) for 2.45 GHz, with a 50 Ω inset feed."),
        hints=[tr("W = (c/2f)·√(2/(εr+1)) ≈ 37 mm.", "W = (c/2f)·√(2/(εr+1)) ≈ 37 mm."),
               tr("L = c/(2f√εreff) − 2ΔL — λ/2 μέσα στο υπόστρωμα, λίγο κοντύτερο λόγω κροσσών.",
                  "L = c/(2f√εreff) − 2ΔL — λ/2 in the substrate, slightly shorter due to fringing."),
               tr("Rin(y₀) = Rin(0)cos²(πy₀/L): για 50 Ω η εσοχή είναι ~⅓ του L.",
                  "Rin(y₀) = Rin(0)cos²(πy₀/L): for 50 Ω the inset is ~⅓ of L.")],
        params=[("W", "W", 20, 60, 30, 1, " mm"), ("L", "L", 20, 40, 30, 2, " mm"), ("y0", tr("Εσοχή y₀", "Inset y₀"), 0, 15, 0, 2, " mm")],
        evaluate=evaluate)


def _lab_dipole():
    def evaluate(p, fig):
        L = p["L"]
        r = mom.solve_dipole(L, 0.001, 30)
        Z = r.Zin
        ax = fig.add_subplot(111)
        Ls = np.linspace(0.40, 0.55, 31)
        if not hasattr(evaluate, "cache"):
            evaluate.cache = np.array([mom.solve_dipole(x, 0.001, 30).Zin for x in Ls])
        Zs = evaluate.cache
        ax.plot(Zs.real, Zs.imag, color=theme.TEXT_DIM, lw=1)
        ax.scatter([Z.real], [Z.imag], color=theme.ACCENT3, s=60, zorder=5)
        ax.axhline(0, color=theme.ACCENT2, ls="--")
        ax.set_xlabel("R (Ω)"); ax.set_ylabel("X (Ω)")
        ax.set_title(tr("Zin στο επίπεδο R–X (MoM)", "Zin in the R–X plane (MoM)"), color=theme.TEXT, fontsize=10)
        ax.grid(color=theme.GRID, alpha=0.3)
        return [(f"|X| < 3 Ω  ({Z.imag:+.1f} Ω)", abs(Z.imag) < 3),
                (tr("Μήκος < λ/2", "Length < λ/2") + f"  ({L:.3f} λ)", L < 0.5)]
    return dict(
        title=tr("3 · Συντονισμός διπόλου (MoM)", "3 · Dipole resonance (MoM)"),
        goal=tr("Κόψε ένα δίπολο ακτίνας a = 0.001λ ώστε να συντονίζει (X ≈ 0). Πόσο κοντύτερο από λ/2 είναι; "
                "Πόση είναι τότε η R;",
                "Trim a dipole of radius a = 0.001λ to resonance (X ≈ 0). How much shorter than λ/2 is it? "
                "What is R then?"),
        hints=[tr("Στο λ/2 η Zin ≈ 85 + j45 Ω: θετική X ⇒ πολύ μακρύ.", "At λ/2 Zin ≈ 85 + j45 Ω: positive X ⇒ too long."),
               tr("Κάθε ~1% μήκους αλλάζει τη X κατά ~10 Ω.", "Each ~1% of length changes X by ~10 Ω.")],
        params=[("L", tr("Μήκος l", "Length l"), 0.40, 0.55, 0.50, 3, " λ")],
        evaluate=evaluate)


def _lab_link():
    f, Rk, Pt, sens, tilt = 5.8e9, 2.0, 20.0, -85.0, 30.0

    def evaluate(p, fig):
        Gt, Gr, psi = p["Gt"], p["Gr"], p["psi"]
        lam = C0 / f
        fsl = 20 * np.log10(4 * np.pi * Rk * 1e3 / lam)
        plf = 10 * np.log10(max(np.cos(np.radians(psi)) ** 2, 1e-9))
        Pr = Pt + Gt + Gr - fsl + plf
        need = sens + 3 - Pt + fsl
        ax = fig.add_subplot(111)
        R = np.linspace(0.1, 5, 200)
        ax.plot(R, Pt + Gt + Gr - 20 * np.log10(4 * np.pi * R * 1e3 / lam) + plf, color=theme.ACCENT, lw=2)
        ax.axhline(sens, color=theme.DANGER, ls="--"); ax.axhline(sens + 3, color=theme.ACCENT2, ls=":")
        ax.axvline(Rk, color=theme.TEXT_DIM)
        ax.set_xlabel("R (km)"); ax.set_ylabel("P_r (dBm)"); ax.grid(color=theme.GRID, alpha=0.3)
        return [(f"P_r ≥ −82 dBm ({tr('περιθώριο 3 dB', '3 dB margin')})  ({Pr:.1f})", Pr >= sens + 3),
                (tr("Ευθυγράμμιση πόλωσης (PLF ≥ −0.5 dB)", "Polarization aligned (PLF ≥ −0.5 dB)") + f"  ({plf:.2f})", plf >= -0.5),
                (tr("Οικονομία: G_t+G_r ≤ ελάχιστο + 2 dB", "Economy: G_t+G_r ≤ minimum + 2 dB") + f"  ({Gt+Gr:.1f} / {need:.1f})",
                 Gt + Gr <= need + 2)]
    return dict(
        title=tr("4 · Προϋπολογισμός ζεύξης", "4 · Link budget"),
        goal=tr(f"Ζεύξη 5.8 GHz, R = 2 km, P_t = 20 dBm, ευαισθησία δέκτη −85 dBm. Η κεραία λήψης είναι "
                f"αρχικά στραμμένη {tilt:.0f}°. Πέτυχε περιθώριο 3 dB με το ελάχιστο συνολικό κέρδος.",
                f"5.8 GHz link, R = 2 km, P_t = 20 dBm, receiver sensitivity −85 dBm. The receive antenna is "
                f"initially rotated {tilt:.0f}°. Achieve a 3 dB margin with the minimum total gain."),
        hints=[tr("FSL = 20log(4πR/λ) ≈ 113.7 dB.", "FSL = 20log(4πR/λ) ≈ 113.7 dB."),
               tr("PLF = cos²ψ — πρώτα ευθυγράμμισε, είναι «δωρεάν» dB.", "PLF = cos²ψ — align first, it is “free” dB.")],
        params=[("Gt", "G_t", 0, 30, 6, 1, " dBi"), ("Gr", "G_r", 0, 30, 6, 1, " dBi"), ("psi", tr("Στροφή ψ", "Rotation ψ"), 0, 90, tilt, 0, "°")],
        evaluate=evaluate)


def _lab_yagi():
    def evaluate(p, fig):
        r = mom.solve_wires(mom.yagi_geometry(1, p["Lr"], p["Ld"], p["Lk"], p["sr"], p["sd"]), 0.0025, 14)
        m = mom.yagi_metrics(r, n=37)
        ax = fig.add_subplot(111, projection="polar")
        th = np.linspace(0, 2 * np.pi, 361)
        U = r.intensity(np.full_like(th, np.pi / 2), th)
        db = np.clip(10 * np.log10(np.maximum(U / U.max(), 1e-6)), -40, 0) + 40
        ax.plot(th, db, color=theme.ACCENT, lw=2); theme.fill(ax, th, db, color=theme.ACCENT, alpha=0.2)
        theme.style_polar(ax, tr("H-επίπεδο (dB+40)", "H-plane (dB+40)"), 40)
        ax.set_theta_zero_location("E"); ax.set_theta_direction(1)
        return [(f"D₀ ≥ 8.5 dBi  ({m['D_dBi']:.2f})", m["D_dBi"] >= 8.5),
                (f"F/B ≥ 15 dB  ({m['FB_dB']:.1f})", m["FB_dB"] >= 15)]
    return dict(
        title=tr("5 · Yagi 3 στοιχείων", "5 · 3-element Yagi"),
        goal=tr("Ρύθμισε μήκη και αποστάσεις ώστε D₀ ≥ 8.5 dBi ΚΑΙ F/B ≥ 15 dB (ανάλυση MoM).",
                "Tune lengths and spacings for D₀ ≥ 8.5 dBi AND F/B ≥ 15 dB (MoM analysis)."),
        hints=[tr("Ο ανακλαστήρας ελέγχει κυρίως το F/B: δοκίμασε μήκος 0.48–0.50λ.", "The reflector mostly controls F/B: try 0.48–0.50λ."),
               tr("Μικρότερες αποστάσεις (~0.15–0.18λ) βοηθούν το F/B.", "Smaller spacings (~0.15–0.18λ) help F/B.")],
        params=[("Lr", tr("Ανακλαστήρας", "Reflector"), 0.42, 0.56, 0.47, 3, " λ"),
                ("Ld", tr("Οδηγούμενο", "Driven"), 0.42, 0.53, 0.47, 3, " λ"),
                ("Lk", tr("Κατευθυντήρας", "Director"), 0.38, 0.49, 0.44, 3, " λ"),
                ("sr", tr("Απόσταση R", "Spacing R"), 0.08, 0.40, 0.25, 3, " λ"),
                ("sd", tr("Απόσταση D", "Spacing D"), 0.08, 0.40, 0.25, 3, " λ")],
        evaluate=evaluate)


def _lab_match():
    ZL, Z0, f0 = 25 - 40j, 50.0, 2.4e9

    def evaluate(p, fig):
        X, B, topo = p["X"], p["B"] / 1e3, int(round(p["topo"]))
        sol = dict(topology="series-first" if topo == 0 else "shunt-first", X=X, B=B)
        Zin = M.l_network_input(ZL, sol)
        G = M.gamma(Zin, Z0)
        ax = fig.add_subplot(111)
        M.smith_grid(ax, color=theme.GRID, text_color=theme.TEXT_DIM)
        t = np.linspace(0, 1, 80)
        if topo == 0:
            p1 = ZL + 1j * t * X; p2 = 1 / (1 / p1[-1] + 1j * t * B)
        else:
            p1 = 1 / (1 / ZL + 1j * t * B); p2 = p1[-1] + 1j * t * X
        for pp, c in ((p1, theme.ACCENT2), (p2, theme.ACCENT4)):
            g = M.gamma(pp, Z0); ax.plot(g.real, g.imag, color=c, lw=2.2)
        g0 = M.gamma(ZL, Z0)
        ax.scatter([g0.real], [g0.imag], color=theme.ACCENT3, s=50, zorder=5)
        ax.scatter([G.real], [G.imag], color=theme.ACCENT, s=50, zorder=5)
        lv = M.lumped_values(X, B, f0)
        return [(f"|Γ| < 0.1  ({abs(G):.3f})", abs(G) < 0.1),
                (tr("Στοιχεία: ", "Elements: ") + f"{lv['series'][0]} / {lv['shunt'][0]}", abs(G) < 0.1)]
    return dict(
        title=tr("6 · Προσαρμογή L-δικτύου", "6 · L-network match"),
        goal=tr("Προσάρμοσε Z_L = 25 − j40 Ω σε 50 Ω στα 2.4 GHz με L-δίκτυο (|Γ| < 0.1). "
                "Ακολούθησε την τροχιά στο Smith chart.",
                "Match Z_L = 25 − j40 Ω to 50 Ω at 2.4 GHz with an L-network (|Γ| < 0.1). "
                "Follow the path on the Smith chart."),
        hints=[tr("R_L < Z₀ ⇒ σειριακό στοιχείο πρώτα (topology 0).", "R_L < Z₀ ⇒ series element first (topology 0)."),
               tr("Στόχος σειριακού: φτάσε στον κύκλο g = 1 (X ≈ +65 ή +15 Ω).", "Series target: reach the g = 1 circle (X ≈ +65 or +15 Ω).")],
        params=[("topo", tr("Τοπολογία (0 σειρ.-πρώτα, 1 παράλ.-πρώτα)", "Topology (0 series-first, 1 shunt-first)"), 0, 1, 0, 0, ""),
                ("X", tr("Σειριακή X", "Series X"), -150, 150, 0, 1, " Ω"),
                ("B", tr("Παράλληλη B", "Shunt B"), -40, 40, 0, 1, " mS")],
        evaluate=evaluate)


LABS = [_lab_array, _lab_patch, _lab_dipole, _lab_link, _lab_yagi, _lab_match]


class GuidedLabs(ModulePage):
    TITLE = ("Διδασκαλία · Καθοδηγούμενα εργαστήρια σχεδίασης", "Teaching · Guided design labs")
    SUBTITLE = ("Κάθε εργαστήριο έχει προδιαγραφές — όχι μία «σωστή απάντηση». Σχεδίασε, πάτα «Έλεγχος», "
                "ζήτα υπόδειξη αν κολλήσεις.",
                "Each lab has specifications — not a single “right answer”. Design, press “Check”, "
                "ask for a hint if you get stuck.")

    def build_controls(self, form):
        self.settings = QSettings("AntennaTheoryStudio", "ATS")
        self.labs = [f() for f in LABS]
        self.sel = combo(form, tr("Εργαστήριο:", "Lab:"), [self._label(i) for i in range(len(self.labs))], self._load)
        self.goal = theme.body("", color=theme.TEXT, size=13)
        form.addRow(self.goal)
        self.param_box = QWidget(); self.param_form = QFormLayout(self.param_box)
        form.addRow(self.param_box)
        button(form, tr("✔ Έλεγχος σχεδίασης", "✔ Check design"), self._check)
        button(form, tr("💡 Υπόδειξη", "💡 Hint"), self._hint, secondary=True)
        self.result = theme.readout_label(); form.addRow(self.result)
        self.hint_lbl = theme.body(""); form.addRow(self.hint_lbl)
        self.deb = Debounce(self.update_plot, 200)

    def _label(self, i):
        done = self.settings.value(f"lab_done_{i}", False) in (True, "true")
        return ("✅ " if done else "◻ ") + self.labs[i]["title"]

    def build_canvas(self):
        self.canvas = MplCanvas(nrows=1, ncols=1, figsize=(9, 5))
        self.canvas_container.addWidget(StyledNavToolbar(self.canvas, self))
        self.canvas_container.addWidget(self.canvas)
        self._load()

    def _load(self):
        lab = self.labs[self.sel.currentIndex()]
        while self.param_form.rowCount():
            self.param_form.removeRow(0)
        self.ctrl = {}
        for key, label, lo, hi, val, dec, suf in lab["params"]:
            if dec == 0 and hi - lo <= 100 and key in ("N", "topo"):
                self.ctrl[key] = ispin(self.param_form, label + ":", int(lo), int(hi), int(val), self.deb)
            else:
                self.ctrl[key] = fslider(self.param_form, label + ":", lo, hi, val, max(dec, 0), suf, self.deb,
                                         steps=int(min(600, (hi - lo) * 10 ** max(dec, 0))))
        self.goal.setText(f"<b>{tr('Στόχος', 'Goal')}:</b> {lab['goal']}")
        self.result.setText(tr("Σχεδίασε και πάτα «Έλεγχος».", "Design, then press “Check”."))
        self.hint_lbl.setText("")
        self._hint_idx = 0
        self.update_plot()

    def _params(self):
        return {k: float(w.value()) for k, w in self.ctrl.items()}

    def update_plot(self):
        if not hasattr(self, "ctrl"):
            return
        lab = self.labs[self.sel.currentIndex()]
        self.canvas.fig.clf()
        self._checks = lab["evaluate"](self._params(), self.canvas.fig)
        self.canvas.axes = self.canvas.fig.get_axes()
        theme.apply_mpl_style(self.canvas.fig)
        self.canvas.refresh()

    def _check(self):
        self.update_plot()
        ok = all(c for _, c in self._checks)
        lines = [f"<span style='color:{theme.GOOD if c else theme.DANGER}'>{'✓' if c else '✗'}</span> {t}"
                 for t, c in self._checks]
        if ok:
            lines.append(f"<br><b style='color:{theme.GOOD}'>🎉 {tr('Εργαστήριο ολοκληρώθηκε!', 'Lab complete!')}</b>")
            i = self.sel.currentIndex()
            self.settings.setValue(f"lab_done_{i}", True)
            self.sel.blockSignals(True); self.sel.setItemText(i, self._label(i)); self.sel.blockSignals(False)
        self.result.setText("<br>".join(lines))

    def _hint(self):
        hints = self.labs[self.sel.currentIndex()]["hints"]
        self._hint_idx = min(self._hint_idx + 1, len(hints))
        self.hint_lbl.setText("<br>".join(f"💡 {h}" for h in hints[:self._hint_idx]))
