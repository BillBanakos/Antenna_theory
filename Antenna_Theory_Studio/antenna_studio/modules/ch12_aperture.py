"""
Κεφ. 12 — Κεραίες ανοίγματος: ορθογώνιο (ομοιόμορφο / TE10) και κυκλικό
(ομοιόμορφο / παραβολικό taper). Διαγράμματα E/H-επιπέδου, D₀, HPBW, SLL.
"""

import numpy as np

from ..core.mpl_canvas import (MplCanvas, ModulePage, StyledNavToolbar, fslider, combo)
from ..core import theme
from ..core import aperture as AP
from ..core import formulas as F
from ..core.i18n import tr


class ApertureAntenna(ModulePage):
    TITLE = ("Κεφ. 12 · Κεραίες ανοίγματος", "Ch. 12 · Aperture antennas")
    SUBTITLE = ("Το μακρινό πεδίο είναι ο μετασχηματισμός Fourier της κατανομής ανοίγματος: "
                "ομαλότερη κατανομή ⇒ χαμηλότεροι πλευρικοί, ευρύτερη δέσμη, μικρότερη απόδοση.",
                "The far field is the Fourier transform of the aperture distribution: "
                "smoother distribution ⇒ lower sidelobes, wider beam, lower efficiency.")

    def build_controls(self, form):
        u = self.update_plot
        self.shape = combo(form, tr("Σχήμα:", "Shape:"), [tr("Ορθογώνιο", "Rectangular"), tr("Κυκλικό", "Circular")], u)
        self.dist = combo(form, tr("Κατανομή:", "Distribution:"),
                          [tr("Ομοιόμορφη", "Uniform"), tr("Με taper (TE10 / παραβολική)", "Tapered (TE10 / parabolic)")], u)
        self.mount = combo(form, tr("Τοποθέτηση:", "Mounting:"),
                           [tr("Σε άπειρο επίπεδο γείωσης", "On infinite ground plane"),
                            tr("Ελεύθερος χώρος (Huygens)", "Free space (Huygens)")], u)
        self.a = fslider(form, tr("a (κατά x) / διάμετρος:", "a (along x) / diameter:"), 0.5, 20, 3.0, 2, " λ", u, 390)
        self.b = fslider(form, "b (κατά y):", 0.5, 20, 2.0, 2, " λ", u, 390)
        self.readout = theme.readout_label()
        form.addRow(self.readout)
        self.add_theory(tr(
            "• Ομοιόμορφο: SLL −13.26 dB, απόδοση 100%.<br>• TE10 (cos): SLL −23 dB στο H-επίπεδο, "
            "απόδοση 8/π² = 81%.<br>• Κυκλικό ομοιόμορφο: SLL −17.6 dB· παραβολικό: −24.6 dB, 75%.",
            "• Uniform: SLL −13.26 dB, 100% efficiency.<br>• TE10 (cos): SLL −23 dB in the H-plane, "
            "efficiency 8/π² = 81%.<br>• Circular uniform: SLL −17.6 dB; parabolic: −24.6 dB, 75%."))

    def build_canvas(self):
        self.canvas = MplCanvas(nrows=1, ncols=2, figsize=(10, 5))
        self.canvas_container.addWidget(StyledNavToolbar(self.canvas, self))
        self.canvas_container.addWidget(self.canvas)

    def update_plot(self):
        if not hasattr(self, "canvas"):
            return
        rect = self.shape.currentIndex() == 0
        taper = self.dist.currentIndex() == 1
        mount = "ground" if self.mount.currentIndex() == 0 else "free"
        a, b = self.a.value(), self.b.value()
        th = np.linspace(-np.pi / 2, np.pi / 2, 2001)
        ax, axd = self.canvas.axes
        ax.clear(); axd.clear()
        if rect:
            E, H = AP.rect_aperture_patterns(np.abs(th), a, b, "TE10" if taper else "uniform", mount)
            D0 = AP.rect_aperture_directivity(a, b, "TE10" if taper else "uniform")
            curves = [(E, theme.ACCENT, tr("E-επίπεδο (φ=90°)", "E-plane (φ=90°)")),
                      (H, theme.ACCENT2, tr("H-επίπεδο (φ=0°)", "H-plane (φ=0°)"))]
            x = np.linspace(-a / 2, a / 2, 200); y = np.linspace(-b / 2, b / 2, 200)
            X, Y = np.meshgrid(x, y)
            Amp = np.cos(np.pi * X / a) if taper else np.ones_like(X)
            axd.imshow(Amp, extent=[-a / 2, a / 2, -b / 2, b / 2], origin="lower", cmap="viridis", vmin=0, vmax=1)
            axd.set_xlim(-max(a, b) / 2 * 1.1, max(a, b) / 2 * 1.1)
            axd.set_ylim(-max(a, b) / 2 * 1.1, max(a, b) / 2 * 1.1)
        else:
            Fc = AP.circular_aperture_pattern(np.abs(th), a / 2, "parabolic" if taper else "uniform")
            if mount == "free":
                Fc = Fc * (1 + np.cos(th)) / 2
            Fc = Fc / Fc.max()
            D0 = AP.circular_aperture_directivity(a / 2, "parabolic" if taper else "uniform")
            curves = [(Fc, theme.ACCENT, tr("κάθε επίπεδο φ", "any φ-plane"))]
            r = np.linspace(-a / 2, a / 2, 240)
            X, Y = np.meshgrid(r, r); R = np.hypot(X, Y) / (a / 2)
            Amp = np.where(R <= 1, (1 - R ** 2) if taper else 1.0, np.nan)
            axd.imshow(Amp, extent=[-a / 2, a / 2, -a / 2, a / 2], origin="lower", cmap="viridis", vmin=0, vmax=1)
        axd.set_title(tr("Κατανομή πλάτους ανοίγματος", "Aperture amplitude distribution"), color=theme.TEXT, fontsize=10)
        axd.set_xlabel("x / λ"); axd.set_ylabel("y / λ")

        lines = []
        for Fv, c, lab in curves:
            db = 20 * np.log10(np.maximum(Fv, 1e-5))
            ax.plot(np.degrees(th), db, color=c, lw=2, label=lab)
            hp = F.hpbw_from_pattern(th, Fv ** 2)
            sll = F.sidelobe_level_db(th, Fv)
            hp_txt = f"{np.degrees(hp):.1f}°" if hp else "—"
            sll_txt = f"{sll:.1f} dB" if np.isfinite(sll) else "—"
            lines.append(f"<b>{lab}:</b> HPBW {hp_txt}, SLL {sll_txt}")
        ax.set_ylim(-50, 1); ax.set_xlim(-90, 90)
        ax.set_xlabel("θ (°)"); ax.set_ylabel("dB")
        ax.set_title(tr("Κανονικοποιημένο διάγραμμα", "Normalized pattern"), color=theme.TEXT, fontsize=10)
        ax.grid(color=theme.GRID, alpha=0.3)
        theme.legend(ax, loc="upper right")
        self.canvas.refresh()
        self.readout.setText(f"<b>D₀:</b> {D0:.1f} = {10*np.log10(D0):.2f} dBi<br>" + "<br>".join(lines))
