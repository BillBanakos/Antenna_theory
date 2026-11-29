"""
Κεφ. 4/8 — MoM (Galerkin, τμηματικά ημιτονοειδείς βάσεις): το ΠΡΑΓΜΑΤΙΚΟ ρεύμα
ενός διπόλου πεπερασμένου πάχους, σύγκριση με την ημιτονοειδή υπόθεση,
μιγαδική Zin (R + jX) και μήκος συντονισμού συναρτήσει του πάχους.
"""

import numpy as np

from ..core.mpl_canvas import (MplCanvas, ModulePage, StyledNavToolbar, fslider, combo,
                               ispin, Debounce)
from ..core import theme, mom
from ..core import formulas as F
from ..core.i18n import tr

RADII = [0.0005, 0.001, 0.0025, 0.005, 0.01]


class MoMDipole(ModulePage):
    TITLE = ("Κεφ. 4/8 · MoM — Πραγματικό ρεύμα & εμπέδηση διπόλου",
             "Ch. 4/8 · MoM — True current & dipole impedance")
    SUBTITLE = ("Η θεωρία υποθέτει I(z)=I₀·sin[k(l/2−|z|)]. Εδώ λύνουμε την ολοκληρωτική "
                "εξίσωση (Galerkin PWS, όπως ο NEC) και βλέπουμε πότε η υπόθεση αποτυγχάνει.",
                "Theory assumes I(z)=I₀·sin[k(l/2−|z|)]. Here we solve the integral equation "
                "(Galerkin PWS, as in NEC) and see where the assumption breaks down.")

    def build_controls(self, form):
        self._sweep_key = None
        self.deb = Debounce(self.update_plot, 120)
        self.L = fslider(form, tr("Μήκος l/λ:", "Length l/λ:"), 0.1, 2.0, 0.5, 3,
                         suffix=" λ", on_change=self.deb, steps=380)
        self.rad = combo(form, tr("Ακτίνα σύρματος a/λ:", "Wire radius a/λ:"),
                         [f"{r:g}" for r in RADII], self.deb, index=1)
        self.nseg = ispin(form, tr("Τμήματα MoM:", "MoM segments:"), 6, 80, 40, self.deb)
        self.readout = theme.readout_label()
        form.addRow(self.readout)
        self.add_theory(tr(
            "• Λ/2 με a→0: Zin→73+j42.5 Ω (induced EMF). Το πεπερασμένο πάχος αυξάνει το R "
            "και μετακινεί τον συντονισμό στο ~0.47–0.48λ.<br>"
            "• Για l=λ η ημιτονοειδής υπόθεση δίνει Rin=∞· το MoM δίνει πεπερασμένη (μεγάλη) τιμή "
            "γιατί το ρεύμα στην τροφοδοσία δεν μηδενίζεται.<br>"
            "• Κανόνας λεπτού σύρματος: Δz ≥ 4a — τα τμήματα περιορίζονται αυτόματα.",
            "• λ/2 with a→0: Zin→73+j42.5 Ω (induced EMF). Finite thickness raises R and moves "
            "resonance to ~0.47–0.48λ.<br>"
            "• For l=λ the sinusoidal assumption gives Rin=∞; MoM gives a finite (large) value "
            "because the feed current does not vanish.<br>"
            "• Thin-wire rule: Δz ≥ 4a — segments are capped automatically."))
        self.add_export_button(self._export)

    def _export(self):
        r = self._res
        z, I = r.z[0], r.I[0]
        return ["z_over_lambda", "I_real", "I_imag"], list(zip(z, I.real, I.imag))

    def build_canvas(self):
        self.canvas = MplCanvas(nrows=1, ncols=3, projection=[None, None, "polar"],
                                figsize=(11, 4.8))
        self.canvas_container.addWidget(StyledNavToolbar(self.canvas, self))
        self.canvas_container.addWidget(self.canvas)

    def _sweep(self, a, nseg):
        key = (a, nseg)
        if key != self._sweep_key:
            Ls = np.linspace(0.15, 1.9, 70)
            Z = np.array([mom.solve_dipole(L, a, nseg).Zin for L in Ls])
            Ze = np.array([F.dipole_input_impedance(L, a) for L in Ls])
            self._sweep_data = (Ls, Z, Ze)
            self._sweep_key = key
        return self._sweep_data

    def update_plot(self):
        if not hasattr(self, "canvas"):
            return
        L = self.L.value()
        a = RADII[self.rad.currentIndex()]
        nseg = self.nseg.value()
        r = mom.solve_dipole(L, a, nseg)
        self._res = r
        z, I = r.z[0], r.I[0]
        ax1, ax2, ax3 = self.canvas.axes
        for ax in (ax1, ax2):
            ax.clear()

        # --- 1) ρεύμα ---
        Imax = np.abs(I).max()
        Is = np.abs(mom.sinusoidal_current(z, L))
        Is = Is / max(Is.max(), 1e-12)
        ax1.plot(np.abs(I) / Imax, z, color=theme.ACCENT, lw=2.2, label="|I| MoM")
        ax1.plot(Is, z, "--", color=theme.ACCENT2, lw=1.6, label=tr("ημιτονοειδής", "sinusoidal"))
        ph = np.degrees(np.angle(I / I[len(I) // 2]))
        ax1b = ax1.twiny()
        ax1b.plot(ph, z, ":", color=theme.ACCENT3, lw=1.2)
        ax1b.set_xlabel(tr("φάση ρεύματος (°)", "current phase (°)"), color=theme.ACCENT3, fontsize=8)
        ax1b.tick_params(colors=theme.ACCENT3, labelsize=7)
        ax1.set_ylabel("z / λ"); ax1.set_xlabel(tr("|I| κανονικοπ.", "|I| normalized"))
        ax1.set_title(tr("Κατανομή ρεύματος", "Current distribution"), color=theme.TEXT, fontsize=10)
        ax1.axhline(0, color=theme.GRID, lw=0.8)
        theme.legend(ax1, loc="lower right")
        ax1.grid(color=theme.GRID, alpha=0.3)

        # --- 2) Zin(l) ---
        Ls, Zs, Ze = self._sweep(a, min(nseg, 30))
        ax2.plot(Ls, np.clip(Zs.real, -50, 1500), color=theme.ACCENT, lw=2, label="R MoM")
        ax2.plot(Ls, np.clip(Zs.imag, -1000, 1000), color=theme.ACCENT4, lw=2, label="X MoM")
        ax2.plot(Ls, np.clip(Ze.real, -50, 1500), "--", color=theme.ACCENT, lw=1, alpha=0.7,
                 label="R EMF")
        ax2.plot(Ls, np.clip(Ze.imag, -1000, 1000), "--", color=theme.ACCENT4, lw=1, alpha=0.7,
                 label="X EMF")
        ax2.axvline(L, color=theme.ACCENT2, lw=1.2)
        ax2.axhline(0, color=theme.GRID)
        ax2.set_ylim(-800, 1500)
        ax2.set_xlabel("l / λ"); ax2.set_ylabel("Ω")
        ax2.set_title(tr("Zin = R + jX συναρτήσει μήκους", "Zin = R + jX vs length"),
                      color=theme.TEXT, fontsize=10)
        theme.legend(ax2, loc="upper left", ncol=2)
        ax2.grid(color=theme.GRID, alpha=0.3)
        # συντονισμοί (X=0 με θετική κλίση ⇒ σειριακός)
        sgn = np.sign(Zs.imag)
        res_L = [Ls[i] - Zs.imag[i] * (Ls[i + 1] - Ls[i]) / (Zs.imag[i + 1] - Zs.imag[i])
                 for i in range(len(Ls) - 1) if sgn[i] != sgn[i + 1]]

        # --- 3) διάγραμμα ---
        ax3.clear()
        th = np.linspace(0, np.pi, 361)
        S = np.abs(r.radiation_vector(th, 0.0))
        S = S / max(S.max(), 1e-12)
        Fi = F.finite_dipole_pattern(th, L)
        Fi = Fi / max(Fi.max(), 1e-12)
        full = np.concatenate([th, th + np.pi])
        ax3.plot(full, np.concatenate([S, S[::-1]]), color=theme.ACCENT, lw=2, label="MoM")
        ax3.plot(full, np.concatenate([Fi, Fi[::-1]]), "--", color=theme.ACCENT2, lw=1.4,
                 label=tr("θεωρία", "theory"))
        theme.style_polar(ax3, tr("Διάγραμμα |E| (E-επίπεδο)", "|E| pattern (E-plane)"), 1.05)
        theme.legend(ax3, loc="lower right")
        self.canvas.refresh()

        D, thm, _ = r.max_directivity(61)
        Zemf = F.dipole_input_impedance(L, a)
        bal = r.radiated_power() / r.input_power()
        self.readout.setText(
            f"<b>Zin (MoM):</b> {r.Zin.real:.1f} {'+' if r.Zin.imag >= 0 else '−'} j{abs(r.Zin.imag):.1f} Ω<br>"
            f"<b>Zin (induced EMF):</b> {Zemf.real:.1f} {'+' if Zemf.imag >= 0 else '−'} j{abs(Zemf.imag):.1f} Ω<br>"
            f"<b>D₀:</b> {10*np.log10(D):.2f} dBi " + tr("στο", "at") + f" θ={np.degrees(thm):.0f}°<br>"
            f"<b>{tr('Συντονισμοί (X=0)', 'Resonances (X=0)')}:</b> "
            + ", ".join(f"{x:.3f}λ" for x in res_L[:4]) + "<br>"
            f"<b>{tr('Τμήματα', 'Segments')}:</b> {len(r.nodes[0]) + 1} · Δz/a = {r.delta[0]/a:.1f}<br>"
            f"<span style='color:{theme.TEXT_DIM}'>P_rad/P_in = {bal:.4f} "
            + tr("(διατήρηση ενέργειας)", "(energy conservation)") + "</span>")
