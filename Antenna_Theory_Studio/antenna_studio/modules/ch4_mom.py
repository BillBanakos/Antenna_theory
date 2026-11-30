"""
Κεφ. 4/8 — MoM (Galerkin PWS & Γενικό 3D Thin-Wire EFIE):
  • Ευθύ δίπολο (PWS Galerkin vs ημιτονοειδής υπόθεση & induced EMF)
  • 3D Γεωμετρίες: V-Δίπολο / Inverted-V, Μονόπολο πάνω από PEC,
    Αναδιπλωμένο δίπολο (×4 Zin), Μεγάλος κυκλικός βρόχος (ακριβές ρεύμα!)
  • Εξαγωγή NEC2 (.nec) & Touchstone (.s1p)
"""

import numpy as np
from PySide6.QtWidgets import QFileDialog, QMessageBox

from ..core.mpl_canvas import (MplCanvas, ModulePage, StyledNavToolbar, fslider, combo,
                               ispin, button_row, set_row_visible, Debounce)
from ..core import theme, mom, cad_export as CAD, touchstone as TS
from ..core import formulas as F
from ..core.i18n import tr

RADII = [0.0005, 0.001, 0.0025, 0.005, 0.01]


class MoMDipole(ModulePage):
    TITLE = ("Κεφ. 4/8 · MoM — Πραγματικό ρεύμα, 3D σύρματα & Zin",
             "Ch. 4/8 · MoM — True current, 3D wires & Zin")
    SUBTITLE = ("Λύνουμε την ολοκληρωτική εξίσωση EFIE (Galerkin PWS & 3D rooftop MoM, όπως ο NEC) "
                "για δίπολα, V-δίπολα, μονόπολα, αναδιπλωμένα δίπολα και μεγάλους βρόχους.",
                "Solves the EFIE integral equation (Galerkin PWS & 3D rooftop MoM, like NEC) "
                "for dipoles, V-dipoles, monopoles, folded dipoles, and large loops.")

    GEOMS = [
        ("Ευθύ δίπολο (PWS Galerkin)", "Straight dipole (PWS Galerkin)"),
        ("V-Δίπολο / Inverted-V (3D)", "V-Dipole / Inverted-V (3D)"),
        ("Μονόπολο πάνω από PEC (3D)", "Monopole over PEC (3D)"),
        ("Αναδιπλωμένο δίπολο (3D)", "Folded dipole (3D)"),
        ("Κυκλικός βρόχος C/λ (3D)", "Circular loop C/λ (3D)"),
    ]

    def build_controls(self, form):
        self._sweep_key = None
        self._ax1b = None
        self._res = None
        self.deb = Debounce(self.update_plot, 110)
        self.geom = combo(form, tr("Γεωμετρία:", "Geometry:"), [tr(*x) for x in self.GEOMS], self.deb)
        self.L = fslider(form, tr("Μήκος l/λ (ή H / C):", "Length l/λ (or H / C):"), 0.1, 2.0, 0.5, 3,
                         suffix=" λ", on_change=self.deb, steps=380)
        self.apex = fslider(form, tr("Γωνία V (V-δίπολο):", "V apex angle:"), 45, 180, 120, 0,
                            suffix="°", on_change=self.deb, steps=135)
        self.rad = combo(form, tr("Ακτίνα σύρματος a/λ:", "Wire radius a/λ:"),
                         [f"{r:g}" for r in RADII], self.deb, index=1)
        self.nseg = ispin(form, tr("Τμήματα MoM:", "MoM segments:"), 8, 60, 32, self.deb)
        button_row(form, [
            ("⤓ NEC2", self._export_nec, True),
            ("⤓ .s1p", self._export_s1p, True),
        ])
        self.readout = theme.readout_label()
        form.addRow(self.readout)
        self.add_theory(tr(
            "• <b>Ευθύ λ/2:</b> Zin ≈ 85+j45 Ω, συντονισμός στο ~0.476λ.<br>"
            "• <b>V-δίπολο:</b> μικρότερη γωνία α ⇒ χαμηλότερη R (~50 Ω) & ελαφρώς κατευθυντική δέσμη.<br>"
            "• <b>Μονόπολο λ/4:</b> μισή Zin (~36 Ω), διπλάσια κατευθυντικότητα (+3 dB).<br>"
            "• <b>Αναδιπλωμένο:</b> Zin ≈ 4× (~290–330 Ω).<br>"
            "• <b>Μεγάλος βρόχος (C ≈ λ):</b> μη ομοιόμορφο ρεύμα, μέγιστο κάθετα στο επίπεδο!",
            "• <b>Straight λ/2:</b> Zin ≈ 85+j45 Ω, resonance at ~0.476λ.<br>"
            "• <b>V-dipole:</b> smaller apex angle ⇒ lower R (~50 Ω) & slightly directional beam.<br>"
            "• <b>λ/4 monopole:</b> half Zin (~36 Ω), twice directivity (+3 dB).<br>"
            "• <b>Folded dipole:</b> Zin ≈ 4× (~290–330 Ω).<br>"
            "• <b>Large loop (C ≈ λ):</b> non-uniform current, broadside maximum!"))
        self.add_export_button(self._export)

    def _export(self):
        r = self._res
        if isinstance(r, mom.WireResult):
            z, I = r.z[0], r.I[0]
            return ["z_over_lambda", "I_real", "I_imag"], list(zip(z, I.real, I.imag))
        s = np.arange(len(r.I_seg))
        return ["segment", "I_real", "I_imag"], list(zip(s, r.I_seg.real, r.I_seg.imag))

    def _export_nec(self):
        r = self._res
        if r is None:
            return
        path, _ = QFileDialog.getSaveFileName(self, tr("Αποθήκευση NEC2", "Save NEC2"),
                                              "wire_mom.nec", "NEC2 (*.nec)")
        if not path:
            return
        if isinstance(r, mom.WireResult):
            segs = r.to_nec_segments(lam_m=1.0)
            CAD.export_nec_wires(path, segs, radius_m=r.radius, freq_mhz=299.7925, feed_tag=1)
        else:
            segs = [(tuple(r.pts[a]), tuple(r.pts[b]), 1) for a, b in r.segs]
            CAD.export_nec_wires(path, segs, radius_m=r.radius, freq_mhz=299.7925,
                                 feed_tag=max(1, r.feed_idx + 1), feed_seg=1, ground=r.ground_half)
        QMessageBox.information(self, "OK", tr("Εξήχθη αρχείο NEC2 (.nec).", "Exported NEC2 (.nec) file."))

    def _export_s1p(self):
        path, _ = QFileDialog.getSaveFileName(self, tr("Αποθήκευση S11", "Save S11"),
                                              "dipole_mom.s1p", "Touchstone (*.s1p)")
        if not path:
            return
        L0 = self.L.value(); a0 = RADII[self.rad.currentIndex()]
        f0 = 300e6
        fr = np.linspace(0.6 * f0, 1.4 * f0, 81)
        Zs = np.array([mom.solve_dipole(L0 * (f / f0), a0 * (f / f0), 20).Zin for f in fr])
        G = (Zs - 50.0) / (Zs + 50.0)
        TS.write_s1p(path, fr, G, z0=50.0, comment="MoM dipole frequency sweep around 300 MHz")
        QMessageBox.information(self, "OK", tr("Αποθηκεύτηκε το .s1p.", "Saved .s1p file."))

    def build_canvas(self):
        self.canvas = MplCanvas(nrows=1, ncols=3, projection=[None, None, "polar"],
                                figsize=(11, 4.8))
        self.canvas_container.addWidget(StyledNavToolbar(self.canvas, self))
        self.canvas_container.addWidget(self.canvas)

    def _sweep(self, a, nseg):
        key = (a, nseg)
        if key != self._sweep_key:
            Ls = np.linspace(0.15, 1.9, 55)
            Z = np.array([mom.solve_dipole(L, a, nseg).Zin for L in Ls])
            Ze = np.array([F.dipole_input_impedance(L, a) for L in Ls])
            self._sweep_data = (Ls, Z, Ze)
            self._sweep_key = key
        return self._sweep_data

    def update_plot(self):
        if not hasattr(self, "canvas"):
            return
        gmode = self.geom.currentIndex()
        set_row_visible(self.control_form, self.apex, gmode == 1)
        L = self.L.value()
        a = RADII[self.rad.currentIndex()]
        nseg = self.nseg.value()
        ax1, ax2, ax3 = self.canvas.axes
        # Καθαρισμός του δευτερεύοντος twiny άξονα (αποτρέπει τη συσσώρευση/lag!)
        if self._ax1b is not None:
            try:
                self._ax1b.remove()
            except Exception:
                pass
            self._ax1b = None
        for ax in (ax1, ax2, ax3):
            ax.clear()

        if gmode == 0:
            # --- Κλασικό ευθύ δίπολο (PWS Galerkin) ---
            r = mom.solve_dipole(L, a, nseg)
            self._res = r
            z, I = r.z[0], r.I[0]
            Imax = np.abs(I).max()
            Is = np.abs(mom.sinusoidal_current(z, L))
            Is = Is / max(Is.max(), 1e-12)
            ax1.plot(np.abs(I) / Imax, z, color=theme.ACCENT, lw=2.2, label="|I| MoM")
            ax1.plot(Is, z, "--", color=theme.ACCENT2, lw=1.6, label=tr("ημιτονοειδής", "sinusoidal"))
            ph = np.degrees(np.angle(I / I[len(I) // 2]))
            self._ax1b = ax1.twiny()
            self._ax1b.plot(ph, z, ":", color=theme.ACCENT3, lw=1.2)
            self._ax1b.set_xlabel(tr("φάση ρεύματος (°)", "current phase (°)"), color=theme.ACCENT3, fontsize=8)
            self._ax1b.tick_params(colors=theme.ACCENT3, labelsize=7)
            ax1.set_ylabel("z / λ"); ax1.set_xlabel(tr("|I| κανονικοπ.", "|I| normalized"))
            ax1.set_title(tr("Κατανομή ρεύματος", "Current distribution"), color=theme.TEXT, fontsize=10)
            ax1.axhline(0, color=theme.GRID, lw=0.8)
            theme.legend(ax1, loc="lower right")
            ax1.grid(color=theme.GRID, alpha=0.3)

            Ls, Zs, Ze = self._sweep(a, min(nseg, 24))
            ax2.plot(Ls, np.clip(Zs.real, -50, 1500), color=theme.ACCENT, lw=2, label="R MoM")
            ax2.plot(Ls, np.clip(Zs.imag, -1000, 1000), color=theme.ACCENT4, lw=2, label="X MoM")
            ax2.plot(Ls, np.clip(Ze.real, -50, 1500), "--", color=theme.ACCENT, lw=1, alpha=0.7, label="R EMF")
            ax2.plot(Ls, np.clip(Ze.imag, -1000, 1000), "--", color=theme.ACCENT4, lw=1, alpha=0.7, label="X EMF")
            ax2.axvline(L, color=theme.ACCENT2, lw=1.2); ax2.axhline(0, color=theme.GRID)
            ax2.set_ylim(-800, 1500)
            ax2.set_xlabel("l / λ"); ax2.set_ylabel("Ω")
            ax2.set_title(tr("Zin = R + jX συναρτήσει μήκους", "Zin = R + jX vs length"),
                          color=theme.TEXT, fontsize=10)
            theme.legend(ax2, loc="upper left", ncol=2)
            ax2.grid(color=theme.GRID, alpha=0.3)
            sgn = np.sign(Zs.imag)
            res_L = [Ls[i] - Zs.imag[i] * (Ls[i + 1] - Ls[i]) / (Zs.imag[i + 1] - Zs.imag[i])
                     for i in range(len(Ls) - 1) if sgn[i] != sgn[i + 1]]

            th = np.linspace(0, np.pi, 361)
            S = np.abs(r.radiation_vector(th, 0.0)); S = S / max(S.max(), 1e-12)
            Fi = F.finite_dipole_pattern(th, L); Fi = Fi / max(Fi.max(), 1e-12)
            full = np.concatenate([th, th + np.pi])
            ax3.plot(full, np.concatenate([S, S[::-1]]), color=theme.ACCENT, lw=2, label="MoM")
            ax3.plot(full, np.concatenate([Fi, Fi[::-1]]), "--", color=theme.ACCENT2, lw=1.4, label=tr("θεωρία", "theory"))
            theme.style_polar(ax3, tr("Διάγραμμα |E| (E-επίπεδο)", "|E| pattern (E-plane)"), 1.05)
            theme.legend(ax3, loc="lower right")
            self.canvas.refresh()

            D, thm, _ = r.max_directivity(45)
            Zemf = F.dipole_input_impedance(L, a)
            bal = r.radiated_power(45) / max(r.input_power(), 1e-18)
            self.readout.setText(
                f"<b>Zin (MoM):</b> {r.Zin.real:.1f} {'+' if r.Zin.imag >= 0 else '−'} j{abs(r.Zin.imag):.1f} Ω<br>"
                f"<b>Zin (induced EMF):</b> {Zemf.real:.1f} {'+' if Zemf.imag >= 0 else '−'} j{abs(Zemf.imag):.1f} Ω<br>"
                f"<b>D₀:</b> {10*np.log10(D):.2f} dBi " + tr("στο", "at") + f" θ={np.degrees(thm):.0f}°<br>"
                f"<b>{tr('Συντονισμοί (X=0)', 'Resonances (X=0)')}:</b> "
                + ", ".join(f"{x:.3f}λ" for x in res_L[:4]) + "<br>"
                f"<b>{tr('Τμήματα', 'Segments')}:</b> {len(r.nodes[0]) + 1} · Δz/a = {r.delta[0]/a:.1f}<br>"
                f"<span style='color:{theme.TEXT_DIM}'>P_rad/P_in = {bal:.4f}</span>")
            return

        # --- Γενικός 3D Thin-Wire MoM ---
        ns3 = min(max(nseg, 16), 36)
        if gmode == 1:
            r = mom.v_dipole_3d(L, self.apex.value(), ns3, max(a, 0.001))
        elif gmode == 2:
            r = mom.monopole_ground_3d(max(L / 2.0, 0.08), ns3, max(a, 0.001))
        elif gmode == 3:
            r = mom.folded_dipole_3d(L, 0.02, min(ns3, 24), max(a, 0.001))
        else:
            r = mom.circular_loop_3d(max(L, 0.2), ns3, max(a, 0.001))
        self._res = r

        # 1) Πραγματικό ρεύμα |I(s)| κατά μήκος των τμημάτων
        s_arc = np.cumsum(r.seg_len) - 0.5 * r.seg_len
        Im = np.abs(r.I_seg)
        Im_n = Im / max(Im.max(), 1e-12)
        ax1.plot(s_arc, Im_n, color=theme.ACCENT, lw=2.2, label="|I(s)|")
        ax1.fill_between(s_arc, 0, Im_n, color=theme.ACCENT, alpha=0.18)
        ax1.set_xlabel(tr("Μήκος σύρματος s / λ", "Wire arc length s / λ"))
        ax1.set_ylabel(tr("|I| κανονικοπ.", "|I| normalized"))
        ax1.set_title(tr("3D Κατανομή ρεύματος (MoM)", "3D Current distribution (MoM)"),
                      color=theme.TEXT, fontsize=10)
        ax1.grid(color=theme.GRID, alpha=0.3)

        # 2) Προβολή γεωμετρίας + ένταση ρεύματος (χρωματικός κώδικας)
        x_ax = 0; y_ax = 1 if gmode == 4 else 2
        for k, (i1, i2) in enumerate(r.segs):
            p1, p2 = r.pts[i1], r.pts[i2]
            col = theme.ACCENT if Im_n[k] > 0.5 else theme.ACCENT2
            ax2.plot([p1[x_ax], p2[x_ax]], [p1[y_ax], p2[y_ax]], color=col, lw=2.0 + 3.0 * Im_n[k])
        fp = r.pts[r.segs[r.basis_pairs[r.feed_idx][0], 1]]
        ax2.scatter([fp[x_ax]], [fp[y_ax]], color=theme.ACCENT3, s=65, zorder=6, label="Feed")
        if r.ground_half:
            ax2.axhline(0, color=theme.GROUND, lw=2.5, ls="--", label="PEC")
        ax2.set_aspect("equal", adjustable="datalim")
        ax2.set_xlabel("x / λ"); ax2.set_ylabel("y / λ" if y_ax == 1 else "z / λ")
        ax2.set_title(tr("Γεωμετρία & |I| ανά τμήμα", "Geometry & segment |I|"), color=theme.TEXT, fontsize=10)
        ax2.grid(color=theme.GRID, alpha=0.25); theme.legend(ax2, loc="upper right")

        # 3) Πολικό διάγραμμα E-επιπέδου (φ=0) & H-επιπέδου
        th = np.linspace(0, np.pi, 181)
        U_e1 = r.intensity(th, np.zeros_like(th))
        U_e2 = r.intensity(th, np.full_like(th, np.pi))
        Um = max(U_e1.max(), U_e2.max(), 1e-18)
        E_full = np.sqrt(np.concatenate([U_e1, U_e2[::-1]]) / Um)
        ang = np.concatenate([th, th + np.pi])
        ax3.plot(ang, E_full, color=theme.ACCENT, lw=2.2, label="x–z (φ=0/π)")
        theme.fill(ax3, ang, E_full, color=theme.ACCENT, alpha=0.18)
        theme.style_polar(ax3, tr("Διάγραμμα |E| (3D MoM)", "|E| pattern (3D MoM)"), 1.05)
        theme.legend(ax3, loc="lower right")
        self.canvas.refresh()

        D, thm, phm = r.max_directivity(37)
        self.readout.setText(
            f"<b>{tr('Τύπος', 'Type')}:</b> {tr(*self.GEOMS[gmode])}<br>"
            f"<b>Zin (3D MoM):</b> {r.Zin.real:.1f} {'+' if r.Zin.imag >= 0 else '−'} j{abs(r.Zin.imag):.1f} Ω<br>"
            f"<b>D₀:</b> {10*np.log10(D):.2f} dBi (θ={np.degrees(thm):.0f}°, φ={np.degrees(phm):.0f}°)<br>"
            f"<b>{tr('Τμήματα', 'Segments')}:</b> {len(r.segs)} · <b>{tr('Βάσεις', 'Bases')}:</b> {len(r.coeffs)}")
