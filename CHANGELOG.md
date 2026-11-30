# Changelog

## 4.0.1 — 2026-11-30

### Fixes
- **Default language**: the app now starts in English; Greek is still available from the
  **Language** menu.
- **Package build**: `pyproject.toml` referenced `../LICENSE`, which setuptools refuses
  (files outside the project folder), so `pip install -e .`, the CI tests, the release
  workflow and `build_exe.ps1 -Isolated` all failed. The license now ships inside
  `Antenna_Theory_Studio/LICENSE`, and the installer uses it too.
- **macOS release build**: PyInstaller does not support splash screens on macOS and aborted
  the build. Both specs now skip the splash on macOS.
- **MIMO capacity** (`arrays.mimo_capacity_bps_hz`): it now computes the true ergodic
  capacity (Kronecker-correlated Rayleigh, Monte Carlo with a fixed seed). The previous
  formula underestimated 4×4 at 20 dB by 15% (18.8 vs 22.2 b/s/Hz) and ignored extra receive
  antennas (2×4 at 10 dB: 5.2 vs 8.0 b/s/Hz).
- **Time-domain gating** (`touchstone.time_domain_gate`): it now uses the raised-cosine
  edges its docstring describes instead of a rectangular gate (less ringing).
- Removed unused variables and placeholder-less f-strings (pyflakes clean).

### Documentation
- README files rewritten fully in English and updated for v4 (40 pages, current shortcuts,
  Windows build instructions). The web edition is discontinued.

## 4.0.0 — 2026-11-29

### Νέες δυνατότητες UI & Απόδοση / UI & Performance
- **Dark & Light mode** (`Ctrl+T` + κουμπί ☀/🌙 στο sidebar), με πλήρη υποστήριξη matplotlib & Qt (ιδανικό για φωτεινούς προβολείς αίθουσας).
- **Ζωντανή φυσική όψη κεραίας (`core/sketches.py`, `F8`)**: 33 παραμετρικά σκαριφήματα πραγματικών κεραιών (χαλκός, PCB, γραμμές τροφοδοσίας, κυματοδηγοί, ανακλαστήρες, κύματα) που ενημερώνονται ζωντανά με κάθε slider.
- **Μηδενικό lag & διορθώσεις διαρροών μνήμης**: αποφυγή επαναλαμβανόμενου `tight_layout` σε κάθε καρέ, coalescing ολισθητών, βελτιστοποιημένα 3D πλέγματα, και επιδιόρθωση διαρροών `twinx`/`twiny`/`colorbar` σε 5 modules (`ch4_mom`, `ch6_planar`, `ch6_taylor_wl`, `ch8_coupling`, `ch11_lpda`).
- **Διατήρηση κατάστασης & Presets JSON (`Ctrl+S` / `Ctrl+O`)**: η αλλαγή γλώσσας, θέματος ή λειτουργίας παρουσίασης δεν μηδενίζει πλέον τις παραμέτρους των σελίδων.
- **Αφαίρεση έκδοσης web** (πλήρης εστίαση στην desktop εφαρμογή Python/PySide6) + προσθήκη GitHub Actions release workflow για PyInstaller bundles.

### Νέοι επιλυτές & αναβαθμίσεις / Solver Upgrades (`core/`)
- **Γενικός 3D Thin-Wire EFIE MoM (`mom.py`)**: V-δίπολα, μονόπολα πάνω από PEC, αναδιπλωμένα δίπολα, μεγάλοι κυκλικοί βρόχοι, + προσαρμοστική κατάτμηση ανά μήκος σύρματος (`build_matrix_adaptive`, χρησιμοποιείται και στην LPDA).
- **Berenger Split-Field PML & Διηλεκτρικά στο FDTD (`fdtd.py`, `fdtd_sandbox.py`)**: προδεσμευμένοι buffers, διηλεκτρικός φακός & radome, ευρυζωνικός παλμός Gauss, διαδραστική ζωγραφική PEC/εr/πηγών/αισθητήρα με το ποντίκι και ζωντανή κυματομορφή `Ez(t)`.
- **Διαδραστικός Smith Chart (`matching.py`, `ch9_smith.py`)**: επιδιόρθωση `IndexError` για stub όταν `R_L = Z_0`, κλικ απευθείας στον χάρτη για `Z_L`, κύκλοι αγωγιμότητας `Y`, διπλό stub με απαγορευμένη περιοχή, πολυβάθμιοι Binomial/Chebyshev, πεπερασμένο `Q` απωλειών, εξαγωγή `.s1p`.
- **Ασύγχρονος βελτιστοποιητής Yagi (`ch10_yagi.py`)**: τρέχει σε `QThread` με ακύρωση, ζωντανή πρόοδο, 3 στόχους (Gain / F/B / 50 Ω match) και εξαγωγή `.nec`.
- **Patch S11, Απώλειες & CAD Export (`formulas.py`, `cad_export.py`, `ch14_patch.py`)**: `Q_r/Q_d/Q_c/Q_t`, απόδοση `e_cd`, ζωντανή καμπύλη `|S11(f)|`, πλάτος γραμμής 50 Ω & λ/4, εξαγωγή **DXF**, **KiCad `.kicad_mod`**, **NEC2 `.nec`**, και **`.s1p`**.
- **VNA 2-Port & Time-Domain Gating (`touchstone.py`, `measurement.py`)**: πλήρης προβολή `S21` με εξαγωγή κέρδους 2 κεραιών (Friis) και **TDR / Time-Domain Gating (IFFT)** για απομόνωση ανακλάσεων.

### 5 Νέες σελίδες (35 → 40)
- `ch6_schelkunoff.py`: Σύνθεση Schelkunoff (διαδραστικό σύρσιμο ριζών στον μοναδιαίο κύκλο `|z|=1`).
- `ch6_squint.py`: Beam Squint — Phase Shifters vs True-Time Delay (TTD).
- `ch10_helix.py`: Ελικοειδής κεραία (Helix — κανονικός vs αξονικός ρυθμός, κυκλική πόλωση).
- `ch12_slot.py`: Σχισμοκεραία & Αρχή Babinet–Booker (`Z_s · Z_d = η₀²/4`).
- `ch16_smart_mimo.py`: Έξυπνες κεραίες (MVDR null steering, MUSIC/Capon DOA, χωρητικότητα MIMO).

---

## 3.0.0 — 2026-11-29
- PyQt5 → PySide6, δίγλωσσο UI (EL/EN), 37 σελίδες, MoM PWS, 2D FDTD, Taylor/WL, Smith, Yagi, LPDA, χοάνη, ανακλαστήρας, εργαστήρια, γεννήτρια ασκήσεων, διορθώσεις Dolph (άρτιο N) & patch `G₁+G₁₂`.
