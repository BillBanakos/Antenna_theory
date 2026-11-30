# 📡 Antenna Theory Studio v4

[![tests](https://github.com/BillBanakos/Antenna_theory/actions/workflows/tests.yml/badge.svg)](https://github.com/BillBanakos/Antenna_theory/actions/workflows/tests.yml)

An interactive teaching and design studio for antenna theory, structured after **Balanis,
*Antenna Theory* (chapters 1–16)**. It has **40 pages**, a **live physical sketch of the
antenna** in every simulation module, **dark and light themes**, and real solvers:
**3D thin-wire MoM** and **2D FDTD with a Berenger PML and dielectrics**. It also covers
**smart antennas, MIMO and 5G**, exports **DXF, KiCad, NEC2 and Touchstone** files, and
includes auto-checked labs and a problem generator. The interface is available in
**English and Greek**.

## Download (Windows)

Get the latest release from the
[Releases page](https://github.com/BillBanakos/Antenna_theory/releases):

- `AntennaTheoryStudio_Setup.exe` is the installer (per-user, no admin rights needed).
  It adds Start-menu and optional desktop shortcuts, and the app starts fast.
- `AntennaTheoryStudio.exe` is a portable single file. Nothing is installed, but it starts
  more slowly because it unpacks itself on every launch.

## Run from source

Requires Python 3.9 or newer.

```bash
pip install -e Antenna_Theory_Studio
antenna-studio
```

or directly:

```bash
python Antenna_Theory_Studio/run.py
```

---

## What's inside (40 pages)

| Area | Pages |
|---|---|
| Ch. 1–2 · Fundamentals | Radiation mechanism, 3D radiation patterns, field regions, directivity, polarization, polarization loss factor (PLF), Friis link and radar equation |
| Ch. 4 · Wire antennas & 3D MoM | Dipole and radiation resistance; **2D PWS and 3D thin-wire EFIE method of moments** (straight dipole, V-dipole, monopole over PEC, folded dipole, large loop, `.nec`/`.s1p` export); image theory |
| Ch. 5 · Loops | Small and large loops, radiation resistance, multiple turns, ferrite cores, ohmic loss and efficiency |
| Ch. 6–7 · Arrays | Beam steering; binomial and Dolph–Chebyshev synthesis; **Taylor n̄ and Woodward–Lawson**; **Schelkunoff (interactive unit circle)**; **beam squint (phase shifters vs true time delay)**; pattern multiplication; planar M×N arrays; **u–v space and grating lobes**; **phase quantization and element failures** |
| Ch. 8–9 · Coupling & matching | **Mutual coupling and scan impedance**; **interactive Smith chart** (click to set Z_L, admittance circles, lossy L-network, single and double stub with forbidden region, quarter-wave, binomial/Chebyshev multisection, `.s1p` export) |
| Ch. 10–11 | **Yagi–Uda (MoM)** with a background optimizer (gain, gain + F/B, or gain + 50 Ω match) and `.nec` export; **helical antenna (circular polarization)**; **log-periodic dipole array** (Carrel design plus adaptive MoM analysis) |
| Ch. 12–13 | **Apertures**, **slot antenna and Babinet–Booker principle**, **pyramidal horn designer** |
| Ch. 14–16 | **Patch designer** (exact G₁ + G₁₂, dielectric and copper loss, S11(f), 50 Ω feed line, **DXF / KiCad / `.s1p` export**); circular patch; **parabolic reflector**; **smart antennas** (MVDR beamforming, MUSIC/Capon direction finding, ergodic MIMO capacity) |
| Simulation & measurement | **Interactive 2D FDTD** (Berenger PML, dielectric lenses and radomes, Gaussian pulse, draw PEC / εr / sources / probe with the mouse); **VNA data** `.s1p`/`.s2p` (S21 and two-antenna gain, **time-domain gating**, resonator fit, measured pattern CSV) |
| Teaching | **Guided design labs** (6, auto-checked), **predict → reveal**, **problem generator** (PDF / Moodle XML / GIFT), step-by-step LaTeX derivations, quiz, concept visualizer (multiple choice) |

### Keyboard shortcuts

| Key | Action |
|---|---|
| `F1` | Guide for the current page |
| `Ctrl+T` | Switch dark / light theme |
| `F8` | Show / hide the live antenna sketch |
| `F9` | Swap the live wave and the plots |
| `F5` | Presentation (projector) mode |
| `F6` / `F7` | Hide the control panel / navigation |
| `F11` | Full screen |
| `Ctrl+S` / `Ctrl+O` | Save / load a page preset (JSON) |
| `Ctrl+P` | Export a PDF lab report |
| `Ctrl+E` | Export the current figure as PNG |
| `Ctrl+F` | Find a page |

---

## Verification

Every formula and solver is checked with **pytest** against reference values from Balanis,
Pozar and NEC. A headless test also opens every page in both languages and both themes.
Some examples:

- λ/2 dipole: Z = 73.1 + j42.5 Ω (induced EMF); MoM with a = 0.001λ converges to
  ≈ 85 + j45 Ω and resonates at 0.476λ (≈ 72 Ω), with radiated/input power = 1.000.
- 3D MoM: a monopole over PEC gives exactly ½ the dipole impedance and +3 dB directivity.
- Dolph–Chebyshev, N = 10 at −26 dB: x₀ = 1.0851. Taylor weights match
  `scipy.signal.windows.taylor`.
- Patch at 10 GHz on εr = 2.2: R_in = 228 Ω (with G₁₂). Optimum pyramidal horn
  (Balanis Ex. 13.6): χ = 11.12, a₁ = 6.00λ, b₁ = 4.72λ.
- Multisection transformers reproduce Pozar Ex. 5.6 and 5.7; single and double stubs
  match exactly.
- The FDTD Berenger PML reflects ≈ −79 dB at normal incidence and ≈ −83 dB at 45°.
- Ergodic MIMO capacity (i.i.d. Rayleigh): 1×1 ≈ 5.9 and 4×4 ≈ 22.2 b/s/Hz at 20 dB.

CI runs the tests on Python 3.10–3.13.

## Repository layout

```
Antenna_theory/
├── Antenna_Theory_Studio/        # desktop application (PySide6, package antenna_studio)
│   ├── antenna_studio/core/      # physics & solvers (MoM, FDTD, arrays, matching, …), theme, i18n
│   ├── antenna_studio/modules/   # the 40 interactive pages
│   ├── antenna_studio/examples/  # synthetic demo files (.s1p / .csv)
│   ├── antenna_studio/assets/    # icon and splash screen
│   ├── tests/                    # pytest suite
│   ├── build_exe.ps1             # portable single-file .exe
│   └── build_installer.ps1       # Windows installer (PyInstaller --onedir + Inno Setup 6)
└── .github/workflows/            # tests CI + desktop release builds
```

See [`Antenna_Theory_Studio/README.md`](Antenna_Theory_Studio/README.md) for developer
details and the [CHANGELOG](CHANGELOG.md) for the version history.

## License

© 2026 Vasileios Banakos. Released under the **Non-Commercial Source-Available License**
(see [LICENSE](LICENSE)). Free for personal and educational use. Commercial use,
rebranding or redistribution requires permission. Earlier versions of this repository
were published under the MIT license.
