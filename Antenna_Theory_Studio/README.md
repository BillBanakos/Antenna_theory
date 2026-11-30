# 📡 Antenna Theory Studio — Desktop application (v4)

An interactive teaching GUI (**PySide6** + matplotlib) for antenna theory, structured after
**Balanis** (chapters 1–16). Every concept is a live, parametric plot. Where the theory makes
assumptions, a **real solver** (method of moments or FDTD) shows when they hold and when they
break. Switch between English and Greek from the **Language** menu, and between dark and light
themes with `Ctrl+T`.

## Getting started

```bash
pip install -e .            # or: pip install -r requirements.txt
antenna-studio              # or: python run.py  /  python -m antenna_studio.main
```

## Pages (40)

| Ch. | Page | What it shows |
|---|---|---|
| 1 | Mechanism & current | Animated current distribution and charge bunching |
| 2 | Radiation pattern · Field regions · Directivity · Polarization · PLF · Friis & radar | Fundamental parameters, live polarization ellipse |
| 4 | Dipole & resistance | Radiation and input resistance vs length, VSWR |
| 4/8 | **MoM 3D — true current & Zin** | Galerkin PWS and 3D thin-wire EFIE: current vs the sinusoidal assumption, R + jX vs length, resonance, D₀, energy balance; V-dipole, monopole, folded dipole and loop; `.nec`/`.s1p` export |
| 4 | Image theory | Vertical (+1) and horizontal (−1) sources above a PEC ground |
| 5 | **Loops** | J₁(ka·sinθ) pattern, small-loop vs exact Rr, turns, ferrite, loss and efficiency |
| 6 | Uniform array · Binomial/Dolph synthesis · Pattern multiplication · Planar M×N | Classic arrays and beam steering |
| 7 | **Taylor n̄ & Woodward–Lawson** | Synthesis to a target sidelobe level or a desired pattern (sector, cosec²) |
| 6 | **Schelkunoff** | Place zeros on the unit circle and watch the pattern follow |
| 6 | **Beam squint** | Phase shifters vs true time delay across frequency |
| 6 | **u–v space** | Visible circle, grating-lobe lattice, rectangular vs triangular grids |
| 6 | **Phase quantization & failures** | B-bit phase shifters, dead elements, random errors |
| 8 | **Mutual coupling** | Z₂₁(d), scan impedance with and without a ground plane |
| 9 | **Smith chart & matching** | Click to set Z_L; L-network (with component Q), single and double stub, quarter-wave, binomial/Chebyshev multisection, bandwidth |
| 10 | **Yagi–Uda (MoM)** | Gain, front-to-back ratio, Zin, E/H patterns, background optimizer with three goals (max gain, gain + F/B, gain + 50 Ω match), `.nec` export |
| 10 | **Helical antenna** | Normal vs axial mode, Kraus design relations, Hansen–Woodyard pattern, axial ratio |
| 11 | **Log-periodic dipole array** | Carrel design plus MoM analysis with a crossed feeder, active region, frequency sweep |
| 12 | **Apertures** | Rectangular and circular; uniform, TE₁₀ and parabolic taper; D₀, HPBW, SLL |
| 12 | **Slot antenna & Babinet** | Complementary slot impedance Z_slot = η²/(4·Z_dipole) |
| 13 | **Pyramidal horn** | D_E, D_H and D_p (Fresnel integrals), design curves, optimum design for a target gain |
| 14 | **Patch designer** · Circular patch | W, L, ΔL, **G₁ + G₁₂**, inset feed, Q budget and efficiency, S11(f), 50 Ω line width, DXF / KiCad / `.s1p` export |
| 15 | **Parabolic reflector** | Rays, f/D, spillover × taper efficiency, gain |
| 16 | **Smart antennas** | MVDR beamforming, MUSIC/Capon/Bartlett direction of arrival, ergodic MIMO capacity vs correlation (ECC) |
| — | **2D FDTD** | Live Maxwell solver: 9 scenarios, Berenger PML, dielectrics, Gaussian pulse, draw PEC / εr / sources / probe |
| — | **Measurement vs theory** | `.s1p`/`.s2p`, two-antenna gain, time-domain gating, resonator fit, measured pattern CSV |
| — | **Guided labs** | 6 design labs with automatic checks, hints and saved progress |
| — | **Predict → reveal** | Pick the right pattern; every wrong option is a named misconception |
| — | **Problem generator** | Step-by-step solutions, answer checking, PDF / Moodle XML / GIFT export |
| — | Step-by-step (LaTeX) · Quiz · Concept visualizer | Derivations and practice |

## Keyboard shortcuts

`F1` page guide · `Ctrl+T` dark/light · `F8` live antenna sketch · `F9` swap wave/plots ·
`F5` presentation mode · `F6` control panel · `F7` navigation · `F11` full screen ·
`Ctrl+S` / `Ctrl+O` save/load preset · `Ctrl+P` PDF report · `Ctrl+E` export PNG ·
`Ctrl+F` find page

## Tests

```bash
pip install -e ".[dev]"
pytest -q        # formulas, solvers, teaching features, headless check of every page (EN/EL × dark/light)
```

## Building the Windows executables

```powershell
.\build_exe.ps1          # portable single file   -> dist\AntennaTheoryStudio.exe
.\build_installer.ps1    # installer (needs Inno Setup 6: winget install JRSoftware.InnoSetup)
                         #                        -> dist\AntennaTheoryStudio_Setup.exe
```

`build_exe.ps1 -Isolated` builds inside a fresh `.build_venv` instead of your active Python.
The release workflow (`.github/workflows/release.yml`) builds bundles for Windows, Linux and
macOS when a `v*` tag is pushed. The splash screen is skipped on macOS, where PyInstaller
does not support it.

## Code layout

```
antenna_studio/
├── main.py              # window, menus, lazy page loading, language, theme, presets, reports
├── core/                # physics with no GUI dependency, covered by pytest
│   ├── formulas.py      # classic closed-form results (ch. 2, 4, 6, 8, 10, 12, 14)
│   ├── mom.py           # Galerkin PWS MoM (parallel wires) + 3D thin-wire EFIE
│   ├── arrays.py        # Taylor, Woodward–Lawson, Schelkunoff, squint, coupling, u–v, MVDR/MUSIC, MIMO
│   ├── aperture.py      # apertures, horns, reflectors
│   ├── wire_antennas.py # loops, log-periodic arrays
│   ├── matching.py      # Smith chart, L-network, stubs, multisection transformers
│   ├── fdtd.py          # 2D FDTD with Berenger PML and dielectrics
│   ├── touchstone.py    # Touchstone/CSV I/O, time-domain gating, resonator fit
│   ├── cad_export.py    # DXF, KiCad footprint, NEC2 deck
│   ├── problems.py      # problem generator and export
│   ├── live_field.py, sketches.py, fdtd_widget.py   # live antenna/wave views
│   ├── guides.py        # per-page student guides (F1)
│   ├── i18n.py, i18n_en.py                          # bilingual UI
│   └── theme.py, mpl_canvas.py, equation.py         # theming and page framework
├── modules/             # one page per concept (40)
├── examples/            # synthetic demo data (.s1p, .csv)
└── assets/              # icon and splash screen
```

To translate new Greek UI text, add one line to `core/i18n_en.py`. New pages use
`tr("Greek text", "English text")` directly.

## License

Non-Commercial Source-Available License. See [LICENSE](LICENSE).
