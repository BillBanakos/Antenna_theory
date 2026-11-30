"""
Κεφ. 12.8 — Σχισμοκεραία & Αρχή Babinet–Booker (Balanis §12.8):
Συμπληρωματικό δίπολο ↔ σχισμή σε μεταλλική πλάκα:
  • Αντιστροφή εμπέδησης: Z_slot = η₀² / (4 · Z_dipole)  (λ/2 ⇒ ~485 Ω!)
  • Ανταλλαγή πεδίων E ↔ H (η πόλωση στρέφεται κατά 90°)
"""

import numpy as np

from ..core.mpl_canvas import (MplCanvas, ModulePage, StyledNavToolbar, fslider, combo, Debounce)
from ..core import theme, mom, formulas as F
from ..core.i18n import tr

RADII = [0.001, 0.0025, 0.005, 0.01]


class SlotBabinet(ModulePage):
    TITLE = ("Κεφ. 12.8 · Σχισμοκεραία & Αρχή Babinet–Booker",
             "Ch. 12.8 · Slot antenna & Babinet–Booker principle")
    SUBTITLE = ("Μια σχισμή μήκους l σε άπειρο μεταλλικό φύλλο είναι το ηλεκτρομαγνητικό «αρνητικό» "
                "ενός διπόλου: Z_s · Z_d = η₀² / 4 ≈ (188.4 Ω)² και τα πεδία E, H ανταλλάσσονται!",
                "A slot of length l in a metal sheet is the EM complement of a dipole: "
                "Z_s · Z_d = η₀² / 4 ≈ (188.4 Ω)² and the E, H polarizations swap!")

    def build_controls(self, form):
        self._sweep_key = None
        self.deb = Debounce(self.update_plot, 110)
        self.L = fslider(form, tr("Μήκος l/λ:", "Length l/λ:"), 0.20, 1.50, 0.48, 3, " λ", self.deb, 260)
        self.rad = combo(form, tr("Ισοδύναμη ακτίνα a/λ (πλάτος w=4a):", "Equiv. radius a/λ (width w=4a):"),
                         [f"{r:g} (w={4*r:g}λ)" for r in RADII], self.deb, index=1)
        self.readout = theme.readout_label()
        form.addRow(self.readout)
        self.add_theory(tr(
            "• <b>Εξίσωση Booker:</b> Z_s = η₀² / (4 Z_d) = 35476 / Z_d (Ω).<br>"
            "• Στον συντονισμό (Z_d ≈ 73 Ω) ⇒ Z_s ≈ 486 Ω (υψηλή αντίσταση — ιδανική για κυματοδηγούς!).<br>"
            "• Επαγωγικό δίπολο (+jX) ⇔ Χωρητική σχισμή (−jX) και αντίστροφα.<br>"
            "• Αν η σχισμή έχει κοιλότητα από πίσω (ακτινοβολεί μόνο από 1 πλευρά): Z_s,1side = 2·Z_s.",
            "• <b>Booker's relation:</b> Z_s = η₀² / (4 Z_d) = 35476 / Z_d (Ω).<br>"
            "• At resonance (Z_d ≈ 73 Ω) ⇒ Z_s ≈ 486 Ω (high impedance — ideal for waveguide arrays!).<br>"
            "• Inductive dipole (+jX) ⇔ Capacitive slot (−jX) and vice versa.<br>"
            "• Cavity-backed (one-sided) slot doubles radiation impedance: Z_s,1side = 2·Z_s."))

    def build_canvas(self):
        self.canvas = MplCanvas(nrows=1, ncols=3, projection=[None, None, "polar"], figsize=(11.2, 4.8))
        self.canvas_container.addWidget(StyledNavToolbar(self.canvas, self))
        self.canvas_container.addWidget(self.canvas)

    def _sweep(self, a):
        if a != self._sweep_key:
            Ls = np.linspace(0.22, 1.45, 50)
            Zd = np.array([mom.solve_dipole(x, a, 20).Zin for x in Ls])
            Zs = np.array([F.babinet_slot_impedance(z) for z in Zd])
            self._sweep_data = (Ls, Zd, Zs)
            self._sweep_key = a
        return self._sweep_data

    def update_plot(self):
        if not hasattr(self, "canvas"):
            return
        L = self.L.value(); a = RADII[self.rad.currentIndex()]
        r = mom.solve_dipole(L, a, 24)
        Zd = r.Zin
        Zs = F.babinet_slot_impedance(Zd)
        Ls, Zds, Zss = self._sweep(a)

        ax1, ax2, ax3 = self.canvas.axes
        ax1.clear(); ax2.clear(); ax3.clear()

        # 1) Δίπολο Z_d(l)
        ax1.plot(Ls, np.clip(Zds.real, 0, 1200), color=theme.ACCENT, lw=2, label="R_d")
        ax1.plot(Ls, np.clip(Zds.imag, -800, 800), color=theme.ACCENT4, lw=2, label="X_d")
        ax1.axvline(L, color=theme.ACCENT2, lw=1.2); ax1.axhline(0, color=theme.GRID)
        ax1.set_ylim(-600, 1000)
        ax1.set_xlabel("l / λ"); ax1.set_ylabel("Ω")
        ax1.set_title(tr("Δίπολο Z_d (MoM)", "Dipole Z_d (MoM)"), color=theme.TEXT, fontsize=10)
        ax1.grid(color=theme.GRID, alpha=0.3); theme.legend(ax1, loc="upper left")

        # 2) Συμπληρωματική σχισμή Z_s(l)
        ax2.plot(Ls, np.clip(Zss.real, 0, 1200), color=theme.ACCENT2, lw=2, label="R_s")
        ax2.plot(Ls, np.clip(Zss.imag, -800, 800), color=theme.ACCENT3, lw=2, label="X_s")
        ax2.axvline(L, color=theme.ACCENT, lw=1.2); ax2.axhline(0, color=theme.GRID)
        ax2.set_ylim(-600, 1000)
        ax2.set_xlabel("l / λ"); ax2.set_ylabel("Ω")
        ax2.set_title(tr("Σχισμή Z_s = η₀² / (4 Z_d)", "Slot Z_s = η₀² / (4 Z_d)"), color=theme.TEXT, fontsize=10)
        ax2.grid(color=theme.GRID, alpha=0.3); theme.legend(ax2, loc="upper right")

        # 3) Διάγραμμα (ίδιο σχήμα |E_slot| = |H_dipole|, ανταλλαγή E ↔ H)
        th = np.linspace(0, np.pi, 361)
        S = np.abs(r.radiation_vector(th, 0.0)); S = S / max(S.max(), 1e-12)
        full = np.concatenate([th, th + np.pi])
        ax3.plot(full, np.concatenate([S, S[::-1]]), color=theme.ACCENT2, lw=2.2, label="|E_slot| (H-pol)")
        theme.fill(ax3, full, np.concatenate([S, S[::-1]]), color=theme.ACCENT2, alpha=0.2)
        theme.style_polar(ax3, tr("Διάγραμμα (E ↔ H)", "Pattern (E ↔ H swap)"), 1.05)
        theme.legend(ax3, loc="lower right")
        self.canvas.refresh()

        self.readout.setText(
            f"<b>Z_dipole:</b> {Zd.real:.1f} {'+' if Zd.imag >= 0 else '−'} j{abs(Zd.imag):.1f} Ω<br>"
            f"<b>Z_slot (2-side):</b> {Zs.real:.1f} {'+' if Zs.imag >= 0 else '−'} j{abs(Zs.imag):.1f} Ω<br>"
            f"<b>Z_slot (cavity 1-side):</b> {2*Zs.real:.1f} {'+' if Zs.imag >= 0 else '−'} j{abs(2*Zs.imag):.1f} Ω<br>"
            f"<b>√(Z_d·Z_s):</b> {abs(np.sqrt(Zd * Zs)):.2f} Ω (η₀/2 = {F.ETA0/2:.2f} Ω)")
