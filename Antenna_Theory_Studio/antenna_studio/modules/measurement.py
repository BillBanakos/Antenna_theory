"""
Εργαστήριο — Μέτρηση vs θεωρία (VNA .s1p/.s2p, Time-Domain Gating IFFT & διάγραμμα CSV):
  • Πλήρης υποστήριξη 2-port .s2p (S11, S21, S12, S22) & εξαγωγή κέρδους 2 κεραιών (Friis)
  • Time-Domain Reflectometry & Gating (IFFT του S11) για οπτικοποίηση καλωδίου/ανακλάσεων
  • Μη-γραμμική προσαρμογή RLC + επαγωγή τροφοδοσίας + καθυστέρηση καλωδίου
  • Σύγκριση μετρημένου διαγράμματος CSV με θεωρητικό μοντέλο (HPBW, RMS σφάλμα)
"""

import os
import numpy as np
from PySide6.QtWidgets import QFileDialog

from ..core.mpl_canvas import (MplCanvas, ModulePage, StyledNavToolbar, button_row, combo,
                               dspin, check, set_row_visible)
from ..core import theme
from ..core import touchstone as TS
from ..core import matching as M
from ..core import formulas as F
from ..core.i18n import tr

EXAMPLES = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "examples")


def demo_s11(seed=1):
    """Συνθετικό 2-port S-parameter patch + ζεύξη S21 (με καλώδιο + θόρυβο)."""
    rng = np.random.default_rng(seed)
    f = np.linspace(2.2e9, 2.7e9, 501)
    Z = M.parallel_rlc(f, 58.0, 2.428e9, 32.0) + 1j * 2 * np.pi * f * 0.4e-9
    G = M.gamma(Z, 50) * np.exp(-1j * 2 * np.pi * f * 0.5e-9)
    # Πρόσθεσε μια ασθενή ανάκλαση δωματίου στα 4.5 ns για επίδειξη Time-Domain Gating!
    G = G + 0.04 * np.exp(-1j * 2 * np.pi * f * 4.5e-9)
    G = G + (rng.normal(0, 0.004, f.size) + 1j * rng.normal(0, 0.004, f.size))
    return f, G


def demo_s2p(seed=1):
    f, s11 = demo_s11(seed)
    rng = np.random.default_rng(seed + 10)
    lam = F.C0 / f
    R = 1.5  # 1.5 m απόσταση μεταξύ 2 όμοιων patch (~6 dBi)
    G_ant = 10 ** (6.0 / 10.0) * (1.0 - np.abs(s11) ** 2)
    s21_mag = G_ant * (lam / (4 * np.pi * R))
    s21 = s21_mag * np.exp(-1j * 2 * np.pi * f * (R / F.C0)) + (rng.normal(0, 5e-4, f.size) + 1j * rng.normal(0, 5e-4, f.size))
    S = np.zeros((f.size, 2, 2), dtype=complex)
    S[:, 0, 0] = s11; S[:, 1, 1] = s11
    S[:, 1, 0] = s21; S[:, 0, 1] = s21
    return f, S


def demo_pattern(seed=2):
    rng = np.random.default_rng(seed)
    th = np.radians(np.arange(0, 361, 2.0))
    p = F.finite_dipole_pattern(np.abs(((th + np.pi) % (2 * np.pi)) - np.pi), 0.5) ** 2
    p = p * (1 + 0.15 * np.cos(th + 0.6))
    db = 10 * np.log10(np.maximum(p / p.max(), 10 ** (-3.5))) + rng.normal(0, 0.6, th.size)
    return th, db - db.max()


class MeasurementCompare(ModulePage):
    TITLE = ("Εργαστήριο · Μέτρηση vs θεωρία (VNA .s1p/.s2p, TDR Gating & CSV)",
             "Lab · Measurement vs theory (VNA .s1p/.s2p, TDR Gating & CSV)")
    SUBTITLE = ("Φόρτωσε δεδομένα VNA (.s1p/.s2p) ή διάγραμμα CSV: ανάλυση S11/S21, Time-Domain Gating (IFFT) "
                "για αφαίρεση ανακλάσεων δωματίου και εξαγωγή κέρδους 2 κεραιών!",
                "Load VNA data (.s1p/.s2p) or a pattern CSV: S11/S21 analysis, Time-Domain Gating (IFFT) "
                "to strip room reflections, and 2-antenna Friis gain extraction!")

    def build_controls(self, form):
        u = self.update_plot
        button_row(form, [
            (tr("📂 VNA", "📂 VNA"), self._load_s11, False),
            (tr("📂 CSV", "📂 CSV"), self._load_pat, True),
            ("Demo", self._demo, True),
        ])
        self.view_mode = combo(form, tr("Δεύτερο γράφημα:", "Second plot:"),
                               [tr("Smith chart (S11)", "Smith chart (S11)"),
                                tr("Time-Domain TDR & Gating (IFFT)", "Time-Domain TDR & Gating (IFFT)"),
                                tr("S21 & Κέρδος 2 κεραιών (2-port)", "S21 & 2-Antenna Gain (2-port)")], u)
        self.use_gate = check(form, tr("Ενεργοποίηση Time-Domain Gate", "Enable Time-Domain Gate"), False, u)
        self.t_lo = dspin(form, tr("Πύλη t_min:", "Gate t_min:"), -10, 20, -1.0, 0.2, 2, " ns", u)
        self.t_hi = dspin(form, tr("Πύλη t_max:", "Gate t_max:"), -5, 30, 2.5, 0.2, 2, " ns", u)
        self.dist_m = dspin(form, tr("Απόσταση R (2 κεραιών):", "Distance R (2-antenna):"), 0.1, 20.0, 1.5, 0.1, 2, " m", u)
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
        self.canvas = MplCanvas(nrows=1, ncols=3, projection=[None, None, "polar"], figsize=(11.2, 4.8))
        self.canvas_container.addWidget(StyledNavToolbar(self.canvas, self))
        self.canvas_container.addWidget(self.canvas)

    def _demo(self):
        f, S = demo_s2p()
        self.s11 = dict(freq=f, s11=S[:, 0, 0], S=S, nports=2, name="demo_patch_2port (synthetic)")
        th, db = demo_pattern()
        self.pat = dict(th=th, db=db, name="demo_dipole (synthetic)")
        self.update_plot()

    def _load_s11(self):
        path, _ = QFileDialog.getOpenFileName(self, "Touchstone", EXAMPLES, "Touchstone (*.s1p *.s2p *.S1P *.S2P)")
        if path:
            d = TS.read_touchstone(path)
            self.s11 = dict(freq=d["freq"], s11=d["s11"], S=d["S"], nports=d["nports"],
                            name=os.path.basename(path))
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
        vm = self.view_mode.currentIndex()
        gated = self.use_gate.isChecked()
        cf = self.control_form
        show_gate_ctrls = (vm == 1) or gated
        set_row_visible(cf, self.use_gate, vm == 1 or gated)
        set_row_visible(cf, self.t_lo, show_gate_ctrls)
        set_row_visible(cf, self.t_hi, show_gate_ctrls)
        set_row_visible(cf, self.dist_m, vm == 2)
        set_row_visible(cf, self.p2, self.model.currentIndex() == 2)

        ax1, ax2, ax3 = self.canvas.axes
        for a in (ax1, ax2, ax3):
            a.clear()
        f = self.s11["freq"]
        G_raw = self.s11["s11"]
        G = TS.time_domain_gate(f, G_raw, self.t_lo.value(), self.t_hi.value()) if gated else G_raw
        S_db = 20 * np.log10(np.maximum(np.abs(G), 1e-6))
        i0 = int(np.argmin(S_db)); fr = f[i0]
        bw, lo, hi = M.bandwidth(f, G, -10)

        key = (id(self.s11), gated, round(self.t_lo.value(), 2), round(self.t_hi.value(), 2))
        if getattr(self, "_fit_key", None) != key:
            self._fit = TS.fit_resonator(f, G, 50.0)
            self._fit_key = key
        fit = self._fit

        W, L, h, er = self.W.value() / 1e3, self.L.value() / 1e3, self.h.value() / 1e3, self.er.value()
        ere = F.eps_reff(er, W, h); dL = F.delta_L(ere, W, h)
        f_model = F.C0 / (2 * (L + 2 * dL) * np.sqrt(ere))

        # --- 1) S11(f) ---
        if gated:
            ax1.plot(f / 1e9, 20 * np.log10(np.maximum(np.abs(G_raw), 1e-6)),
                     color=theme.TEXT_DIM, lw=1.0, alpha=0.6, label=tr("αρχικό S11", "raw S11"))
        ax1.plot(f / 1e9, S_db, color=theme.ACCENT, lw=1.8,
                 label=tr("gated S11", "gated S11") if gated else tr("μέτρηση", "measured"))
        ax1.plot(f / 1e9, 20 * np.log10(np.abs(fit["model"](f)) + 1e-9), "--", color=theme.ACCENT2, lw=1.3,
                 label=tr("RLC fit", "RLC fit"))
        ax1.axhline(-10, color=theme.TEXT_DIM, ls=":")
        ax1.axvline(f_model / 1e9, color=theme.ACCENT3, lw=1.2, label=tr("patch model", "patch model"))
        ax1.set_xlabel("f (GHz)"); ax1.set_ylabel("|S11| (dB)")
        ax1.set_title(self.s11["name"], color=theme.TEXT, fontsize=9)
        ax1.grid(color=theme.GRID, alpha=0.3); theme.legend(ax1, loc="lower left")

        # --- 2) Smith OR Time-Domain TDR OR S21 Gain ---
        vm = self.view_mode.currentIndex()
        extra_txt = ""
        if vm == 0:
            M.smith_grid(ax2, color=theme.GRID, text_color=theme.TEXT_DIM, labels=False)
            ax2.plot(G.real, G.imag, color=theme.ACCENT, lw=1.6)
            ax2.scatter([G[i0].real], [G[i0].imag], color=theme.ACCENT3, zorder=5)
            ax2.set_title("S11 — Smith", color=theme.TEXT, fontsize=9)
        elif vm == 1:
            t_ns, td_db, _ = TS.time_domain_s11(f, G_raw)
            m = (t_ns >= -5) & (t_ns <= 15)
            ax2.plot(t_ns[m], td_db[m], color=theme.ACCENT, lw=1.8, label="IFFT(S11)")
            ax2.axvspan(self.t_lo.value(), self.t_hi.value(), color=theme.ACCENT2, alpha=0.18, label="Gate")
            ax2.set_xlabel("t (ns)"); ax2.set_ylabel("|h(t)| (dB)")
            ax2.set_title(tr("Πεδίο χρόνου — TDR & Gating", "Time-Domain — TDR & Gating"),
                          color=theme.TEXT, fontsize=9)
            ax2.grid(color=theme.GRID, alpha=0.3); theme.legend(ax2, loc="upper right")
            extra_txt = (f"<b>Gate:</b> [{self.t_lo.value():.1f}, {self.t_hi.value():.1f}] ns "
                         f"({'ON' if gated else 'OFF'})<br>")
        else:
            if self.s11.get("nports", 1) >= 2:
                s21 = self.s11["S"][:, 1, 0]
                g_dbi = TS.two_antenna_gain_db(f, s21, self.dist_m.value())
                ax2.plot(f / 1e9, 20 * np.log10(np.maximum(np.abs(s21), 1e-6)),
                         color=theme.ACCENT4, lw=1.5, label="|S21| (dB)")
                ax2.plot(f / 1e9, g_dbi, color=theme.ACCENT, lw=2.0, label=tr("Κέρδος G (dBi)", "Gain G (dBi)"))
                ax2.set_xlabel("f (GHz)"); ax2.set_ylabel("dB / dBi")
                ax2.set_title(tr("2-Port S21 & Κέρδος Friis", "2-Port S21 & Friis Gain"),
                              color=theme.TEXT, fontsize=9)
                ax2.grid(color=theme.GRID, alpha=0.3); theme.legend(ax2, loc="best")
                extra_txt = (f"<b>|S21|(f_res):</b> {20*np.log10(max(abs(s21[i0]), 1e-6)):.1f} dB · "
                             f"<b>G_est:</b> {g_dbi[i0]:.2f} dBi<br>")
            else:
                ax2.text(0.5, 0.5, tr("Φόρτωσε αρχείο .s2p\nγια S21 & κέρδος", "Load a .s2p file\nfor S21 & gain"),
                         ha="center", va="center", color=theme.TEXT_DIM, transform=ax2.transAxes)
                ax2.set_title("S21 (2-port)", color=theme.TEXT, fontsize=9)

        txt = (f"<b>f_res:</b> {fr/1e9:.4f} GHz &nbsp; <b>|S11|min:</b> {S_db[i0]:.1f} dB<br>"
               f"<b>BW(−10 dB):</b> {100*bw:.2f} %" + (f" ({(hi-lo)/1e6:.1f} MHz)" if lo else "") + "<br>"
               f"<b>RLC:</b> f₀={fit['f0']/1e9:.4f} GHz, Q={fit['Q']:.1f}, R={fit['R']:.1f} Ω<br>"
               f"<b>L_s, τ:</b> {fit['Ls']*1e9:.2f} nH, {fit['tau']*1e9:.3f} ns · RMS {fit['rms']:.4f}<br>"
               + extra_txt +
               f"<b>{tr('Μοντέλο patch', 'Patch model')}:</b> f_r={f_model/1e9:.4f} GHz "
               f"({100*(f_model/fr-1):+.2f}% {tr('vs μέτρηση', 'vs measured')})<br>")

        if self.pat is not None:
            th = self.pat["th"] + np.radians(self.off.value())
            dbm = self.pat["db"]
            dbt = self._theory(th)
            ax3.plot(th, np.clip(dbm, -35, 0) + 35, color=theme.ACCENT, lw=1.8, label=tr("μέτρηση", "measured"))
            ax3.plot(th, np.clip(dbt, -35, 0) + 35, "--", color=theme.ACCENT2, lw=1.4, label=tr("θεωρία", "theory"))
            theme.style_polar(ax3, tr("Διάγραμμα (dB+35)", "Pattern (dB+35)"), 35)
            theme.legend(ax3, loc="lower right")
            mask = dbm > -20
            rms = float(np.sqrt(np.mean((dbm[mask] - dbt[mask]) ** 2))) if np.any(mask) else float("nan")
            txt += f"<b>{tr('Διάγραμμα RMS (>−20 dB)', 'Pattern RMS (>−20 dB)')}:</b> {rms:.2f} dB"

        self.canvas.refresh()
        self.readout.setText(txt)
