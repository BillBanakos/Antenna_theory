# 📡 Antenna Theory Studio v3

[![tests](https://github.com/BillBanakos/Antenna_theory/actions/workflows/tests.yml/badge.svg)](https://github.com/BillBanakos/Antenna_theory/actions/workflows/tests.yml)

**EL** · Διαδραστικό εκπαιδευτικό εργαλείο για τη Θεωρία Κεραιών (δομή Balanis, Κεφ. 1–15):
ζωντανά διαγράμματα, **πραγματικοί επιλυτές** (MoM, FDTD), σχεδιαστές, εργαστήρια με αυτόματο
έλεγχο, γεννήτρια ασκήσεων με εξαγωγή σε Moodle/eClass — σε **Ελληνικά και Αγγλικά**.

**EN** · Interactive teaching studio for antenna theory (Balanis structure, ch. 1–15): live plots,
**real solvers** (MoM, FDTD), designers, auto-checked labs, a problem generator with Moodle/eClass
export — in **Greek and English**.

| Έκδοση / Edition | Φάκελος / Folder | Εκκίνηση / Start |
|---|---|---|
| Desktop (PySide6, 37 σελίδες) | [`Antenna_Theory_Studio/`](Antenna_Theory_Studio/) | `pip install -e Antenna_Theory_Studio` → `antenna-studio` |
| Browser (Pyodide, χωρίς εγκατάσταση) | [`web/`](web/) | `python web/build.py` → `web/_build/index.html` · GitHub Pages |

---

## Τι περιέχει / What's inside

| Ενότητα / Area | Σελίδες / Pages |
|---|---|
| Κεφ. 1–2 · Θεμελιώδη | μηχανισμός ακτινοβολίας, διαγράμματα 3D, πεδιακές περιοχές, κατευθυντικότητα, πόλωση, PLF, Friis/ραντάρ |
| Κεφ. 4 · Δίπολα | δίπολο & αντίσταση, **MoM (Galerkin PWS)**: πραγματικό ρεύμα, Zin = R + jX, συντονισμός vs πάχος, θεωρία ειδώλων |
| Κεφ. 5 · Βρόχοι | μικρός/μεγάλος βρόχος, Rr, σπείρες, ferrite, ωμικές απώλειες & απόδοση |
| Κεφ. 6–7 · Στοιχειοκεραίες | beamsteering, binomial/Dolph, **Taylor n̄ & Woodward–Lawson**, πολλαπλασιασμός διαγραμμάτων, επίπεδη M×N, **χώρος u–v**, **κβάντιση φάσης & βλάβες** |
| Κεφ. 8–9 · Σύζευξη & προσαρμογή | **αμοιβαία σύζευξη & εμπέδηση σάρωσης**, **Smith chart** με L-δίκτυο / stub / λ/4 και εύρος ζώνης |
| Κεφ. 10–11 | **Yagi–Uda (MoM)** με βελτιστοποιητή, **LPDA** (σχεδίαση Carrel + πλήρης ανάλυση με γραμμή τροφοδοσίας) |
| Κεφ. 12–13 | **ανοίγματα** (ορθογώνιο/κυκλικό, ομοιόμορφο/taper), **πυραμιδική χοάνη** (ανάλυση + βέλτιστη σχεδίαση) |
| Κεφ. 14–15 | patch (με ακριβή G₁ + G₁₂), κυκλικό patch, **παραβολικός ανακλαστήρας** (αποδόσεις, φωτισμός ακμής) |
| Προσομοίωση | **FDTD 2D σε πραγματικό χρόνο** (στοιχειοκεραία, έδαφος, γωνιακός/παραβολικός ανακλαστήρας, χοάνη, σχισμή) |
| Μετρήσεις | φόρτωση **Touchstone .s1p/.s2p** & διαγράμματος CSV, προσαρμογή συντονιστή (RLC + καθυστέρηση καλωδίου), σύγκριση με μοντέλο |
| Διδασκαλία | **καθοδηγούμενα εργαστήρια** (6, με αυτόματο έλεγχο & υποδείξεις), **πρόβλεψη → αποκάλυψη**, **γεννήτρια ασκήσεων** (PDF / Moodle XML / GIFT), βήμα-βήμα LaTeX, quiz, οπτικοποιητής MCQ |

**Για τάξη / For the classroom:** F5 λειτουργία παρουσίασης (projector), F6/F7 απόκρυψη πάνελ,
Ctrl+P αναφορά εργαστηρίου PDF (παράμετροι + αποτελέσματα + γραφήματα), Ctrl+F αναζήτηση σελίδας.

## Επαλήθευση / Verification

Κάθε τύπος και επιλυτής ελέγχεται με **pytest** (116 έλεγχοι) ως προς τιμές αναφοράς
Balanis / Pozar / NEC, π.χ.:

- Δίπολο λ/2: Z = 73.1 + j42.5 Ω (EMF) · MoM a = 0.001λ: 85.8 + j45.7 Ω, συντονισμός 0.476λ (72 Ω), P_rad/P_in = 1.000
- Z₂₁(0.5λ) = −12.5 − j29.9 Ω · Dolph N = 10, −26 dB: x₀ = 1.0851
- Patch 10 GHz, εr = 2.2: R_in = 228 Ω (με G₁₂) · Βέλτιστη χοάνη (Παρ. 13.6): χ = 11.12, a₁ = 6.00λ, b₁ = 4.72λ
- Ανακλαστήρας cos²: max ε_ap = 83% στο θ₀ = 66° · Taylor = `scipy.signal.windows.taylor` (ακρίβεια μηχανής)
- Pozar 5.1 / 5.2 (L-δίκτυο, stub) · LPDA τ = 0.917: Zin ≈ 85 Ω, D ≈ 9 dBi σε 4:1 εύρος

Το CI τρέχει σε Python 3.10–3.13, μαζί με headless έλεγχο **όλων** των σελίδων και στις δύο γλώσσες.

## Δομή / Layout

```
Antenna_theory/
├── Antenna_Theory_Studio/        # εφαρμογή desktop (πακέτο antenna_studio)
│   ├── antenna_studio/core/      # φυσική χωρίς GUI: formulas, mom, arrays, aperture, wire_antennas,
│   │                             # matching, fdtd, touchstone, problems, i18n
│   ├── antenna_studio/modules/   # μία σελίδα ανά έννοια (37)
│   ├── antenna_studio/examples/  # demo δεδομένα (συνθετικά)
│   └── tests/                    # pytest
├── web/                          # έκδοση browser (Pyodide) — ίδιος κώδικας core
└── .github/workflows/            # tests + GitHub Pages
```

Δείτε το [CHANGELOG](CHANGELOG.md) για τις αλλαγές της v3 (συμπεριλαμβανομένων δύο διορθώσεων τύπων).

*Vasileios Banakos · MIT License*
