"""
Διδασκαλία — Πρόβλεψη → αποκάλυψη: ο φοιτητής βλέπει τις παραμέτρους, ΔΙΑΛΕΓΕΙ ποιο
από 4 διαγράμματα είναι το σωστό και μετά βλέπει την εξήγηση. Οι λάθος επιλογές
αντιστοιχούν σε συνηθισμένες παρανοήσεις (πρόσημο β, d διπλάσιο, πρόσημο ειδώλου…).
"""

import random
import numpy as np
from PySide6.QtWidgets import QPushButton, QHBoxLayout, QWidget, QLabel

from ..core.mpl_canvas import MplCanvas, ModulePage, combo, button
from ..core import theme
from ..core import formulas as F
from ..core.i18n import tr

TH = np.linspace(0, np.pi, 721)


def _af(N, d, beta_deg, taper=None):
    a = F.array_factor_uniform(TH, N, d, beta_deg, taper)
    return a / max(a.max(), 1e-12)


def s_array(rng):
    N = rng.choice([4, 6, 8]); d = rng.choice([0.25, 0.5]); b = rng.choice([-90, -45, 45, 90])
    if d == 0.25:
        b = rng.choice([-90, 90])
    good = _af(N, d, b)
    opts = [(good, ""),
            (_af(N, d, -b), tr("πρόσημο β ανάποδα: ο λοβός πάει στην αντίθετη πλευρά",
                               "flipped sign of β: the lobe goes to the other side")),
            (_af(N, 2 * d, b), tr("d διπλάσιο: εμφανίζονται grating lobes", "doubled d: grating lobes appear")),
            (_af(N, d, 0), tr("β = 0 ⇒ broadside — η φάση στρέφει τη δέσμη", "β = 0 ⇒ broadside — phase steers the beam"))]
    text = tr(f"Ομοιόμορφη στοιχειοκεραία κατά z: N = {N}, d = {d}λ, β = {b}°. Ποιο είναι το |AF(θ)|;",
              f"Uniform array along z: N = {N}, d = {d}λ, β = {b}°. Which is |AF(θ)|?")
    th0 = np.degrees(np.arccos(np.clip(-np.radians(b) / (2 * np.pi * d), -1, 1)))
    expl = tr(f"Μέγιστο όταν ψ = kd·cosθ + β = 0 ⇒ cosθ₀ = −β/kd ⇒ θ₀ = {th0:.1f}°.",
              f"Maximum where ψ = kd·cosθ + β = 0 ⇒ cosθ₀ = −β/kd ⇒ θ₀ = {th0:.1f}°.")
    return text, opts, expl


def s_dipole(rng):
    Ls = [0.5, 1.0, 1.25, 1.5, 2.0]
    L = rng.choice(Ls)
    pat = lambda l: F.finite_dipole_pattern(TH, l) / max(F.finite_dipole_pattern(TH, l).max(), 1e-12)
    others = [x for x in Ls if x != L]
    rng.shuffle(others)
    opts = [(pat(L), "")] + [(pat(x), tr(f"αυτό είναι για l = {x}λ", f"this one is for l = {x}λ")) for x in others[:3]]
    text = tr(f"Δίπολο μήκους l = {L}λ (κατά z). Ποιο είναι το διάγραμμα |E(θ)|;",
              f"Dipole of length l = {L}λ (along z). Which is the |E(θ)| pattern?")
    expl = tr("l ≤ λ: ένας λοβός στο broadside (στενεύει με l)· l = 1.25λ: μέγιστη κατευθυντικότητα με μικρούς "
              "πλευρικούς· l = 1.5λ, 2λ: διάσπαση λοβών, l = 2λ μηδέν στο broadside.",
              "l ≤ λ: single broadside lobe (narrowing with l); l = 1.25λ: maximum directivity with small "
              "sidelobes; l = 1.5λ, 2λ: lobe splitting, l = 2λ null at broadside.")
    return text, opts, expl


def s_image(rng):
    h = rng.choice([0.25, 0.5, 0.75, 1.0])
    vert = rng.choice([True, False])
    def p(hh, v):
        a = F.image_array_factor(TH, hh, v) * (np.abs(np.sin(TH)) if v else 1.0)
        a = np.where(TH <= np.pi / 2, a, 0.0)
        return a / max(a.max(), 1e-12)
    others_h = [x for x in (0.25, 0.5, 0.75, 1.0) if x != h]
    opts = [(p(h, vert), ""),
            (p(h, not vert), tr("λάθος πρόσημο ειδώλου (κατακόρυφο +1, οριζόντιο −1)",
                                "wrong image sign (vertical +1, horizontal −1)")),
            (p(others_h[0], vert), tr(f"αυτό είναι για h = {others_h[0]}λ", f"this one is for h = {others_h[0]}λ")),
            (p(others_h[1], vert), tr(f"αυτό είναι για h = {others_h[1]}λ", f"this one is for h = {others_h[1]}λ"))]
    kind = tr("κατακόρυφο", "vertical") if vert else tr("οριζόντιο", "horizontal")
    text = tr(f"Μικρό {kind} δίπολο σε ύψος h = {h}λ πάνω από άπειρο PEC. Διάγραμμα στο επίπεδο x–z (άνω ημιχώρος);",
              f"Small {kind} dipole at height h = {h}λ above infinite PEC. Pattern in the x–z plane (upper half-space)?")
    expl = tr("Είδωλο: κατακόρυφο → +1 ⇒ AF = 2cos(kh cosθ)· οριζόντιο → −1 ⇒ AF = 2sin(kh cosθ). "
              "Κάθε λ/2 ύψους προσθέτει ένα λοβό.",
              "Image: vertical → +1 ⇒ AF = 2cos(kh cosθ); horizontal → −1 ⇒ AF = 2sin(kh cosθ). "
              "Every λ/2 of height adds a lobe.")
    return text, opts, expl


def s_two_element(rng):
    d = 0.25; b = rng.choice([-90, 90])
    good = _af(2, d, b)
    opts = [(good, ""),
            (_af(2, d, -b), tr("πρόσημο β ανάποδα — η καρδιοειδής κοιτάζει αντίθετα", "flipped β — the cardioid points the other way")),
            (_af(2, d, 0), tr("β = 0 ⇒ σχεδόν ισοτροπικό στο d = λ/4", "β = 0 ⇒ nearly isotropic at d = λ/4")),
            (_af(2, 0.5, 0), tr("d = λ/2, β = 0 ⇒ broadside οκτάρι", "d = λ/2, β = 0 ⇒ broadside figure-eight"))]
    text = tr(f"Δύο ισοτροπικά στοιχεία κατά z, d = λ/4, β = {b}°. |AF(θ)|;",
              f"Two isotropic elements along z, d = λ/4, β = {b}°. |AF(θ)|?")
    expl = tr("d = λ/4 με β = ∓90°: καρδιοειδής (end-fire), μηδέν στην αντίθετη κατεύθυνση — η βάση των "
              "ανακλαστήρων Yagi και των «phased» δομών.",
              "d = λ/4 with β = ∓90°: cardioid (end-fire), null in the opposite direction — the basis of Yagi "
              "reflectors and phased structures.")
    return text, opts, expl


def s_taper(rng):
    N = rng.choice([6, 8, 10])
    target = rng.choice(["binomial", "dolph", "uniform"])
    pats = {"uniform": _af(N, 0.5, 0), "binomial": _af(N, 0.5, 0, F.binomial_coeffs(N)),
            "dolph": _af(N, 0.5, 0, F.dolph_tschebyscheff_coeffs(N, 25)[0])}
    names = {"uniform": tr("ομοιόμορφη", "uniform"), "binomial": tr("διωνυμική", "binomial"),
             "dolph": "Dolph −25 dB"}
    opts = [(pats[target], "")]
    for k in pats:
        if k != target:
            opts.append((pats[k], tr(f"αυτό είναι {names[k]}", f"this is {names[k]}")))
    opts.append((_af(N // 2, 0.5, 0), tr(f"αυτό είναι ομοιόμορφη με N = {N//2}", f"this is uniform with N = {N//2}")))
    text = tr(f"Broadside στοιχειοκεραία N = {N}, d = λ/2 με κατανομή «{names[target]}». Ποιο διάγραμμα;",
              f"Broadside array N = {N}, d = λ/2 with “{names[target]}” excitation. Which pattern?")
    expl = tr("Ομοιόμορφη: στενότερη δέσμη, −13.5 dB· Dolph: ίσοι πλευρικοί στη στάθμη· διωνυμική: κανένας "
              "πλευρικός, φαρδύτερη δέσμη.",
              "Uniform: narrowest beam, −13.5 dB; Dolph: equal sidelobes at the level; binomial: no sidelobes, "
              "widest beam.")
    return text, opts, expl


SCENARIOS = [("Στοιχειοκεραία & β", "Array & β", s_array), ("Δίπολο & μήκος", "Dipole & length", s_dipole),
             ("Είδωλα", "Images", s_image), ("Δύο στοιχεία λ/4", "Two elements λ/4", s_two_element),
             ("Κατανομή διέγερσης", "Excitation taper", s_taper)]


class PredictReveal(ModulePage):
    TITLE = ("Διδασκαλία · Πρόβλεψη → αποκάλυψη", "Teaching · Predict → reveal")
    SUBTITLE = ("Πρώτα πρόβλεψε, μετά δες. Κάθε λάθος επιλογή είναι μια πραγματική, συχνή παρανόηση — "
                "η εξήγηση λέει ποια.",
                "Predict first, then look. Each wrong option is a real, common misconception — "
                "the explanation tells you which.")

    def build_controls(self, form):
        self.kind = combo(form, tr("Θέμα:", "Topic:"), [tr("Τυχαίο", "Random")] + [tr(a, b) for a, b, _ in SCENARIOS])
        button(form, tr("➜ Νέο σενάριο", "➜ New scenario"), self._new)
        self.score = theme.readout_label(); form.addRow(self.score)
        self.expl = theme.readout_label(); form.addRow(self.expl)
        self.n_ok = self.n_all = 0

    def build_canvas(self):
        self.prompt = QLabel(); self.prompt.setWordWrap(True)
        self.prompt.setStyleSheet(f"font-size:16px; color:{theme.TEXT}; padding:6px;")
        self.canvas_container.addWidget(self.prompt)
        self.canvas = MplCanvas(nrows=2, ncols=2, projection="polar", figsize=(8, 7))
        self.canvas_container.addWidget(self.canvas, stretch=1)
        row = QWidget(); lay = QHBoxLayout(row); lay.setContentsMargins(0, 0, 0, 0)
        self.btns = []
        for k, L in enumerate("ABCD"):
            b = QPushButton(L); b.clicked.connect(lambda _=False, i=k: self._answer(i))
            lay.addWidget(b); self.btns.append(b)
        self.canvas_container.addWidget(row)
        self._new()

    def _new(self):
        rng = random.Random()
        k = self.kind.currentIndex()
        fn = rng.choice(SCENARIOS)[2] if k == 0 else SCENARIOS[k - 1][2]
        text, opts, expl = fn(rng)
        order = list(range(4)); rng.shuffle(order)
        self.opts = [opts[i] for i in order]
        self.correct = order.index(0)
        self.explanation = expl
        self.answered = False
        self.prompt.setText("<b>" + tr("Πρόβλεψη:", "Predict:") + "</b> " + text)
        self.expl.setText(tr("Διάλεξε A–D.", "Pick A–D."))
        self._draw()

    def _draw(self, chosen=None):
        for i, ax in enumerate(self.canvas.axes):
            ax.clear()
            p, _ = self.opts[i]
            full = np.concatenate([TH, TH + np.pi])
            r = np.concatenate([p, p[::-1]])
            col = theme.ACCENT4
            if self.answered:
                col = theme.GOOD if i == self.correct else (theme.DANGER if i == chosen else theme.TEXT_DIM)
            ax.plot(full, r, color=col, lw=2.2)
            theme.fill(ax, full, r, color=col, alpha=0.15)
            theme.style_polar(ax, "ABCD"[i], 1.05)
            ax.set_yticklabels([])
        self.canvas.refresh()

    def _answer(self, i):
        if self.answered:
            return
        self.answered = True
        self.n_all += 1
        ok = i == self.correct
        self.n_ok += ok
        msg = (f"<span style='color:{theme.GOOD}'><b>✓ {tr('Σωστό!', 'Correct!')}</b></span><br>" if ok else
               f"<span style='color:{theme.DANGER}'><b>✗ {tr('Όχι', 'No')} — {tr('σωστό το', 'correct is')} "
               f"{'ABCD'[self.correct]}</b></span><br><i>{self.opts[i][1]}</i><br>")
        self.expl.setText(msg + self.explanation)
        self.score.setText(f"<b>{tr('Σκορ', 'Score')}:</b> {self.n_ok} / {self.n_all}")
        self._draw(chosen=i)

    def update_plot(self):
        pass
