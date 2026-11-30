"""
Κεφ. 16 / 5G — Έξυπνες Κεραίες, Προσαρμοστική Διαμόρφωση Δέσμης (MVDR),
Υπεραναλυτική Εκτίμηση Γωνίας Άφιξης (MUSIC / Capon / Bartlett) & Χωρητικότητα MIMO!
"""

import numpy as np

from ..core.mpl_canvas import (MplCanvas, ModulePage, StyledNavToolbar, ispin, fslider)
from ..core import theme, arrays as AR
from ..core.i18n import tr


class SmartMIMO(ModulePage):
    TITLE = ("Κεφ. 16 / 5G · Έξυπνες κεραίες (MVDR, MUSIC DOA) & MIMO",
             "Ch. 16 / 5G · Smart antennas (MVDR, MUSIC DOA) & MIMO")
    SUBTITLE = ("1) Τοποθέτηση βαθιών μηδενισμών (MVDR) σε παρεμβολείς, "
                "2) Υπεραναλυτική εκτίμηση DOA (MUSIC vs Bartlett), 3) Χωρητικότητα MIMO vs συσχέτισης ρ.",
                "1) Adaptive null steering (MVDR) against interferers, "
                "2) Super-resolution DOA (MUSIC vs Bartlett), 3) MIMO capacity vs antenna correlation ρ.")

    def build_controls(self, form):
        u = self.update_plot
        self.N = ispin(form, tr("Στοιχεία διάταξης N:", "Array elements N:"), 4, 24, 10, u)
        self.d = fslider(form, tr("Απόσταση d/λ:", "Spacing d/λ:"), 0.25, 0.75, 0.5, 2, " λ", u, 50)
        self.th_sig = fslider(form, tr("Επιθυμητό σήμα θ_s:", "Desired signal θ_s:"), -70, 70, 15, 0, "°", u, 140)
        self.th_int1 = fslider(form, tr("Παρεμβολέας #1 θ_i1:", "Interferer #1 θ_i1:"), -75, 75, -35, 0, "°", u, 150)
        self.th_int2 = fslider(form, tr("Παρεμβολέας #2 θ_i2:", "Interferer #2 θ_i2:"), -75, 75, 32, 0, "°", u, 150)
        self.snr = fslider(form, "SNR (dB):", 0, 30, 15, 0, " dB", u, 30)
        self.rho = fslider(form, tr("Συσχέτιση MIMO ρ:", "MIMO correlation ρ:"), 0.0, 0.98, 0.20, 2, "", u, 98)
        self.readout = theme.readout_label()
        form.addRow(self.readout)
        self.add_theory(tr(
            "• <b>MVDR (Capon):</b> w = R⁻¹a / (aᴴR⁻¹a) — διατηρεί κέρδος 0 dB στο θ_s ενώ ανοίγει μηδενισμούς "
            "−50 dB στους παρεμβολείς!<br>"
            "• <b>MUSIC:</b> χρησιμοποιεί την ορθογωνιότητα υποχώρου σήματος/θορύβου για ανάλυση πέρα από το όριο Rayleigh.<br>"
            "• <b>MIMO:</b> χαμηλή συσχέτιση (ECC = |ρ|² < 0.5) πολλαπλασιάζει τη χωρητικότητα (bits/s/Hz).",
            "• <b>MVDR (Capon):</b> w = R⁻¹a / (aᴴR⁻¹a) — keeps 0 dB gain at θ_s while carving −50 dB nulls "
            "onto interferers!<br>"
            "• <b>MUSIC:</b> exploits signal/noise subspace orthogonality to resolve sources beyond the Rayleigh limit.<br>"
            "• <b>MIMO:</b> low correlation (ECC = |ρ|² < 0.5) multiplies spectral efficiency (bits/s/Hz)."))

    def build_canvas(self):
        self.canvas = MplCanvas(nrows=1, ncols=3, figsize=(11.4, 5.8), layout_mode="top_wide")
        self.canvas_container.addWidget(StyledNavToolbar(self.canvas, self))
        self.canvas_container.addWidget(self.canvas)

    def update_plot(self):
        if not hasattr(self, "canvas"):
            return
        N = self.N.value(); d = self.d.value()
        ts = self.th_sig.value(); ti1 = self.th_int1.value(); ti2 = self.th_int2.value()
        snr = self.snr.value(); rho = self.rho.value()
        ax1, ax2, ax3 = self.canvas.axes
        for ax in (ax1, ax2, ax3):
            ax.clear()

        # 1) MVDR Adaptive Beamforming vs Conventional
        w_mvdr, sinr_mvdr = AR.mvdr_weights(N, d, ts, [ti1, ti2], snr_db=snr, inr_db=30.0)
        w_conv = AR._ula_steering(N, d, ts) / N
        grid = np.linspace(-90, 90, 721)
        n = np.arange(N)[:, None]
        Steer = np.exp(1j * 2 * np.pi * d * n * np.sin(np.radians(grid))[None, :])
        resp_m = 20 * np.log10(np.maximum(np.abs(w_mvdr.conj() @ Steer), 1e-4))
        resp_c = 20 * np.log10(np.maximum(np.abs(w_conv.conj() @ Steer), 1e-4))
        ax1.plot(grid, resp_c, "--", color=theme.TEXT_DIM, lw=1.3, label=tr("Κλασική (Bartlett)", "Conventional"))
        ax1.plot(grid, resp_m, color=theme.ACCENT, lw=2.1, label="MVDR (Adaptive)")
        ax1.axvline(ts, color=theme.GOOD, lw=1.4, label="SOI")
        ax1.axvline(ti1, color=theme.DANGER, ls=":", lw=1.4, label=tr("Παρεμβολείς", "Interferers"))
        ax1.axvline(ti2, color=theme.DANGER, ls=":", lw=1.4)
        ax1.set_ylim(-65, 6); ax1.set_xlim(-90, 90)
        ax1.set_xlabel("θ (°)"); ax1.set_ylabel("Gain (dB)")
        ax1.set_title(tr("Προσαρμοστικό MVDR (Μηδενισμοί)", "Adaptive MVDR (Null Steering)"),
                      color=theme.TEXT, fontsize=10)
        ax1.grid(color=theme.GRID, alpha=0.3); theme.legend(ax1, loc="lower left")

        # 2) DOA Spectra: Bartlett vs Capon vs MUSIC
        g_doa, bart, cap, mus = AR.doa_spectra(N, d, [ts, ti1, ti2], snr_db=snr, n_snapshots=250, seed=42)
        ax2.plot(g_doa, bart, color=theme.TEXT_DIM, lw=1.3, label="Bartlett")
        ax2.plot(g_doa, cap, color=theme.ACCENT4, lw=1.6, label="Capon")
        ax2.plot(g_doa, mus, color=theme.ACCENT2, lw=2.0, label="MUSIC")
        for ang, col in ((ts, theme.GOOD), (ti1, theme.DANGER), (ti2, theme.DANGER)):
            ax2.axvline(ang, color=col, ls=":", lw=1.0, alpha=0.8)
        ax2.set_ylim(-35, 2); ax2.set_xlim(-90, 90)
        ax2.set_xlabel("θ (°)"); ax2.set_ylabel("Pseudospectrum (dB)")
        ax2.set_title(tr("Εκτίμηση DOA (MUSIC vs Capon)", "DOA Estimation (MUSIC vs Capon)"),
                      color=theme.TEXT, fontsize=10)
        ax2.grid(color=theme.GRID, alpha=0.3); theme.legend(ax2, loc="lower left")

        # 3) MIMO Capacity vs SNR
        snrs = np.linspace(0, 30, 61)
        for m_dim, col, lab in ((1, theme.TEXT_DIM, "SISO 1×1"),
                                (2, theme.ACCENT4, "MIMO 2×2"),
                                (4, theme.ACCENT, "MIMO 4×4"),
                                (8, theme.ACCENT2, "MIMO 8×8")):
            caps = [AR.mimo_capacity_bps_hz(m_dim, m_dim, s, rho=rho) for s in snrs]
            ax3.plot(snrs, caps, color=col, lw=2.0, label=lab)
        ax3.axvline(snr, color=theme.ACCENT3, ls="--", lw=1.0)
        ax3.set_xlabel("SNR (dB)"); ax3.set_ylabel("bits / s / Hz")
        ax3.set_title(tr(f"Χωρητικότητα MIMO (ρ = {rho:.2f})", f"MIMO Capacity (ρ = {rho:.2f})"),
                      color=theme.TEXT, fontsize=10)
        ax3.grid(color=theme.GRID, alpha=0.3); theme.legend(ax3, loc="upper left")

        self.canvas.refresh()

        ecc = rho ** 2
        dg = float(AR.mimo_diversity_gain(ecc))
        c4 = AR.mimo_capacity_bps_hz(4, 4, snr, rho=rho)
        c1 = AR.mimo_capacity_bps_hz(1, 1, snr, rho=0.0)
        self.readout.setText(
            f"<b>MVDR SINR:</b> {sinr_mvdr:.1f} dB<br>"
            f"<b>MIMO ECC (|ρ|²):</b> {ecc:.3f} &nbsp; <b>DG:</b> {dg:.2f} dB<br>"
            f"<b>4×4 @ {snr:.0f} dB:</b> {c4:.1f} b/s/Hz (×{c4/max(c1, 1e-6):.2f} vs SISO)")
