# Changelog

## 3.0.0 — 2026-11-29

### Διορθώσεις (επηρεάζουν αποτελέσματα) / Fixes that change results
- **Dolph–Tschebyscheff, άρτιο N**: τα πλάτη ήταν σε ανεστραμμένη σειρά (μέγιστα στα άκρα), δίνοντας
  SLL ≈ −5…−9 dB αντί για τον στόχο. Πλέον: N = 6/−30 dB → −30.0 dB, N = 10/−26 dB → −26.0 dB.
  Even-N Dolph amplitudes were reversed (edges largest); now they meet the design SLL.
- **Αντίσταση εισόδου patch**: χρησιμοποιούσε οριακές προσεγγίσεις του G₁ και αγνοούσε το G₁₂
  (Balanis παρ. 14.3/14.4: 152 Ω αντί 228 Ω). Πλέον ακριβής ολοκλήρωση G₁, αμοιβαία G₁₂ και
  R_in = 1/[2(G₁ + G₁₂)]· οι προσεγγίσεις εμφανίζονται για σύγκριση.
  Patch input resistance now uses the exact slot conductance plus mutual conductance.

### Πλατφόρμα / Platform
- PyQt5 → **PySide6** (Qt 6, LGPL).
- **Δίγλωσσο UI** (Ελληνικά / English), εναλλαγή από το μενού, αποθηκεύεται.
- **Λειτουργία παρουσίασης** (F5), απόκρυψη πάνελ (F6/F7), αναζήτηση σελίδας (Ctrl+F).
- **Αναφορά εργαστηρίου PDF** από κάθε σελίδα (Ctrl+P).
- Σελίδες που αποτυγχάνουν δείχνουν σελίδα σφάλματος αντί να κλείνει η εφαρμογή.
- Σταθερό DPI γραφημάτων, ανεξάρτητα από το matplotlibrc του συστήματος.
- Αφαιρέθηκε η παλιά v1 και τα `__pycache__`· προστέθηκε `.gitignore`, CI (3.10–3.13) και Pages.

### Νέοι επιλυτές / New solvers (core/)
- `mom.py`: Galerkin MoM με PWS βάσεις για παράλληλα σύρματα (δίπολα, Yagi, LPDA).
- `fdtd.py`: 2D FDTD (TMz) με απορροφητικά όρια και 7 σενάρια.
- `arrays.py`: Taylor n̄, Woodward–Lawson, κβάντιση φάσης, βλάβες, εμπέδηση σάρωσης, χώρος u–v.
- `aperture.py`: ανοίγματα, χοάνες (D_E, D_H, D_p, βέλτιστη σχεδίαση), ανακλαστήρες.
- `wire_antennas.py`: βρόχοι, LPDA (Carrel + ανάλυση με δίκτυο τροφοδοσίας).
- `matching.py`: Smith chart, L-δίκτυο, stub, λ/4, εύρος ζώνης.
- `touchstone.py`: Touchstone I/O, CSV διαγραμμάτων, προσαρμογή συντονιστή.
- `problems.py`: γεννήτρια ασκήσεων με λύσεις, εξαγωγή PDF / Moodle XML / GIFT.
- `formulas.py`: + αντίδραση διπόλου, μιγαδική Zin, αμοιβαία εμπέδηση, G₁/G₁₂, εύρος ζώνης patch.

### Νέες σελίδες / New pages (18 → 37)
MoM δίπολο · βρόχοι · Taylor/WL · u–v · κβάντιση & βλάβες · σύζευξη & Z σάρωσης · Smith & προσαρμογή ·
Yagi (MoM) · LPDA · ανοίγματα · χοάνη · ανακλαστήρας · FDTD · μέτρηση vs θεωρία · εργαστήρια ·
πρόβλεψη → αποκάλυψη · γεννήτρια ασκήσεων.

### Έκδοση browser / Web edition
`web/`: Pyodide + Plotly, ίδιος κώδικας core, δίγλωσση, ένα αρχείο HTML (δουλεύει και offline-από-αρχείο
μετά την πρώτη φόρτωση των βιβλιοθηκών).
