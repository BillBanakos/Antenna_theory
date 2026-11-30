"""
Κεφ. 9 / Pozar κεφ. 5 — Διαδραστικός Smith chart & προσαρμογή εμπέδησης:
  • Κλικ απευθείας πάνω στον χάρτη Smith για άμεση επιλογή Z_L
  • Πλέγμα Z + προαιρετική επικάλυψη κύκλων αγωγιμότητας (Y)
  • L-δίκτυο (με πεπερασμένο Q απωλειών), Μονό stub, Διπλό stub (με απαγορευμένη περιοχή),
    Μετασχηματιστής λ/4, Πολυβάθμιοι Binomial & Chebyshev
  • Εξαγωγή προσαρμοσμένου S11 σε Touchstone (.s1p)
"""

import numpy as np
from PySide6.QtWidgets import QFileDialog, QMessageBox

from ..core.mpl_canvas import (MplCanvas, ModulePage, StyledNavToolbar, dspin, ispin, combo, check,
                               button, set_row_visible)
from ..core import theme
from ..core import matching as M
from ..core import touchstone as TS
from ..core.i18n import tr


class SmithMatching(ModulePage):
    TITLE = ("Κεφ. 9 · Smith chart & προσαρμογή εμπέδησης",
             "Ch. 9 · Smith chart & impedance matching")
    SUBTITLE = ("Κάνε κλικ πάνω στον Smith chart για να θέσεις Z_L! Κάθε στοιχείο είναι μια κίνηση: "
                "σειριακό X → κύκλος r, παράλληλο B → κύκλος g, γραμμή → περιστροφή.",
                "Click directly on the Smith chart to set Z_L! Each element is a move: "
                "series X → constant-r circle, shunt B → constant-g circle, line → rotation.")

    LOADS = [("Σταθερή Z = R + jX", "Fixed Z = R + jX"),
             ("Σειριακό RLC (δίπολο)", "Series RLC (dipole-like)"),
             ("Παράλληλο RLC (patch)", "Parallel RLC (patch-like)"),
             ("Δίπολο λ/2 (induced EMF)", "λ/2 dipole (induced EMF)")]
    NETS = [("L-δίκτυο — λύση 1", "L-network — solution 1"),
            ("L-δίκτυο — λύση 2", "L-network — solution 2"),
            ("Stub βραχυκυκλ. — λύση 1", "Shorted stub — solution 1"),
            ("Stub βραχυκυκλ. — λύση 2", "Shorted stub — solution 2"),
            ("Stub ανοιχτό — λύση 1", "Open stub — solution 1"),
            ("Stub ανοιχτό — λύση 2", "Open stub — solution 2"),
            ("Διπλό stub (λ/8) — λύση 1", "Double stub (λ/8) — solution 1"),
            ("Διπλό stub (λ/8) — λύση 2", "Double stub (λ/8) — solution 2"),
            ("Μετασχηματιστής λ/4", "Quarter-wave transformer"),
            ("Πολυβάθμιος Binomial (N τμήματα)", "Multi-section Binomial (N sections)"),
            ("Πολυβάθμιος Chebyshev (N τμήματα)", "Multi-section Chebyshev (N sections)")]

    def build_controls(self, form):
        u = self.update_plot
        self.Z0 = dspin(form, "Z₀:", 10, 300, 50, 5, 1, " Ω", u)
        self.f0 = dspin(form, tr("Συχνότητα f₀:", "Frequency f₀:"), 1, 100000, 2450, 10, 1, " MHz", u)
        self.load = combo(form, tr("Φορτίο:", "Load:"), [tr(*x) for x in self.LOADS], u)
        self.R = dspin(form, "R:", 0.5, 5000, 20, 1, 1, " Ω", u)
        self.X = dspin(form, "X:", -5000, 5000, 30, 1, 1, " Ω", u)
        self.Q = dspin(form, tr("Q φορτίου (RLC):", "Load Q (RLC):"), 0.5, 200, 10, 1, 1, "", u)
        self.net = combo(form, tr("Δίκτυο:", "Network:"), [tr(*x) for x in self.NETS], u)
        self.n_sec = ispin(form, tr("Τμήματα N (Binom/Cheb):", "Sections N (Binom/Cheb):"), 2, 6, 3, u)
        self.q_comp = dspin(form, tr("Q στοιχείων L/C (0=ιδαν.):", "Component Q (0=ideal):"), 0, 500, 0, 10, 0, "", u)
        self.show_y = check(form, tr("Εμφάνιση κύκλων αγωγιμότητας (Y)", "Show admittance (Y) circles"), False, u)
        button(form, tr("⤓ Εξαγωγή προσαρμοσμένου S11 (.s1p)", "⤓ Export matched S11 (.s1p)"),
               self._export_s1p, secondary=True)
        self.readout = theme.readout_label()
        form.addRow(self.readout)
        self.add_theory(tr(
            "• <b>Διαδραστικό:</b> κλικ στον Smith chart θέτει άμεσα R + jX (σε σταθερό φορτίο).<br>"
            "• <b>Διπλό stub (λ/8):</b> ο σκιασμένος κύκλος είναι η απαγορευμένη περιοχή (g > 2).<br>"
            "• <b>Binomial/Chebyshev:</b> ευρυζωνική προσαρμογή με N τμήματα λ/4.<br>"
            "• <b>Πεπερασμένο Q:</b> δείχνει την απώλεια από πραγματικά πηνία/πυκνωτές.",
            "• <b>Interactive:</b> click anywhere on the Smith chart to set R + jX.<br>"
            "• <b>Double stub (λ/8):</b> shaded circle shows the forbidden region (g > 2).<br>"
            "• <b>Binomial/Chebyshev:</b> broadband matching with N quarter-wave sections.<br>"
            "• <b>Finite Q:</b> reveals real-world inductor/capacitor loss."))
        self._last_sweep = None

    def build_canvas(self):
        self.canvas = MplCanvas(nrows=1, ncols=2, figsize=(10.5, 5.2))
        self.canvas_container.addWidget(StyledNavToolbar(self.canvas, self))
        self.canvas_container.addWidget(self.canvas)
        # Κλικ πάνω στον Smith chart για άμεση επιλογή Z_L
        self.canvas.mpl_connect("button_press_event", self._on_smith_click)

    def _on_smith_click(self, ev):
        if ev.inaxes is not self.canvas.axes[0] or ev.xdata is None or ev.ydata is None:
            return
        G = complex(ev.xdata, ev.ydata)
        if abs(G) >= 0.985:
            return
        Z = M.z_from_gamma(G, self.Z0.value())
        if Z.real < 0.5:
            return
        self.load.blockSignals(True); self.load.setCurrentIndex(0); self.load.blockSignals(False)
        self.R.blockSignals(True); self.R.setValue(float(np.clip(Z.real, 0.5, 5000))); self.R.blockSignals(False)
        self.X.blockSignals(True); self.X.setValue(float(np.clip(Z.imag, -5000, 5000))); self.X.blockSignals(False)
        self.update_plot()

    def _export_s1p(self):
        if self._last_sweep is None:
            return
        path, _ = QFileDialog.getSaveFileName(self, tr("Αποθήκευση S11", "Save S11"),
                                              "matched.s1p", "Touchstone (*.s1p)")
        if path:
            fr, Gm, Z0 = self._last_sweep
            TS.write_s1p(path, fr, Gm, z0=Z0, comment="Antenna Theory Studio — Smith Matching")
            QMessageBox.information(self, "OK", tr("Αποθηκεύτηκε το .s1p.", "Saved .s1p file."))

    def _load_fn(self):
        R, X, Q, f0 = self.R.value(), self.X.value(), self.Q.value(), self.f0.value() * 1e6
        k = self.load.currentIndex()
        if k == 0:
            return lambda f: complex(R, X)
        if k == 1:
            return lambda f: complex(M.series_rlc(f, R, f0 * 1.03, Q))
        if k == 2:
            return lambda f: complex(M.parallel_rlc(f, R, f0 * 0.98, Q))
        return lambda f: complex(M.dipole_vs_freq(f, f0, 0.5, 1e-3))

    def update_plot(self):
        if not hasattr(self, "canvas"):
            return
        # Κρύψε παραμέτρους που δεν ισχύουν στο τρέχον φορτίο / δίκτυο προσαρμογής
        lk = self.load.currentIndex()
        nidx = self.net.currentIndex()
        f = self.control_form
        set_row_visible(f, self.R, lk in (0, 1, 2))
        set_row_visible(f, self.X, lk == 0)
        set_row_visible(f, self.Q, lk in (1, 2))
        set_row_visible(f, self.n_sec, nidx in (9, 10))
        set_row_visible(f, self.q_comp, nidx in (0, 1))

        Z0 = self.Z0.value(); f0 = self.f0.value() * 1e6
        zl = self._load_fn()
        ZL = zl(f0)
        q_val = self.q_comp.value()
        Q_L = q_val if q_val > 0 else np.inf
        Q_C = (2.0 * q_val) if q_val > 0 else np.inf
        g = lambda Z: M.gamma(Z, Z0)
        t = np.linspace(0, 1, 100)
        paths, info = [], ""
        sweep_fn = None
        forbidden_circle = None

        if nidx in (0, 1):
            sols = M.l_network(ZL, Z0)
            s = sols[min(nidx, len(sols) - 1)]
            if s["topology"] == "shunt-first":
                p1 = 1 / (1 / ZL + 1j * t * s["B"]); Z1 = p1[-1]
                p2 = Z1 + 1j * t * s["X"]
            else:
                p1 = ZL + 1j * t * s["X"]; Z1 = p1[-1]
                p2 = 1 / (1 / Z1 + 1j * t * s["B"])
            paths = [(p1, theme.ACCENT2), (p2, theme.ACCENT4)]
            lv = M.lumped_values(s["X"], s["B"], f0)
            info = (f"<b>{tr('Τοπολογία', 'Topology')}:</b> {s['topology']}<br>"
                    f"<b>{tr('Σειριακό', 'Series')}:</b> X={s['X']:.2f} Ω → {lv['series'][0]} = {self._eng(lv['series'])}<br>"
                    f"<b>{tr('Παράλληλο', 'Shunt')}:</b> B={s['B']*1e3:.3f} mS → {lv['shunt'][0]} = {self._eng(lv['shunt'])}")
            sweep_fn = lambda fr: M.l_network_sweep(zl, s, f0, fr, Z0, Q_L=Q_L, Q_C=Q_C)
        elif nidx in (2, 3, 4, 5):
            stub = "short" if nidx in (2, 3) else "open"
            sols = M.single_stub_shunt(ZL, Z0, stub)
            # Ασφαλής δεικτοδότηση όταν RL == Z0 (μόνο 1 λύση!)
            s = sols[min((nidx - 2) % 2, len(sols) - 1)]
            p1 = np.array([M.zin_line(ZL, Z0, 2 * np.pi * s["d"] * x) for x in t]); Zd = p1[-1]
            Bs = -(1 / Zd).imag
            p2 = 1 / (1 / Zd + 1j * t * Bs)
            paths = [(p1, theme.ACCENT2), (p2, theme.ACCENT4)]
            info = f"<b>d:</b> {s['d']:.4f} λ &nbsp; <b>l ({stub}):</b> {s['l']:.4f} λ"
            sweep_fn = lambda fr: M.stub_sweep(zl, s, f0, fr, Z0, stub)
        elif nidx in (6, 7):
            sep = 0.125
            forbidden_circle = M.double_stub_forbidden_circle(sep)
            sols = M.double_stub_shunt(ZL, Z0, sep=sep, stub="short")
            if not sols:
                info = (f"<span style='color:{theme.DANGER}'><b>⚠ "
                        + tr("Απαγορευμένη περιοχή! (g_L > 2) — πρόσθεσε γραμμή ή άλλαξε Z_L",
                             "Forbidden region! (g_L > 2) — move Z_L outside shaded circle") + "</b></span>")
                sweep_fn = lambda fr: np.array([g(zl(x)) for x in fr])
            else:
                s = sols[min(nidx - 6, len(sols) - 1)]
                p1 = 1 / (1 / ZL + 1j * t * s["B1"]); Z1 = p1[-1]
                p2 = np.array([M.zin_line(Z1, Z0, 2 * np.pi * sep * x) for x in t]); Z2 = p2[-1]
                p3 = 1 / (1 / Z2 + 1j * t * s["B2"])
                paths = [(p1, theme.ACCENT2), (p2, theme.ACCENT4), (p3, theme.GOOD)]
                info = f"<b>sep:</b> λ/8 &nbsp; <b>l₁:</b> {s['l1']:.4f} λ &nbsp; <b>l₂:</b> {s['l2']:.4f} λ"
                sweep_fn = lambda fr: M.double_stub_sweep(zl, s, f0, fr, Z0, "short")
        elif nidx == 8:
            s = M.quarter_wave(ZL, Z0)
            p1 = np.array([M.zin_line(ZL, Z0, 2 * np.pi * s["d"] * x) for x in t]); Zd = p1[-1]
            p2 = np.array([M.zin_line(Zd, s["Z1"], 2 * np.pi * 0.25 * x) for x in t])
            paths = [(p1, theme.ACCENT2), (p2, theme.ACCENT4)]
            info = (f"<b>d:</b> {s['d']:.4f} λ → R={s['Rd']:.1f} Ω<br>"
                    f"<b>Z₁ = √(Z₀R):</b> {s['Z1']:.2f} Ω")
            sweep_fn = lambda fr: M.quarter_wave_sweep(zl, s, f0, fr, Z0)
        else:
            q = M.quarter_wave(ZL, Z0)
            Nsec = self.n_sec.value()
            if nidx == 9:
                Zsecs = M.multisection_binomial(q["Rd"], Z0, Nsec)
                kind_lbl = "Binomial"
            else:
                Zsecs = M.multisection_chebyshev(q["Rd"], Z0, Nsec, gamma_m=0.05)
                kind_lbl = "Chebyshev (|Γ|≤0.05)"
            p1 = np.array([M.zin_line(ZL, Z0, 2 * np.pi * q["d"] * x) for x in t])
            paths = [(p1, theme.TEXT_DIM)]
            Zcur = p1[-1]
            cols = [theme.ACCENT2, theme.ACCENT4, theme.ACCENT, theme.ACCENT3, theme.GOOD, theme.COPPER]
            for k, Zk in enumerate(reversed(Zsecs)):
                pk = np.array([M.zin_line(Zcur, Zk, 2 * np.pi * 0.25 * x) for x in t])
                paths.append((pk, cols[k % len(cols)]))
                Zcur = pk[-1]
            ztxt = ", ".join(f"{z:.1f}" for z in Zsecs)
            info = f"<b>{kind_lbl} ({Nsec}×λ/4):</b><br>Z = [{ztxt}] Ω"
            sweep_fn = lambda fr: M.multisection_sweep(zl, Zsecs, q["d"], f0, fr, Z0)

        axs, axf = self.canvas.axes
        axs.clear(); axf.clear()
        M.smith_grid(axs, color=theme.GRID, text_color=theme.TEXT_DIM,
                     admittance=self.show_y.isChecked(), y_color=theme.ACCENT4)
        if forbidden_circle is not None:
            fx, fy = forbidden_circle
            axs.fill(fx, fy, color=theme.DANGER, alpha=0.18, label=tr("απαγορευμένη", "forbidden"))
            axs.plot(fx, fy, color=theme.DANGER, ls="--", lw=1.2)

        fr = np.linspace(0.55 * f0, 1.45 * f0, 361)
        GL = np.array([g(zl(x)) for x in fr])
        axs.plot(GL.real, GL.imag, color=theme.TEXT_DIM, lw=0.8, alpha=0.6)
        for p, c in paths:
            G = g(p)
            axs.plot(G.real, G.imag, color=c, lw=2.3)
        G0 = g(ZL)
        axs.scatter([G0.real], [G0.imag], s=65, color=theme.ACCENT3, zorder=6, label="Z_L")
        axs.scatter([0], [0], s=42, color=theme.ACCENT, zorder=6, label=tr("προσαρμογή", "matched"))
        theme.legend(axs, loc="lower left")
        axs.set_title(tr("Smith chart (κλικ = νέα Z_L)", "Smith chart (click = set Z_L)"),
                      color=theme.TEXT, fontsize=10)

        Gm = sweep_fn(fr)
        self._last_sweep = (fr, Gm, Z0)
        axf.plot(fr / 1e6, 20 * np.log10(np.abs(GL) + 1e-9), color=theme.TEXT_DIM, lw=1.3,
                 label=tr("χωρίς προσαρμογή", "unmatched"))
        axf.plot(fr / 1e6, 20 * np.log10(np.abs(Gm) + 1e-9), color=theme.ACCENT, lw=2,
                 label=tr("με προσαρμογή", "matched"))
        axf.axhline(-10, color=theme.ACCENT2, ls="--", lw=1)
        axf.set_ylim(-40, 1)
        axf.set_xlabel("f (MHz)"); axf.set_ylabel("|Γ| (dB)")
        axf.set_title(tr("Εύρος ζώνης προσαρμογής", "Matched bandwidth"), color=theme.TEXT, fontsize=10)
        axf.grid(color=theme.GRID, alpha=0.3)
        theme.legend(axf, loc="lower left")
        self.canvas.refresh()

        bw, lo, hi = M.bandwidth(fr, Gm, -10)
        self.readout.setText(
            f"<b>Z_L(f₀):</b> {ZL.real:.2f} {'+' if ZL.imag >= 0 else '−'} j{abs(ZL.imag):.2f} Ω<br>"
            f"<b>|Γ_L|:</b> {abs(G0):.3f} &nbsp; <b>VSWR:</b> {float(M.vswr(G0)):.2f}<br>" + info +
            f"<br><b>BW (|Γ|<−10 dB):</b> {100*bw:.2f} %")

    @staticmethod
    def _eng(v):
        kind, val = v
        if kind == "L":
            return f"{val*1e9:.3f} nH"
        if kind == "C":
            return f"{val*1e12:.3f} pF"
        return "—"
