"""
Κεφ. 14.5 — Σχεδιαστής ορθογώνιου patch (μοντέλο γραμμής μεταφοράς + απώλειες/S11 + CAD):
  • Ακριβής G₁ + G₁₂, εreff, ΔL, L, W, inset feed y₀
  • Υπολογισμός απωλειών (Q_r, Q_d, Q_c, Q_t), απόδοσης ακτινοβολίας e_cd,
    πλάτους γραμμής 50 Ω & λ/4, και ζωντανής καμπύλης |S11(f)|
  • Εξαγωγή σε Touchstone (.s1p), DXF (AutoCAD/HFSS/CST/FreeCAD) & KiCad (.kicad_mod)
"""

import numpy as np
import matplotlib.patches as mpatches
from PySide6.QtWidgets import QLabel, QComboBox, QFileDialog, QMessageBox

from ..core.mpl_canvas import (MplCanvas, ModulePage, StyledNavToolbar, labeled_slider,
                               button_row, dspin)
from ..core import theme, cad_export as CAD, touchstone as TS
from ..core import formulas as F
from ..core.i18n import tr


# Συνηθισμένα υποστρώματα: (όνομα, εr, tanδ)
SUBSTRATES = [
    ("RT/duroid 5880 (εr=2.2, tanδ=0.0009)", 2.2, 0.0009),
    ("FR-4 (εr=4.4, tanδ=0.020)", 4.4, 0.020),
    ("RO4350B (εr=3.66, tanδ=0.0037)", 3.66, 0.0037),
    ("Alumina (εr=9.8, tanδ=0.0002)", 9.8, 0.0002),
    ("RT/duroid 6010 (εr=10.2, tanδ=0.0023)", 10.2, 0.0023),
]


class Chapter14Patch(ModulePage):
    TITLE = ("Κεφ. 14.5 · Σχεδιαστής Ορθογώνιου Patch (S11, Απώλειες & CAD)",
             "Ch. 14.5 · Rectangular Patch Designer (S11, Losses & CAD)")
    SUBTITLE = ("W = c/(2fr)·√(2/(εr+1)), L = Leff − 2ΔL, ακριβής G₁+G₁₂, απώλειες tanδ/χαλκού, "
                "γραμμή 50 Ω και άμεση εξαγωγή DXF / KiCad / .s1p.",
                "W = c/(2fr)·√(2/(εr+1)), L = Leff − 2ΔL, exact G₁+G₁₂, dielectric/copper losses, "
                "50 Ω feed line, and direct DXF / KiCad / .s1p export.")

    def build_controls(self, form):
        self._last = None
        self.fr_slider, _ = labeled_slider(
            form, tr("Συχνότητα fr:", "Frequency fr:"), 5, 200, 24, scale=0.1, fmt="{:.1f}", suffix=" GHz",
            on_change=lambda v: self.update_plot())

        self.sub = QComboBox()
        self.sub.addItems([s[0] for s in SUBSTRATES])
        self.sub.setCurrentIndex(1)  # FR-4 2.4 GHz προεπιλογή
        self.sub.currentIndexChanged.connect(self._sub_changed)
        form.addRow(QLabel(tr("Υπόστρωμα:", "Substrate:")), self.sub)

        self.h_slider, _ = labeled_slider(
            form, tr("Ύψος h:", "Height h:"), 20, 320, 160, scale=0.01, fmt="{:.2f}", suffix=" mm",
            on_change=lambda v: self.update_plot())

        self.tand = dspin(form, "tan δ:", 0.0001, 0.05, 0.020, 0.001, 4, "", self.update_plot)

        self.rtarget_slider, _ = labeled_slider(
            form, tr("Στόχος Rin (inset):", "Target Rin (inset):"), 30, 300, 50, fmt="{}", suffix=" Ω",
            on_change=lambda v: self.update_plot())

        button_row(form, [
            ("⤓ DXF", self._export_dxf, True),
            ("⤓ KiCad", self._export_kicad, True),
            ("⤓ .s1p", self._export_s1p, True),
        ])

        self.readout = theme.readout_label()
        form.addRow(self.readout)

        self.add_theory(tr(
            "1 < εreff < εr (κροσσοί). Rin μέγιστη στην ακμή, 0 στο κέντρο: Rin(y₀)=Rin(0)cos²(πy₀/L).<br>"
            "Υψηλό tanδ (π.χ. FR-4) ρίχνει την απόδοση e_cd και διευρύνει τεχνητά το BW.<br>"
            "Έλεγχος Balanis (2 GHz, εr=10.2): W≈3.17 cm, L≈2.34 cm.",
            "1 < εreff < εr (fringing). Rin peaks at edge, 0 at centre: Rin(y₀)=Rin(0)cos²(πy₀/L).<br>"
            "High tanδ (e.g. FR-4) lowers efficiency e_cd and artificially widens BW.<br>"
            "Balanis check (2 GHz, εr=10.2): W≈3.17 cm, L≈2.34 cm."))

    def _sub_changed(self):
        _, _, td = SUBSTRATES[self.sub.currentIndex()]
        self.tand.blockSignals(True)
        self.tand.setValue(td)
        self.tand.blockSignals(False)
        self.update_plot()

    def build_canvas(self):
        self.canvas = MplCanvas(nrows=1, ncols=3, figsize=(11.2, 4.9))
        self.canvas_container.addWidget(StyledNavToolbar(self.canvas, self))
        self.canvas_container.addWidget(self.canvas)

    def _export_dxf(self):
        if not self._last:
            return
        d = self._last
        path, _ = QFileDialog.getSaveFileName(self, tr("Εξαγωγή DXF", "Export DXF"),
                                              "patch_antenna.dxf", "DXF (*.dxf)")
        if path:
            CAD.export_patch_dxf(path, d["W"] * 1e3, d["L"] * 1e3, d["y0"] * 1e3,
                                 feed_w_mm=d["w_50"] * 1e3)
            QMessageBox.information(self, "OK", tr("Εξήχθη το σχέδιο DXF (σε mm).", "Exported DXF (in mm)."))

    def _export_kicad(self):
        if not self._last:
            return
        d = self._last
        path, _ = QFileDialog.getSaveFileName(self, tr("Εξαγωγή KiCad", "Export KiCad"),
                                              "patch_antenna.kicad_mod", "KiCad Footprint (*.kicad_mod)")
        if path:
            CAD.export_patch_kicad(path, d["W"] * 1e3, d["L"] * 1e3, d["y0"] * 1e3,
                                   feed_w_mm=d["w_50"] * 1e3)
            QMessageBox.information(self, "OK", tr("Εξήχθη KiCad footprint.", "Exported KiCad footprint."))

    def _export_s1p(self):
        if not self._last:
            return
        d = self._last
        path, _ = QFileDialog.getSaveFileName(self, tr("Εξαγωγή S11", "Export S11"),
                                              "patch_model.s1p", "Touchstone (*.s1p)")
        if path:
            TS.write_s1p(path, d["freqs"], d["s11"], z0=50.0,
                         comment=f"Patch {d['fr']/1e9:.2f} GHz er={d['er']} h={d['h']*1e3:.2f}mm")
            QMessageBox.information(self, "OK", tr("Αποθηκεύτηκε το .s1p.", "Saved .s1p file."))

    def update_plot(self):
        if not hasattr(self, "canvas"):
            return
        fr = self.fr_slider.value() * 0.1e9
        _, eps_r, _ = SUBSTRATES[self.sub.currentIndex()]
        h = self.h_slider.value() * 0.01 * 1e-3
        tan_d = self.tand.value()
        R_tgt = self.rtarget_slider.value()

        d = F.patch_losses_and_bw(fr, eps_r, h, tan_d=tan_d, Z0=50.0, R_feed=R_tgt)
        W, L, Rin0 = d["W"], d["L"], d["Rin"]
        y0 = F.inset_feed_position(Rin0, R_tgt, L)
        d["y0"] = y0; d["fr"] = fr; d["er"] = eps_r; d["h"] = h
        self._last = d

        W_mm, L_mm, y0_mm = W * 1e3, L * 1e3, y0 * 1e3
        fw_mm = d["w_50"] * 1e3

        # ---- 1) Κάτοψη patch (mm) με πραγματικό πλάτος γραμμής 50 Ω ----
        ax, ax2, ax3 = self.canvas.axes
        ax.clear(); ax2.clear(); ax3.clear()
        pts = CAD.patch_outline_mm(W_mm, L_mm, y0_mm, fw_mm, inset_gap_mm=max(0.5, fw_mm * 0.3),
                                   feed_len_mm=max(5.0, L_mm * 0.35))
        ax.add_patch(mpatches.Polygon(pts, closed=True, fc=theme.COPPER, alpha=0.45,
                                      ec=theme.COPPER, lw=2))
        for yy in (0, L_mm):
            ax.plot([-W_mm / 2, W_mm / 2], [yy, yy], color=theme.ACCENT3, lw=3, zorder=5)
        ax.plot(0, y0_mm, "o", color=theme.ACCENT, ms=6, zorder=6)
        ax.annotate(f"y₀={y0_mm:.2f} mm", (fw_mm * 0.8 + 1, y0_mm),
                    color=theme.ACCENT2, fontsize=8, va="center")
        ax.set_xlim(-W_mm * 0.72, W_mm * 0.72)
        ax.set_ylim(-L_mm * 0.45, L_mm * 1.25)
        ax.set_aspect("equal")
        ax.set_xlabel("x (mm)"); ax.set_ylabel("y (mm)")
        ax.set_title(tr("Κάτοψη + γραμμή 50 Ω (mm)", "Top view + 50 Ω feed (mm)"),
                     color=theme.TEXT, fontsize=10)
        ax.grid(color=theme.GRID, alpha=0.25)

        # ---- 2) Καμπύλη Rin(y0) ----
        yv = np.linspace(0, L / 2, 200)
        Rv = F.inset_resistance_curve(Rin0, L, yv)
        ax2.plot(yv * 1e3, Rv, color=theme.ACCENT, lw=2)
        ax2.axhline(R_tgt, color=theme.ACCENT3, ls="--", lw=1.2, label=f"{R_tgt} Ω")
        ax2.axvline(y0_mm, color=theme.ACCENT2, ls=":", lw=1.2)
        ax2.scatter([y0_mm], [R_tgt], color=theme.ACCENT3, s=45, zorder=5)
        ax2.set_xlabel("y₀ (mm)"); ax2.set_ylabel("Rin (Ω)")
        ax2.set_title("Rin(y₀) = Rin(0)·cos²(πy₀/L)", color=theme.TEXT, fontsize=10)
        ax2.grid(color=theme.GRID, alpha=0.3); theme.legend(ax2, loc="upper right")

        # ---- 3) Ζωντανό |S11(f)| (dB) με απώλειες ----
        s11_db = 20 * np.log10(np.maximum(np.abs(d["s11"]), 1e-6))
        ax3.plot(d["freqs"] / 1e9, s11_db, color=theme.ACCENT, lw=2, label="|S11|")
        ax3.axhline(-10, color=theme.ACCENT2, ls="--", lw=1, label="−10 dB")
        ax3.set_ylim(-35, 1)
        ax3.set_xlabel("f (GHz)"); ax3.set_ylabel("|S11| (dB)")
        ax3.set_title(tr("Απόκριση |S11(f)| & BW", "|S11(f)| response & BW"),
                      color=theme.TEXT, fontsize=10)
        ax3.grid(color=theme.GRID, alpha=0.3); theme.legend(ax3, loc="lower left")

        self.canvas.refresh()

        self.readout.setText(
            f"<b>W:</b> {W_mm:.2f} mm &nbsp; <b>L:</b> {L_mm:.2f} mm<br>"
            f"<b>εreff:</b> {d['eps_reff']:.3f} &nbsp; <b>ΔL:</b> {d['dL']*1e3:.3f} mm<br>"
            f"<b>Rin(0):</b> {Rin0:.1f} Ω &nbsp; <b>y₀:</b> {y0_mm:.2f} mm<br>"
            f"<b>w₅₀Ω:</b> {fw_mm:.2f} mm &nbsp; <b>λ/4:</b> {d['Z_qw']:.1f} Ω ({d['w_qw']*1e3:.2f} mm)<br>"
            f"<b>Q_t:</b> {d['Q_t']:.1f} (Q_r={d['Q_r']:.1f}, Q_d={d['Q_d']:.0f})<br>"
            f"<b>{tr('Απόδοση e_cd', 'Efficiency e_cd')}:</b> {100*d['efficiency']:.1f}% &nbsp; "
            f"<b>BW:</b> {100*d['bw_frac']:.2f}% ({d['bw_frac']*fr/1e6:.1f} MHz)")
