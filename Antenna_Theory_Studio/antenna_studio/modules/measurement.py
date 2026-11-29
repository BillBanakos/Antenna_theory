"""
Εργαστήριο — Μέτρηση vs θεωρία: φόρτωση S11 (Touchstone .s1p/.s2p από VNA) και
μετρημένου διαγράμματος (CSV), σύγκριση με το θεωρητικό μοντέλο.
• S11: συχνότητα συντονισμού, BW(−10 dB), προσαρμογή RLC (f0, Q, R), σύγκριση
  με την πρόβλεψη του μοντέλου γραμμής μεταφοράς για patch (εr, h, L, W).
• Διάγραμμα: επικάλυψη με θεωρητικό (δίπολο, cosⁿ, ομοιόμορφη διάταξη), HPBW, RMS σφάλμα.
"""

import os
import numpy as np
from PySide6.QtWidgets import QFileDialog

from ..core.mpl_canvas import (MplCanvas, ModulePage, StyledNavToolbar, button, combo, dspin, ispin)
from ..core import theme
from ..core import touchstone as TS
from ..core import matching as M
from ..core import formulas as F
from ..core.i18n import tr

EXAMPLES = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "examples")


def demo_s11(seed=1):
    """Συνθετικό S11 patch (παράλληλο RLC + καλώδιο + θόρυβος) — ΔΕΝ είναι πραγματική μέτρηση."""
    rng = np.random.default_rng(seed)
    f = np.linspace(2.2e9, 2.7e9, 501)
    Z = M.parallel_rlc(f, 58.0, 2.428e9, 32.0) + 1j * 2 * np.pi * f * 0.4e-9
    G = M.gamma(Z, 50) * np.exp(-1j * 2 * np.pi * f * 2 * 0.05 / 2.0e8)
    G = G + (rng.normal(0, 0.004, f.size) + 1j * rng.normal(0, 0.004, f.size))
    return f, G


def demo_pattern(seed=2):
    """Συνθετικό διάγραμμα δίπολου λ/2 με θόρυβο και ασυμμετρία καλωδίου."""
    rng = np.random.default_rng(seed)
    th = np.radians(np.arange(0, 361, 2.0))
    p = F.finite_dipole_pattern(np.abs(((th + np.pi) % (2 * np.pi)) - np.pi), 0.5) ** 2
    p = p * (1 + 0.15 * np.cos(th + 0.6))
    db = 10 * np.log10(np.maximum(p / p.max(), 10 ** (-3.5))) + rng.normal(0, 0.6, th.size)
    return th, db - db.max()


class MeasurementCompare(ModulePage):
    TITLE = ("Εργαστήριο · Μέτρηση vs θεωρία (S11 & διάγραμμα)", "Lab · Measurement vs theory (S11 & pattern)")
    SUBTITLE = ("Φόρτωσε δεδομένα VNA (.s1p/.s2p) ή μετρημένο διάγραμμα (CSV: γωνία, dB) και σύγκρινέ τα με το μοντέλο. "
                "Τα «demo» δεδομένα είναι συνθετικά, για εξάσκηση.",
                "Load VNA data (.s1p/.s2p) or a measured pattern (CSV: angle, dB) and compare with the model. "
                "The “demo” data are synthetic, for practice.")

    def build_controls(self, form):
        u = self.update_plot
        button(form, tr("📂 Φόρτωση S11 (.s1p/.s2p)…", "📂 Load S11 (.s1p/.s2p)…"), self._load_s11)
        button(form, tr("📂 Φόρτωση διαγράμματος (CSV)…", "📂 Load pattern (CSV)…"), self._load_pat)
        button(form, tr("Demo δεδομένα (συνθετικά)", "Demo data (synthetic)"), self._demo, secondary=True)
        form.addRow(theme.hline())
        form.addRow(theme.body("<b>" + tr("Μοντέλο patch για σύγκριση", "Patch model for comparison") + "</b>"))
        self.er = dspin(form, "εr:", 1, 15, 4.4, 0.05, 2, "", u)
        self.h = dspin(form, "h:", 0.1, 10, 1.6, 0.01, 3, " mm", u)
        self.W = dspin(form, "W:", 1, 200, 37.2, 0.1, 2, " mm", u)
        self.L = dspin(form, "L:", 1, 200, 28.8, 0.1, 2, " mm", u)
        form.addRow(theme.hline())
        self.model = combo(form, tr("Θεωρητικό διάγραμμα:", "Theoretical pattern:"),
                           [tr("Δίπολο l/λ", "Dipole l/λ"), "cosⁿθ", tr("Ομοιόμορφη N, d", "Uniform N, d")], u)
        self.p1 = dspin(form, tr("l/λ ή n ή N:", "l/λ or n or N:"), 0.1, 64, 0.5, 0.05, 2, "", u)
        self.p2 = dspin(form, tr("d/λ (διάταξη):", "d/λ (array):"), 0.1, 2, 0.5, 0.05, 2, "", u)
        self.off = dspin(form, tr("Μετατόπιση γωνίας:", "Angle offset:"), -180, 180, 0, 1, 0, "°", u)
        self.readout = theme.readout_label(); form.addRow(self.readout)
        self.s11 = None; self.pat = None
        self._demo()

    def build_canvas(self):
        self.canvas = MplCanvas(nrows=1, ncols=3, projection=[None, None, "polar"], figsize=(11, 4.8))
        self.canvas_container.addWidget(StyledNavToolbar(self.canvas, self))
        self.canvas_container.addWidget(self.canvas)

    def _demo(self):
        f, G = demo_s11()
        self.s11 = dict(freq=f, s11=G, name="demo_patch (synthetic)")
        th, db = demo_pattern()
        self.pat = dict(th=th, db=db, name="demo_dipole (synthetic)")
        self.update_plot()

    def _load_s11(self):
        path, _ = QFileDialog.getOpenFileName(self, "Touchstone", EXAMPLES, "Touchstone (*.s1p *.s2p *.S1P *.S2P)")
        if path:
            d = TS.read_touchstone(path)
            self.s11 = dict(freq=d["freq"], s11=d["s11"], name=os.path.basename(path))
            self.update_plot()

    def _load_pat(self):
        path, _ = QFileDialog.getOpenFileName(self, "CSV", EXAMPLES, "CSV/TXT (*.csv *.txt *.tsv)")
        if path:
            th, db = TS.read_pattern_csv(path)
            self.pat = dict(th=th, db=db, name=os.path.basename(path))
            self.update_plot()

    def _theory(self, th):
        k = self.model.currentIndex(); a = self.p1.value()
        t = np.abs(((th + np.pi) % (2 * np.pi)) - np.pi)
        if k == 0:
            p = F.finite_dipole_pattern(t, a) ** 2
        elif k == 1:
            p = np.where(t <= np.pi / 2, np.cos(t) ** a, 0.0)
        else:
            p = F.array_factor_uniform(t, max(int(a), 1), self.p2.value(), 0.0) ** 2
        return 10 * np.log10(np.maximum(p / p.max(), 1e-4))

    def update_plot(self):
        if not hasattr(self, "canvas") or self.s11 is None:
            return
        ax1, ax2, ax3 = self.canvas.axes
        for a in (ax1, ax2, ax3):
            a.clear()
        f, G = self.s11["freq"], self.s11["s11"]
        S = 20 * np.log10(np.maximum(np.abs(G), 1e-6))
        i0 = int(np.argmin(S)); fr = f[i0]
        bw, lo, hi = M.bandwidth(f, G, -10)
        # προσαρμογή συντονιστή (RLC + επαγωγή τροφοδοσίας + καθυστέρηση καλωδίου), με cache
        key = id(self.s11)
        if getattr(self, "_fit_key", None) != key:
            self._fit = TS.fit_resonator(f, G, 50.0)
            self._fit_key = key
        fit = self._fit
        # πρόβλεψη μοντέλου patch
        W, L, h, er = self.W.value() / 1e3, self.L.value() / 1e3, self.h.value() / 1e3, self.er.value()
        ere = F.eps_reff(er, W, h); dL = F.delta_L(ere, W, h)
        f_model = F.C0 / (2 * (L + 2 * dL) * np.sqrt(ere))
        ax1.plot(f / 1e9, S, color=theme.ACCENT, lw=1.8, label=tr("μέτρηση", "measured"))
        ax1.plot(f / 1e9, 20 * np.log10(np.abs(fit["model"](f)) + 1e-9), "--", color=theme.ACCENT2, lw=1.3,
                 label=tr("προσαρμογή μοντέλου", "model fit"))
        ax1.axhline(-10, color=theme.TEXT_DIM, ls=":")
        ax1.axvline(f_model / 1e9, color=theme.ACCENT3, lw=1.2, label=tr("μοντέλο patch", "patch model"))
        ax1.set_xlabel("f (GHz)"); ax1.set_ylabel("|S11| (dB)")
        ax1.set_title(self.s11["name"], color=theme.TEXT, fontsize=9)
        ax1.grid(color=theme.GRID, alpha=0.3); theme.legend(ax1, loc="lower left")
        M.smith_grid(ax2, color=theme.GRID, text_color=theme.TEXT_DIM, labels=False)
        ax2.plot(G.real, G.imag, color=theme.ACCENT, lw=1.6)
        ax2.scatter([G[i0].real], [G[i0].imag], color=theme.ACCENT3, zorder=5)
        ax2.set_title("S11 — Smith", color=theme.TEXT, fontsize=9)

        txt = (f"<b>f_res:</b> {fr/1e9:.4f} GHz &nbsp; <b>|S11|min:</b> {S[i0]:.1f} dB<br>"
               f"<b>BW(−10 dB):</b> {100*bw:.2f} %" + (f" ({(hi-lo)/1e6:.1f} MHz)" if lo else "") + "<br>"
               f"<b>RLC:</b> f₀={fit['f0']/1e9:.4f} GHz, Q={fit['Q']:.1f}, R={fit['R']:.1f} Ω<br>"
               f"<b>L_s, τ:</b> {fit['Ls']*1e9:.2f} nH, {fit['tau']*1e9:.3f} ns · RMS {fit['rms']:.4f}<br>"
               f"<b>{tr('Μοντέλο patch', 'Patch model')}:</b> f_r={f_model/1e9:.4f} GHz "
               f"({100*(f_model/fr-1):+.2f}% {tr('vs μέτρηση', 'vs measured')})<br>")
        if self.pat is not None:
            th = self.pat["th"] + np.radians(self.off.value())
            dbm = self.pat["db"]
            dbt = self._theory(th)
            ax3.plot(th, np.clip(dbm, -35, 0) + 35, color=theme.ACCENT, lw=1.6, label=tr("μέτρηση", "measured"))
            ax3.plot(th, np.clip(dbt, -35, 0) + 35, "--", color=theme.ACCENT2, lw=1.4, label=tr("θεωρία", "theory"))
            theme.style_polar(ax3, self.pat["name"] + " (dB+35)", 36)
            theme.legend(ax3, loc="lower right")
            m = dbt > -20
            rms = np.sqrt(np.mean((dbm[m] - dbt[m]) ** 2)) if m.any() else float("nan")
            above = np.degrees(self.pat["th"][dbm >= -3])
            txt += (f"<b>{tr('Διάγραμμα', 'Pattern')}:</b> RMS {tr('σφάλμα', 'error')} (>−20 dB) = {rms:.2f} dB<br>"
                    f"<b>{tr('Γωνίες εντός −3 dB', 'Angles within −3 dB')}:</b> {len(above)} "
                    f"{tr('δείγματα', 'samples')}")
        self.canvas.refresh()
        self.readout.setText(txt)
