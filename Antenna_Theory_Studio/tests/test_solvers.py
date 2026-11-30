"""
Έλεγχοι για τους νέους επιλυτές (v3): MoM, βρόχοι, LPDA, ανοίγματα/χοάνες,
ανακλαστήρες, Taylor/Woodward–Lawson, σύζευξη, προσαρμογή, Touchstone, FDTD.
Οι τιμές αναφοράς προέρχονται από Balanis (4η έκδ.) και Pozar (4η έκδ.).
"""

import numpy as np
import pytest

from antenna_studio.core import (mom, wire_antennas as W, aperture as AP, arrays as AR,
                                 matching as M, touchstone as TS, fdtd, formulas as F)


# ----------------------------- MoM ------------------------------------------
def test_mom_half_wave_thin_dipole():
    Z = mom.solve_dipole(0.5, 0.001, 40).Zin
    assert Z.real == pytest.approx(85, abs=4)        # NEC: ≈ 83–86 Ω
    assert Z.imag == pytest.approx(45, abs=4)


def test_mom_converges():
    a = mom.solve_dipole(0.5, 0.001, 20).Zin
    b = mom.solve_dipole(0.5, 0.001, 60).Zin
    assert abs(a - b) < 3.0


def test_mom_resonant_length():
    from scipy.optimize import brentq
    L = brentq(lambda x: mom.solve_dipole(x, 0.001, 40).Zin.imag, 0.4, 0.5)
    assert 0.46 < L < 0.49
    assert mom.solve_dipole(L, 0.001, 40).Zin.real == pytest.approx(72, abs=4)


def test_mom_power_balance_and_directivity():
    r = mom.solve_dipole(0.5, 0.001, 40)
    assert r.radiated_power() / r.input_power() == pytest.approx(1.0, abs=0.01)
    D, th, _ = r.max_directivity()
    assert 10 * np.log10(D) == pytest.approx(2.15, abs=0.1)
    assert np.degrees(th) == pytest.approx(90, abs=3)


def test_yagi_three_element():
    res = mom.solve_wires(mom.yagi_geometry(1, 0.482, 0.475, 0.442, 0.2, 0.2), 0.0025, 30)
    m = mom.yagi_metrics(res)
    assert 7.5 < m["D_dBi"] < 10.5
    assert m["FB_dB"] > 8
    assert m["phi_max"] == pytest.approx(0, abs=1)      # προς τους κατευθυντήρες
    assert m["power_balance"] == pytest.approx(1.0, abs=0.02)


# ----------------------------- Βρόχοι ---------------------------------------
def test_loop_small_limit():
    assert W.loop_radiation_resistance(0.1) == pytest.approx(W.small_loop_Rr(0.1), rel=0.01)
    assert W.loop_directivity(1e-3) == pytest.approx(1.5, abs=1e-3)


def test_loop_multiturn_scaling():
    assert W.small_loop_Rr(0.1, turns=8) == pytest.approx(64 * W.small_loop_Rr(0.1))


# ----------------------------- LPDA -----------------------------------------
def test_lpda_design_equations():
    d = W.lpda_design(0.917, 0.169, 54e6, 216e6)
    assert d["alpha_deg"] == pytest.approx(7.0, abs=0.1)
    assert d["Bar"] == pytest.approx(1.53, abs=0.02)
    assert d["N"] in (21, 22)
    assert d["lengths"][0] == pytest.approx(2.99792458e8 / 54e6 / 2, rel=1e-9)


def test_lpda_frequency_independent():
    d = W.lpda_design(0.917, 0.169, 54e6, 216e6)
    gains = []
    for f in (70e6, 140e6, 200e6):
        r = W.lpda_analyze(d, f, Z0_feed=100)
        D, th, ph = r["res"].max_directivity(41)
        gains.append(10 * np.log10(D))
        assert 60 < r["Zin"].real < 120
        assert np.degrees(ph) == pytest.approx(0, abs=10)   # δέσμη προς την κορυφή
    assert max(gains) - min(gains) < 1.5


# ----------------------------- Ανοίγματα / χοάνες ---------------------------
def test_te10_aperture_efficiency():
    assert AP.rect_aperture_directivity(2, 1, "TE10") / AP.rect_aperture_directivity(2, 1) == \
        pytest.approx(8 / np.pi ** 2)


def test_optimum_horn_balanis_example_13_6():
    lam_in = 2.998e8 / 11e9 / 0.0254
    r = AP.optimum_horn_design(22.6, 0.9 / lam_in, 0.4 / lam_in)
    assert r["chi"] == pytest.approx(11.1157, abs=0.01)
    assert r["a1"] == pytest.approx(6.002, abs=0.01)
    assert r["b1"] == pytest.approx(4.715, abs=0.01)
    assert r["pe"] == pytest.approx(r["ph"], abs=0.01)      # φυσικά υλοποιήσιμη
    Dp = AP.directivity_pyramidal(0.9 / lam_in, 0.4 / lam_in, r["a1"], r["b1"], r["rho1"], r["rho2"])
    assert 10 * np.log10(Dp) == pytest.approx(22.6, abs=0.3)


def test_reflector_cos2_optimum():
    th = np.radians(np.linspace(40, 100, 601))
    e = [AP.reflector_efficiencies(t, 2)["aperture"] for t in th]
    i = int(np.argmax(e))
    assert e[i] == pytest.approx(0.83, abs=0.01)
    assert np.degrees(th[i]) == pytest.approx(66, abs=1.5)


# ----------------------------- Στοιχειοκεραίες ------------------------------
@pytest.mark.parametrize("N, sll, nbar", [(20, 25, 5), (30, 30, 6), (40, 40, 8)])
def test_taylor_matches_scipy_and_sll(N, sll, nbar):
    from scipy.signal.windows import taylor
    w = AR.taylor_coeffs(N, sll, nbar)
    ref = taylor(N, nbar, sll, norm=False)
    assert np.allclose(w, ref / ref.max())
    th = np.linspace(0, np.pi, 20001)
    AF = np.abs(AR.array_factor(th, w, AR.positions(N, 0.5)))
    assert F.sidelobe_level_db(th, AF / AF.max()) == pytest.approx(-sll, abs=0.8)


def test_woodward_lawson_sector():
    w, *_ = AR.woodward_lawson(20, 0.5, lambda t: AR.desired_pattern(t, "sector", 60, 120))
    th = np.radians([90.0, 30.0])
    AF = np.abs(AR.array_factor(th, w, AR.positions(20, 0.5)))
    assert AF[0] == pytest.approx(1.0, abs=0.12) and AF[1] < 0.1


def test_phase_quantization_levels():
    w = AR.quantize_phase(np.exp(1j * np.linspace(0, 6, 50)), 3)
    steps = np.angle(w) / (2 * np.pi / 8)
    assert np.allclose(steps, np.round(steps))


def test_active_impedance_two_element():
    Z = AR.coupling_matrix(2, 0.5)
    za = AR.active_impedance(Z, [1, 1])
    assert za[0] == pytest.approx(Z[0, 0] + Z[0, 1])


# ----------------------------- Προσαρμογή -----------------------------------
@pytest.mark.parametrize("ZL", [200 - 100j, 20 + 30j, 73 + 42.5j, 25 - 80j, 10 + 0j])
def test_all_matching_networks_match(ZL):
    for s in M.l_network(ZL, 50):
        assert abs(M.gamma(M.l_network_input(ZL, s), 50)) < 1e-9
    for stub in ("short", "open"):
        for s in M.single_stub_shunt(ZL, 50, stub):
            assert abs(M.gamma(M.stub_input(ZL, 50, s["d"], s["l"], stub), 50)) < 1e-9
    q = M.quarter_wave(ZL, 50)
    Zd = M.zin_line(ZL, 50, 2 * np.pi * q["d"])
    assert abs(M.gamma(M.zin_line(Zd, q["Z1"], np.pi / 2), 50)) < 1e-9


def test_pozar_examples():
    s = M.single_stub_shunt(60 - 80j, 50, "short")        # Pozar Ex. 5.2
    assert s[0]["d"] == pytest.approx(0.110, abs=2e-3) and s[0]["l"] == pytest.approx(0.095, abs=2e-3)
    assert s[1]["d"] == pytest.approx(0.259, abs=2e-3) and s[1]["l"] == pytest.approx(0.405, abs=2e-3)
    L = M.l_network(200 - 100j, 100)                       # Pozar Ex. 5.1
    v = M.lumped_values(L[0]["X"], L[0]["B"], 500e6)
    assert v["shunt"][1] == pytest.approx(0.92e-12, rel=0.02)
    assert v["series"][1] == pytest.approx(38.8e-9, rel=0.02)


# ----------------------------- Touchstone -----------------------------------
def test_touchstone_roundtrip(tmp_path):
    f = np.linspace(2e9, 3e9, 11)
    s = 0.3 * np.exp(1j * np.linspace(0, 3, 11))
    p = tmp_path / "x.s1p"
    TS.write_s1p(p, f, s)
    d = TS.read_touchstone(str(p))
    assert np.allclose(d["freq"], f) and np.allclose(d["s11"], s)


def test_touchstone_db_format():
    txt = "! test\n# MHz S DB R 50\n1000 -20 90\n2000 -6.0206 0\n"
    d = TS.read_touchstone(txt)
    assert d["freq"][0] == pytest.approx(1e9)
    assert d["s11"][0] == pytest.approx(0.1j, abs=1e-6)
    assert abs(d["s11"][1]) == pytest.approx(0.5, abs=1e-4)


def test_rlc_fit_recovers_parameters():
    f = np.linspace(2.3e9, 2.6e9, 101)
    Z = M.parallel_rlc(f, 120.0, 2.45e9, 30.0)
    fit = TS.fit_parallel_rlc(f, Z)
    assert fit["f0"] == pytest.approx(2.45e9, rel=1e-3)
    assert fit["Q"] == pytest.approx(30, rel=0.02)
    assert fit["R"] == pytest.approx(120, rel=0.02)


# ----------------------------- FDTD -----------------------------------------
@pytest.mark.parametrize("preset", [p[0] for p in fdtd.PRESETS])
def test_fdtd_presets_stable(preset):
    s = fdtd.FDTD2D(nx=160, ny=160, ppw=16)
    s.setup(preset)
    s.step(300)
    assert np.isfinite(s.Ez).all() and np.abs(s.Ez).max() < 10


def test_fdtd_absorbing_boundary():
    s = fdtd.FDTD2D(nx=200, ny=200, ppw=16)
    s.setup("single")
    s.step(120)
    peak = np.abs(s.Ez).max()
    s.sources = []
    s.step(600)
    assert np.abs(s.Ez).max() < 0.05 * peak


def test_resonator_fit_with_cable_delay():
    f = np.linspace(2.2e9, 2.7e9, 401)
    Z = M.parallel_rlc(f, 58.0, 2.428e9, 32.0) + 1j * 2 * np.pi * f * 0.4e-9
    G = M.gamma(Z, 50) * np.exp(-1j * 2 * np.pi * f * 0.5e-9)
    r = TS.fit_resonator(f, G)
    assert r["f0"] == pytest.approx(2.428e9, rel=2e-3)
    assert r["Q"] == pytest.approx(32, rel=0.03)
    assert r["R"] == pytest.approx(58, rel=0.03)
    assert r["rms"] < 1e-3


# ----------------------------- v4 Solvers & CAD -----------------------------
def test_mom_3d_geometries():
    r_d = mom.v_dipole_3d(0.5, 180.0, 20, 0.002)
    r_m = mom.monopole_ground_3d(0.25, 20, 0.002)
    assert r_m.Zin == pytest.approx(0.5 * r_d.Zin, rel=1e-6)
    assert 10 * np.log10(r_m.max_directivity(31)[0]) == pytest.approx(
        10 * np.log10(r_d.max_directivity(31)[0]) + 3.01, abs=0.15)
    r_f = mom.folded_dipole_3d(0.475, 0.02, 20, 0.002)
    assert 240 < r_f.Zin.real < 380
    r_l = mom.circular_loop_3d(1.0, 28, 0.002)
    assert 80 < r_l.Zin.real < 150


def test_matching_v4_double_stub_and_multisection():
    # Edge case RL == Z0 returns 1 solution without crashing
    s_eq = M.single_stub_shunt(50 + 30j, 50, "short")
    assert len(s_eq) == 1
    assert abs(M.gamma(M.stub_input(50 + 30j, 50, s_eq[0]["d"], s_eq[0]["l"], "short"), 50)) < 1e-9
    # Double stub match + forbidden region
    ds = M.double_stub_shunt(25 + 40j, 50, 0.125, "short")
    assert len(ds) == 2
    for sol in ds:
        assert abs(M.gamma(M.double_stub_input(25 + 40j, 50, 0.125, sol["l1"], sol["l2"], "short"), 50)) < 1e-9
    assert M.double_stub_shunt(15 + 0j, 50, 0.125, "short") == []  # g_L = 50/15 > 2 (forbidden)
    # Binomial & Chebyshev 3-section 50 -> 200 Ω
    zb = M.multisection_binomial(200, 50, 3)
    assert zb[1] == pytest.approx(100.0, rel=1e-3)
    zc = M.multisection_chebyshev(200, 50, 3, 0.05)
    assert zc[1] == pytest.approx(100.0, rel=1e-2)


def test_fdtd_dielectric_and_pulse():
    s = fdtd.FDTD2D(nx=120, ny=120, ppw=14)
    s.setup("lens", excitation="pulse")
    s.step(120)
    assert np.isfinite(s.Ez).all() and len(s.probe_hist) == 120


def test_patch_losses_helix_babinet_smart_mimo(tmp_path):
    from antenna_studio.core import cad_export as CAD
    pl = F.patch_losses_and_bw(2.45e9, 4.4, 1.6e-3, tan_d=0.02)
    assert 0.30 < pl["efficiency"] < 0.70
    assert pl["w_50"] * 1e3 == pytest.approx(3.06, abs=0.15)
    hx = F.helix_metrics(10, 1.0, 0.25)
    assert hx["mode"] == "axial" and hx["R_in"] == pytest.approx(140.0)
    Zs = F.babinet_slot_impedance(73.1 + 42.5j)
    assert abs(np.sqrt(Zs * (73.1 + 42.5j))) == pytest.approx(F.ETA0 / 2, rel=1e-6)
    # Smart antennas MVDR & DOA & MIMO
    w, sinr = AR.mvdr_weights(8, 0.5, 10, [-30, 45], snr_db=20.0, inr_db=30.0)
    assert sinr > 26.0
    c4_uncorr = AR.mimo_capacity_bps_hz(4, 4, 20, rho=0.0)
    c4_corr = AR.mimo_capacity_bps_hz(4, 4, 20, rho=0.85)
    assert c4_uncorr > 2.5 * AR.mimo_capacity_bps_hz(1, 1, 20, rho=0.0)
    assert c4_corr < c4_uncorr
    # CAD & NEC exports
    dxf = CAD.export_patch_dxf(str(tmp_path / "p.dxf"), 37.0, 29.0, 9.0, 3.0)
    kic = CAD.export_patch_kicad(str(tmp_path / "p.kicad_mod"), 37.0, 29.0, 9.0, 3.0)
    nec = CAD.export_nec_wires(str(tmp_path / "d.nec"), [((0, 0, -0.25), (0, 0, 0.25), 11)], 0.001)
    assert (tmp_path / "p.dxf").stat().st_size > 200
    assert (tmp_path / "p.kicad_mod").stat().st_size > 200
    assert (tmp_path / "d.nec").stat().st_size > 100
    _ = (dxf, kic, nec)
    # Time-domain TDR & 2-antenna gain
    f = np.linspace(2e9, 3e9, 201)
    s11 = 0.2 * np.exp(-1j * 2 * np.pi * f * 1.0e-9)
    t_ns, td_db, _ = TS.time_domain_s11(f, s11)
    assert len(t_ns) == len(td_db)
    s21 = (10 ** (6.0 / 10.0)) * (F.C0 / f) / (4 * np.pi * 1.5)
    assert TS.two_antenna_gain_db(f, s21, 1.5)[0] == pytest.approx(6.0, abs=0.05)


# ----------------------------- v4.0.1 regressions ----------------------------
def test_mimo_capacity_is_ergodic():
    """Monte-Carlo ergodic capacity (i.i.d. Rayleigh) — reference values."""
    assert AR.mimo_capacity_bps_hz(1, 1, 20) == pytest.approx(5.9, abs=0.15)
    assert AR.mimo_capacity_bps_hz(4, 4, 20) == pytest.approx(22.2, abs=0.4)
    # extra receive antennas add capacity (was ignored before v4.0.1)
    assert AR.mimo_capacity_bps_hz(2, 4, 10) > AR.mimo_capacity_bps_hz(2, 2, 10) + 1.0
    # deterministic (fixed seed)
    assert AR.mimo_capacity_bps_hz(4, 4, 15, 0.5) == AR.mimo_capacity_bps_hz(4, 4, 15, 0.5)


def test_time_gate_is_smooth_and_passes_inside():
    f = np.linspace(2e9, 3e9, 401)
    s = 0.3 * np.exp(-1j * 2 * np.pi * f * 2e-9)            # single echo at 2 ns
    g = TS.time_domain_gate(f, s, 0.5, 4.0)
    # echo well inside the gate survives (away from the band edges)
    mid = slice(100, 300)
    assert np.allclose(np.abs(g[mid]), 0.3, rtol=0.08)   # band-limited: few % ripple
    # gating out the echo removes it
    g2 = TS.time_domain_gate(f, s, 5.0, 10.0)
    assert np.abs(g2[mid]).max() < 0.03
