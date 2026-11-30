"""
Κεφ. 6.7 — Σύνθεση Schelkunoff στον μοναδιαίο κύκλο (z-επίπεδο):
Πιάσε και σύρε τις ρίζες z_k απευθείας πάνω στον μοναδιαίο κύκλο για να
τοποθετήσεις μηδενισμούς όπου θέλεις και να δεις ζωντανά το |AF(θ)| και τα βάρη!
"""

import numpy as np

from ..core.mpl_canvas import (MplCanvas, ModulePage, StyledNavToolbar, ispin, fslider, combo, check)
from ..core import theme, arrays as AR
from ..core.i18n import tr


class SchelkunoffSynthesis(ModulePage):
    TITLE = ("Κεφ. 6.7 · Σύνθεση Schelkunoff (διαδραστικός μοναδιαίος κύκλος)",
             "Ch. 6.7 · Schelkunoff synthesis (interactive unit circle)")
    SUBTITLE = ("Σύρε τις ρίζες z_k (κόκκινες τελείες) πάνω στον κύκλο |z|=1! Κάθε ρίζα μέσα στην ορατή "
                "περιοχή δημιουργεί μηδενισμό στο διάγραμμα: AF(z) = Π (z − z_k).",
                "Drag the roots z_k (red dots) on the unit circle |z|=1! Each root inside the visible "
                "region creates a null in the pattern: AF(z) = Π (z − z_k).")

    def build_controls(self, form):
        self._drag_idx = None
        self.N = ispin(form, tr("Στοιχεία N:", "Elements N:"), 3, 10, 5, self._reset_roots)
        self.d = fslider(form, tr("Απόσταση d/λ:", "Spacing d/λ:"), 0.2, 1.0, 0.5, 2, " λ", self.update_plot, 80)
        self.beta = fslider(form, tr("Φάση β:", "Phase β:"), -180, 180, 0, 0, "°", self.update_plot, 72)
        self.preset = combo(form, tr("Αρχική διάταξη ριζών:", "Root preset:"),
                            [tr("Ομοιόμορφη (ισαπέχουσες)", "Uniform (equally spaced)"),
                             tr("Διωνυμική (όλες στο z=−1)", "Binomial (all at z=−1)"),
                             tr("End-fire (β=−kd)", "End-fire (β=−kd)")], self._reset_roots)
        self.snap = check(form, tr("Κλείδωμα πάνω στον |z|=1 (πλήρεις μηδενισμοί)",
                                   "Snap roots to |z|=1 (deep nulls)"), True)
        self.readout = theme.readout_label()
        form.addRow(self.readout)
        self.add_theory(tr(
            "• <b>Διαδραστικό:</b> κλικ & σύρσιμο μιας ρίζας z_k μετακινεί ζωντανά τον μηδενισμό!<br>"
            "• Ξε-τσεκάρισε το «Κλείδωμα |z|=1» και τράβα μια ρίζα προς το εσωτερικό για «γέμισμα» μηδενισμού (null fill).<br>"
            "• Το φωτισμένο τόξο δείχνει την ορατή περιοχή ψ ∈ [β−kd, β+kd].",
            "• <b>Interactive:</b> click & drag any root z_k to steer its null live!<br>"
            "• Uncheck “Snap to |z|=1” and pull a root off the circle for null filling.<br>"
            "• The highlighted arc shows the visible region ψ ∈ [β−kd, β+kd]."))
        self.zeros = []
        self._reset_roots(draw=False)

    def _reset_roots(self, draw=True):
        N = self.N.value()
        p = self.preset.currentIndex()
        if p == 0:
            angs = [2 * np.pi * k / N for k in range(1, N)]
            self.zeros = [np.exp(1j * a) for a in angs]
        elif p == 1:
            self.zeros = [complex(-1.0, 0.0) for _ in range(N - 1)]
        else:
            angs = [2 * np.pi * k / N for k in range(1, N)]
            self.zeros = [np.exp(1j * a) for a in angs]
            self.beta.setValue(-360.0 * self.d.value())
        if draw:
            self.update_plot()

    def build_canvas(self):
        self.canvas = MplCanvas(nrows=1, ncols=3, projection=[None, "polar", None], figsize=(11, 4.8))
        self.canvas_container.addWidget(StyledNavToolbar(self.canvas, self))
        self.canvas_container.addWidget(self.canvas)
        self.canvas.mpl_connect("button_press_event", self._on_press)
        self.canvas.mpl_connect("motion_notify_event", self._on_move)
        self.canvas.mpl_connect("button_release_event", self._on_release)

    def _on_press(self, ev):
        if ev.inaxes is not self.canvas.axes[0] or ev.xdata is None or ev.ydata is None:
            return
        pt = complex(ev.xdata, ev.ydata)
        dists = [abs(z - pt) for z in self.zeros]
        if dists and min(dists) < 0.22:
            self._drag_idx = int(np.argmin(dists))

    def _on_move(self, ev):
        if self._drag_idx is None or ev.inaxes is not self.canvas.axes[0] or ev.xdata is None or ev.ydata is None:
            return
        z = complex(ev.xdata, ev.ydata)
        if self.snap.isChecked() and abs(z) > 1e-6:
            z = z / abs(z)
        else:
            if abs(z) > 1.35:
                z = 1.35 * z / abs(z)
        self.zeros[self._drag_idx] = z
        self.update_plot()

    def _on_release(self, ev):
        self._drag_idx = None

    def update_plot(self):
        if not hasattr(self, "canvas"):
            return
        d = self.d.value()
        beta = np.radians(self.beta.value())
        axz, axp, axw = self.canvas.axes
        axz.clear(); axp.clear(); axw.clear()

        # 1) Μοναδιαίος κύκλος z-επιπέδου + ορατή περιοχή
        t = np.linspace(0, 2 * np.pi, 300)
        axz.plot(np.cos(t), np.sin(t), color=theme.GRID, lw=1.6)
        psi_vis = np.linspace(beta - 2 * np.pi * d, beta + 2 * np.pi * d, 240)
        axz.plot(1.04 * np.cos(psi_vis), 1.04 * np.sin(psi_vis), color=theme.ACCENT, lw=3.2, alpha=0.8,
                 label=tr("ορατή περιοχή", "visible region"))
        axz.axhline(0, color=theme.GRID, lw=0.7); axz.axvline(0, color=theme.GRID, lw=0.7)
        zs = np.array(self.zeros, dtype=complex)
        axz.scatter(zs.real, zs.imag, s=90, color=theme.ACCENT3, edgecolors=theme.TEXT, lw=1.2, zorder=6,
                    label=tr("ρίζες z_k (σύρε!)", "roots z_k (drag!)"))
        for k, zk in enumerate(zs, 1):
            axz.text(zk.real * 1.18, zk.imag * 1.18, f"z{k}", color=theme.ACCENT3, fontsize=8, ha="center", va="center")
        axz.set_xlim(-1.45, 1.45); axz.set_ylim(-1.45, 1.45); axz.set_aspect("equal")
        axz.set_xlabel("Re(z)"); axz.set_ylabel("Im(z)")
        axz.set_title(tr("Μοναδιαίος κύκλος (σύρε τις ρίζες!)", "Unit circle (drag roots!)"),
                      color=theme.TEXT, fontsize=10)
        theme.legend(axz, loc="lower left")

        # 2) Πολικό διάγραμμα |AF(θ)|
        th = np.linspace(0, np.pi, 721)
        af = AR.schelkunoff_af(th, self.zeros, d=d, beta=beta)
        full = np.concatenate([th, th + np.pi])
        af_full = np.concatenate([af, af[::-1]])
        axp.plot(full, af_full, color=theme.ACCENT, lw=2.2)
        theme.fill(axp, full, af_full, color=theme.ACCENT, alpha=0.2)
        theme.style_polar(axp, tr("Διάγραμμα |AF(θ)|", "|AF(θ)| pattern"), 1.05)

        # 3) Πλάτη & φάσεις βαρών a_n
        w = AR.schelkunoff_weights(self.zeros)
        idx = np.arange(len(w))
        axw.bar(idx, np.abs(w), color=theme.ACCENT2, alpha=0.85, label="|a_n|")
        axw.set_xlabel(tr("Στοιχείο n", "Element n")); axw.set_ylabel("|a_n|")
        axw.set_title(tr("Συντελεστές διέγερσης", "Excitation weights"), color=theme.TEXT, fontsize=10)
        axw.grid(color=theme.GRID, alpha=0.25, axis="y")

        self.canvas.refresh()

        D = AR.directivity_from_af(th, af)
        # Εύρεση γωνιών μηδενισμών που πέφτουν στην ορατή περιοχή
        null_degs = []
        for zk in zs:
            ang = np.angle(zk)
            for m in (-1, 0, 1):
                c = (ang + 2 * np.pi * m - beta) / (2 * np.pi * d)
                if -1.0 <= c <= 1.0:
                    null_degs.append(np.degrees(np.arccos(c)))
        null_txt = ", ".join(f"{x:.0f}°" for x in sorted(null_degs)[:6]) or "—"
        self.readout.setText(
            f"<b>N:</b> {len(w)} &nbsp; <b>D₀:</b> {10*np.log10(D):.2f} dBi<br>"
            f"<b>{tr('Μηδενισμοί θ', 'Null angles θ')}:</b> {null_txt}<br>"
            f"<b>|a_n|:</b> " + ", ".join(f"{abs(x):.2f}" for x in w))
