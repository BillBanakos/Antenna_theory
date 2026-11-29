"""
Κεφ. 6 — Επίπεδες διατάξεις στον χώρο u–v: ορατός κύκλος, grating lobes ως
πλέγμα «ειδώλων» του κύριου λοβού, ορθογώνιο vs τριγωνικό πλέγμα.
"""

import numpy as np

from ..core.mpl_canvas import (MplCanvas, ModulePage, StyledNavToolbar, ispin, fslider, combo, check)
from ..core import theme
from ..core import arrays as AR
from ..core.i18n import tr


class UVSpace(ModulePage):
    TITLE = ("Κεφ. 6 · Χώρος u–v & grating lobes", "Ch. 6 · u–v space & grating lobes")
    SUBTITLE = ("u = sinθcosφ, v = sinθsinφ. Η σάρωση ΜΕΤΑΤΟΠΙΖΕΙ όλο το πλέγμα λοβών· όποιος λοβός "
                "μπει στον μοναδιαίο (ορατό) κύκλο ακτινοβολεί.",
                "u = sinθcosφ, v = sinθsinφ. Scanning SHIFTS the whole lobe lattice; any lobe that "
                "enters the unit (visible) circle radiates.")

    def build_controls(self, form):
        u = self.update_plot
        self.M = ispin(form, "M (x):", 2, 24, 8, u)
        self.N = ispin(form, "N (y):", 2, 24, 8, u)
        self.dx = fslider(form, "dx:", 0.25, 1.5, 0.7, 2, " λ", u, 125)
        self.dy = fslider(form, "dy:", 0.25, 1.5, 0.7, 2, " λ", u, 125)
        self.th0 = fslider(form, tr("Σάρωση θ₀:", "Scan θ₀:"), 0, 80, 30, 0, "°", u, 80)
        self.ph0 = fslider(form, tr("Σάρωση φ₀:", "Scan φ₀:"), 0, 360, 0, 0, "°", u, 72)
        self.lat = combo(form, tr("Πλέγμα:", "Lattice:"), [tr("Ορθογώνιο", "Rectangular"), tr("Τριγωνικό", "Triangular")], u)
        self.db = check(form, tr("Κλίμακα dB", "dB scale"), True, u)
        self.readout = theme.readout_label()
        form.addRow(self.readout)
        self.add_theory(tr(
            "Συνθήκη χωρίς grating lobes (ορθογώνιο): d/λ < 1/(1 + |sinθ₀|). "
            "Το τριγωνικό πλέγμα επιτρέπει ~15% λιγότερα στοιχεία για την ίδια περιοχή σάρωσης.",
            "No grating lobes (rectangular): d/λ < 1/(1 + |sinθ₀|). "
            "A triangular lattice allows ~15% fewer elements for the same scan region."))

    def build_canvas(self):
        self.canvas = MplCanvas(nrows=1, ncols=2, figsize=(10.5, 5.2))
        self.canvas_container.addWidget(StyledNavToolbar(self.canvas, self))
        self.canvas_container.addWidget(self.canvas)

    def update_plot(self):
        if not hasattr(self, "canvas"):
            return
        M, N, dx, dy = self.M.value(), self.N.value(), self.dx.value(), self.dy.value()
        th0, ph0 = np.radians(self.th0.value()), np.radians(self.ph0.value())
        u0, v0 = np.sin(th0) * np.cos(ph0), np.sin(th0) * np.sin(ph0)
        lat = "tri" if self.lat.currentIndex() == 1 else "rect"
        g = np.linspace(-2, 2, 241)
        U, V = np.meshgrid(g, g)
        AF = AR.planar_af_uv(U, V, M, N, dx, dy, u0, v0, lat)
        ax, axc = self.canvas.axes
        ax.clear(); axc.clear()
        img = 20 * np.log10(np.maximum(AF, 1e-4)) if self.db.isChecked() else AF
        ax.imshow(img, extent=[-2, 2, -2, 2], origin="lower", cmap="magma",
                  vmin=-40 if self.db.isChecked() else 0, vmax=0 if self.db.isChecked() else 1)
        t = np.linspace(0, 2 * np.pi, 300)
        ax.plot(np.cos(t), np.sin(t), color=theme.ACCENT, lw=2)
        gl = AR.grating_lobes_uv(u0, v0, dx, dy, lat)
        vis = np.hypot(gl[:, 0], gl[:, 1]) <= 1
        ax.scatter(gl[~vis, 0], gl[~vis, 1], marker="x", color=theme.TEXT_DIM, s=25)
        ax.scatter(gl[vis, 0], gl[vis, 1], marker="x", color=theme.DANGER, s=70, lw=2)
        ax.scatter([u0], [v0], marker="+", color=theme.ACCENT, s=120, lw=2)
        ax.set_xlim(-2, 2); ax.set_ylim(-2, 2); ax.set_aspect("equal")
        ax.set_xlabel("u"); ax.set_ylabel("v")
        ax.set_title(tr("|AF(u,v)| — κύκλος = ορατή περιοχή", "|AF(u,v)| — circle = visible region"),
                     color=theme.TEXT, fontsize=10)

        # τομή στο επίπεδο σάρωσης φ0
        th = np.linspace(-np.pi / 2, np.pi / 2, 1201)
        cu = AR.planar_af_uv(np.sin(th) * np.cos(ph0), np.sin(th) * np.sin(ph0), M, N, dx, dy, u0, v0, lat)
        axc.plot(np.degrees(th), 20 * np.log10(np.maximum(cu, 1e-4)), color=theme.ACCENT, lw=2)
        axc.axvline(self.th0.value(), color=theme.ACCENT2, ls="--", lw=1)
        axc.set_ylim(-40, 1); axc.set_xlabel("θ (°)"); axc.set_ylabel("dB")
        axc.set_title(tr("Τομή στο επίπεδο φ₀", "Cut in the φ₀ plane"), color=theme.TEXT, fontsize=10)
        axc.grid(color=theme.GRID, alpha=0.3)
        self.canvas.refresh()

        dmax = 1 / (1 + abs(np.sin(th0)))
        n_vis = int(vis.sum())
        self.readout.setText(
            f"<b>(u₀, v₀):</b> ({u0:.3f}, {v0:.3f})<br>"
            f"<b>d_max ({tr('ορθογ.', 'rect')}):</b> {dmax:.3f} λ<br>"
            f"<b>{tr('Ορατά grating lobes', 'Visible grating lobes')}:</b> "
            + (f"<span style='color:{theme.DANGER}'>{n_vis}</span>" if n_vis else
               f"<span style='color:{theme.GOOD}'>0 ✓</span>") +
            f"<br><b>{tr('Στοιχεία', 'Elements')}:</b> {M*N}")
