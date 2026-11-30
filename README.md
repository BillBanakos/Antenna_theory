# 📡 Antenna Theory Studio v4

[![tests](https://github.com/BillBanakos/Antenna_theory/actions/workflows/tests.yml/badge.svg)](https://github.com/BillBanakos/Antenna_theory/actions/workflows/tests.yml)

**EL** · Διαδραστικό εκπαιδευτικό & σχεδιαστικό στούντιο για τη Θεωρία Κεραιών (δομή Balanis, Κεφ. 1–16):
**40 σελίδες**, **ζωντανή φυσική όψη κεραίας** σε κάθε ενότητα, **Dark & Light mode**, πραγματικοί
επιλυτές (**3D MoM**, **Berenger PML FDTD με διηλεκτρικά**), **Smart Antennas / MIMO / 5G**,
εξαγωγές **DXF / KiCad / NEC2 / Touchstone**, καθοδηγούμενα εργαστήρια και γεννήτρια ασκήσεων —
σε **Ελληνικά και Αγγλικά**.

**EN** · Interactive teaching & design studio for antenna theory (Balanis structure, ch. 1–16):
**40 pages**, **live physical antenna sketches** in every simulation module, **Dark & Light mode**,
real solvers (**3D MoM**, **Berenger PML FDTD with dielectrics**), **Smart Antennas / MIMO / 5G**,
**DXF / KiCad / NEC2 / Touchstone** exports, auto-checked labs, and a problem generator —
in **Greek and English**.

## Εκκίνηση / Quick start

```bash
pip install -e Antenna_Theory_Studio
antenna-studio
```

ή απευθείας / or directly:

```bash
python Antenna_Theory_Studio/run.py
```

---

## Τι περιέχει / What's inside (40 pages)

| Ενότητα / Area | Σελίδες / Pages |
|---|---|
| Κεφ. 1–2 · Θεμελιώδη | μηχανισμός ακτινοβολίας, διαγράμματα 3D, πεδιακές περιοχές, κατευθυντικότητα, πόλωση, PLF, Friis/ραντάρ |
| Κεφ. 4 · Γραμμικές & 3D MoM | δίπολο & αντίσταση, **MoM 2D PWS & 3D Thin-Wire EFIE** (ευθύ, V-δίπολο, μονόπολο PEC, αναδιπλωμένο, μεγάλος βρόχος, εξαγωγή `.nec`/`.s1p`), θεωρία ειδώλων |
| Κεφ. 5 · Βρόχοι | μικρός/μεγάλος βρόχος, Rr, σπείρες, ferrite, ωμικές απώλειες & απόδοση |
| Κεφ. 6–7 · Στοιχειοκεραίες | beamsteering, binomial/Dolph, **Taylor n̄ & Woodward–Lawson**, **Schelkunoff (διαδραστικός μοναδιαίος κύκλος)**, **Beam Squint (Phase Shifters vs TTD)**, πολλαπλασιασμός διαγραμμάτων, επίπεδη M×N, **χώρος u–v**, **κβάντιση φάσης & βλάβες** |
| Κεφ. 8–9 · Σύζευξη & προσαρμογή | **αμοιβαία σύζευξη & εμπέδηση σάρωσης**, **διαδραστικός Smith chart** (κλικ για Z_L, κύκλοι Y, L-δίκτυο με απώλειες Q, μονό/διπλό stub με απαγορευμένη περιοχή, λ/4, Binomial/Chebyshev, εξαγωγή `.s1p`) |
| Κεφ. 10–11 | **Yagi–Uda (MoM)** με ασύγχρονο πολυκριτηριακό βελτιστοποιητή & `.nec`, **Ελικοειδής κεραία (Helix CP)**, **LPDA** (Carrel + προσαρμοστικό MoM) |
| Κεφ. 12–13 | **ανοίγματα**, **σχισμοκεραία & αρχή Babinet–Booker**, **πυραμιδική χοάνη** |
| Κεφ. 14–16 | **Patch designer** (ακριβής G₁+G₁₂, απώλειες tanδ/χαλκού, S11(f), γραμμή 50 Ω, **DXF / KiCad / .s1p**), κυκλικό patch, **παραβολικός ανακλαστήρας**, **Έξυπνες κεραίες (MVDR, MUSIC/Capon DOA, MIMO χωρητικότητα)** |
| Προσομοίωση & Μετρήσεις | **Διαδραστικό FDTD 2D** (Berenger PML, διηλεκτρικοί φακοί/radomes, παλμός Gauss, ζωγραφική PEC/εr & probe με ποντίκι), **VNA .s1p/.s2p** (S21 & κέρδος 2 κεραιών, **Time-Domain Gating IFFT**, RLC fit, CSV διάγραμμα) |
| Διδασκαλία | **καθοδηγούμενα εργαστήρια** (6), **πρόβλεψη → αποκάλυψη**, **γεννήτρια ασκήσεων** (PDF / Moodle XML / GIFT), βήμα-βήμα LaTeX, quiz, οπτικοποιητής MCQ |

**Συντομεύσεις τάξης / Classroom shortcuts:**
`Ctrl+T` Dark/Light mode · `F8` ζωντανό σκαρίφημα κεραίας · `F5` projector mode · `F6`/`F7` απόκρυψη πάνελ ·
`Ctrl+S`/`Ctrl+O` αποθήκευση/φόρτωση preset JSON · `Ctrl+P` αναφορά PDF · `Ctrl+E` PNG · `Ctrl+F` αναζήτηση.

---

## Δομή / Layout

```
Antenna_theory/
├── Antenna_Theory_Studio/        # εφαρμογή desktop (PySide6, πακέτο antenna_studio)
│   ├── antenna_studio/core/      # φυσική, 3D MoM, PML FDTD, sketches, CAD/NEC export, Dark/Light theme
│   ├── antenna_studio/modules/   # 40 διαδραστικές σελίδες (Κεφ. 1–16 + Προσομοίωση + Διδασκαλία)
│   ├── antenna_studio/examples/  # συνθετικά demo αρχεία (.s1p / .csv)
│   └── tests/                    # pytest (τύποι, επιλυτές, GUI smoke σε EL/EN & Dark/Light)
└── .github/workflows/            # tests CI + desktop PyInstaller release builds
```

Δείτε το [CHANGELOG](CHANGELOG.md) για όλες τις αλλαγές της v4.

*© 2026 Vasileios Banakos · Non-Commercial Source-Available License (see [LICENSE](LICENSE) — free for personal & educational use; no commercial use or rebranding without permission).*
