"""
Κεφ. 10.3 — Ελικοειδής κεραία (Helical Antenna, Balanis §10.3):
Κανονικός ρυθμός (C ≪ λ, ευρεία δέσμη) vs Αξονικός ρυθμός (0.75 ≤ C/λ ≤ 1.33,
κυκλική πόλωση CP, υψηλό κέρδος end-fire), με 3D όψη έλικας και διάγραμμα.
"""

import numpy as np

from ..core.mpl_canvas import (MplCanvas, ModulePage, StyledNavToolbar, ispin, fslider, check)
from ..core import theme, formulas as F
from ..core.i18n import tr


class HelicalAntenna(ModulePage):
    TITLE = ("Κεφ. 10.3 · Ελικοειδής κεραία (Helix — Κυκλική πόλωση)",
             "Ch. 10.3 · Helical antenna (Circular polarization)")
    SUBTITLE = ("Αξονικός ρυθμός (C ≈ λ, α ≈ 12°–14°): ενιαία δέσμη κατά τον άξονα με κυκλική πόλωση "
                "(ιδανική για δορυφορικές ζεύξεις). Κανονικός ρυθμός (C ≪ λ): παντοκατευθυντική.",
                "Axial mode (C ≈ λ, α ≈ 12°–14°): end-fire beam with circular polarization "
                "(ideal for satellite links). Normal mode (C ≪ λ): broadside omnidirectional.")

    def build_controls(self, form):
        u = self.update_plot
        self.N = ispin(form, tr("Σπείρες N:", "Turns N:"), 2, 24, 10, u)
        self.C = fslider(form, tr("Περίμετρος C/λ:", "Circumference C/λ:"), 0.15, 1.50, 1.00, 2, " λ", u, 135)
        self.S = fslider(form, tr("Βήμα S/λ:", "Turn spacing S/λ:"), 0.05, 0.45, 0.25, 2, " λ", u, 80)
        self.hw = check(form, tr("Συνθήκη Hansen–Woodyard (αυξημένη κατευθυντ.)",
                                 "Hansen–Woodyard increased directivity"), True, u)
        self.readout = theme.readout_label()
        form.addRow(self.readout)
        self.add_theory(tr(
            "• <b>Αξονικός ρυθμός:</b> 0.75 ≤ C/λ ≤ 1.33, βέλτιστη γωνία βήματος α ≈ 12°–14°.<br>"
            "• <b>Λόγος αξόνων AR:</b> (2N+1)/(2N) → 1 (τέλεια κυκλική πόλωση όσο αυξάνει το N).<br>"
            "• <b>Αντίσταση εισόδου:</b> R_in ≈ 140·(C/λ) Ω (ευρυζωνική ~1.7:1!).",
            "• <b>Axial mode:</b> 0.75 ≤ C/λ ≤ 1.33, optimum pitch angle α ≈ 12°–14°.<br>"
            "• <b>Axial ratio AR:</b> (2N+1)/(2N) → 1 (purer circular polarization as N grows).<br>"
            "• <b>Input resistance:</b> R_in ≈ 140·(C/λ) Ω (wideband ~1.7:1!)."))

    def build_canvas(self):
        self.canvas = MplCanvas(nrows=1, ncols=3, projection=["3d", "polar", None], figsize=(11.2, 4.8))
        self.canvas_container.addWidget(StyledNavToolbar(self.canvas, self))
        self.canvas_container.addWidget(self.canvas)

    def update_plot(self):
        if not hasattr(self, "canvas"):
            return
        N = self.N.value(); C = self.C.value(); S = self.S.value()
        m = F.helix_metrics(N, C, S)
        ax3d, axp, axc = self.canvas.axes
        ax3d.clear(); axp.clear(); axc.clear()

        # 1) 3D γεωμετρία έλικας + κυκλική γείωση
        R = C / (2 * np.pi)
        t = np.linspace(0, N * 2 * np.pi, max(160, 24 * N))
        xh = R * np.cos(t); yh = R * np.sin(t); zh = (S / (2 * np.pi)) * t
        # Δίσκος γείωσης (z=0, ακτίνα ~0.4λ)
        Rg = max(0.38, 1.5 * R)
        tg = np.linspace(0, 2 * np.pi, 60)
        ax3d.plot(Rg * np.cos(tg), Rg * np.sin(tg), np.zeros_like(tg), color=theme.GROUND, lw=2.0)
        ax3d.plot(xh, yh, zh, color=theme.COPPER, lw=2.4)
        ax3d.scatter([R], [0], [0], color=theme.ACCENT3, s=45)
        ax3d.set_xlabel("x/λ"); ax3d.set_ylabel("y/λ"); ax3d.set_zlabel("z/λ")
        ax3d.set_title(tr("3D Γεωμετρία έλικας", "3D Helix geometry"), color=theme.TEXT, fontsize=10)

        # 2) Πολικό διάγραμμα
        th = np.linspace(0, np.pi, 361)
        if m["mode"] == "normal":
            E = np.abs(np.sin(th))
            ttl = tr("Κανονικός ρυθμός (sinθ)", "Normal mode (sinθ)")
        else:
            E = F.helix_axial_pattern(th, N, C, S, self.hw.isChecked())
            ttl = tr("Αξονικός ρυθμός (end-fire)", "Axial mode (end-fire)")
        full = np.concatenate([th, th + np.pi])
        E_full = np.concatenate([E, E[::-1]])
        axp.plot(full, E_full, color=theme.ACCENT, lw=2.2)
        theme.fill(axp, full, E_full, color=theme.ACCENT, alpha=0.2)
        theme.style_polar(axp, ttl, 1.05)

        # 3) Κέρδος & AR vs πλήθος σπειρών N
        Ns = np.arange(2, 25)
        Ds = [F.helix_metrics(int(k), max(C, 0.75), S)["D0_dBi"] for k in Ns]
        ARs = [F.helix_metrics(int(k), max(C, 0.75), S)["AR_dB"] for k in Ns]
        axc.plot(Ns, Ds, color=theme.ACCENT, lw=2.2, label="D₀ (dBi)")
        axc.plot(Ns, ARs, color=theme.ACCENT2, lw=2.0, ls="--", label="AR (dB)")
        axc.axvline(N, color=theme.ACCENT3, lw=1.2)
        axc.set_xlabel(tr("Σπείρες N", "Turns N")); axc.set_ylabel("dBi / dB")
        axc.set_title(tr("Κέρδος & Λόγος αξόνων vs N", "Gain & Axial Ratio vs N"),
                      color=theme.TEXT, fontsize=10)
        axc.grid(color=theme.GRID, alpha=0.3); theme.legend(axc, loc="center right")

        self.canvas.refresh()

        mode_lbl = {"axial": tr("Αξονικός (CP end-fire) ✓", "Axial (CP end-fire) ✓"),
                    "normal": tr("Κανονικός (broadside)", "Normal (broadside)"),
                    "transition": tr("Μεταβατικός", "Transition")}[m["mode"]]
        self.readout.setText(
            f"<b>{tr('Ρυθμός', 'Mode')}:</b> {mode_lbl}<br>"
            f"<b>{tr('Γωνία βήματος α', 'Pitch angle α')}:</b> {m['alpha_deg']:.1f}° &nbsp; "
            f"<b>{tr('Μήκος', 'Length')}:</b> {m['axial_len']:.2f} λ<br>"
            f"<b>D₀:</b> {m['D0_dBi']:.2f} dBi &nbsp; <b>HPBW:</b> {m['hpbw_deg']:.1f}°<br>"
            f"<b>AR:</b> {m['AR']:.3f} ({m['AR_dB']:.2f} dB) &nbsp; <b>R_in:</b> {m['R_in']:.0f} Ω")
