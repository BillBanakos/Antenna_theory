# Antenna Theory Studio — Web edition

Έκδοση browser χωρίς εγκατάσταση: ο **ίδιος** κώδικας Python του `antenna_studio/core`
τρέχει στον browser μέσω [Pyodide](https://pyodide.org) (NumPy + SciPy σε WebAssembly),
με γραφήματα Plotly. Σελίδες: δίπολο (MoM), στοιχειοκεραίες, patch, χοάνη, Smith & προσαρμογή,
ασκήσεις (με εξαγωγή Moodle XML / GIFT). Ελληνικά / English.

```bash
python web/build.py          # -> web/_build/index.html (ένα αρχείο, ο κώδικας Python ενσωματωμένος)
```

- Ανοίξτε το `web/_build/index.html` σε Chrome/Edge/Firefox (χρειάζεται internet την πρώτη φορά
  για Pyodide/Plotly από CDN· ~30 MB, μετά από cache).
- **GitHub Pages:** το workflow `.github/workflows/pages.yml` το χτίζει και το δημοσιεύει σε κάθε push
  στο `main`. Μία φορά: Settings → Pages → Source: **GitHub Actions**. Διεύθυνση:
  `https://billbanakos.github.io/Antenna_theory/`.

Αρχεία: `app.html` (UI), `webapi.py` (JSON πάνω από το core), `build.py` (συναρμολόγηση).
Οι εκδόσεις CDN είναι καρφωμένες (Pyodide 0.27.7, Plotly 2.35.2, KaTeX 0.16.11)· οι έλεγχοι του core
περνούν και με τις εκδόσεις NumPy 2.0.2 / SciPy 1.14.1 του Pyodide.
