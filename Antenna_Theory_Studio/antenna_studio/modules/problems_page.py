"""
Διδασκαλία — Γεννήτρια ασκήσεων: τυχαίες αριθμητικές ασκήσεις με έλεγχο απάντησης,
λύση βήμα-βήμα (LaTeX/mathtext) και εξαγωγή σετ σε PDF, Moodle XML και GIFT.
Επίσης εξαγωγή των ερωτήσεων πολλαπλής επιλογής του Quiz σε Moodle XML.
"""

import html
import random

from PySide6.QtWidgets import QLabel, QLineEdit, QFileDialog, QMessageBox

from ..core.mpl_canvas import ModulePage, combo, ispin, button
from ..core.equation import EquationView
from ..core import theme, problems as P
from ..core.i18n import tr


class ProblemGenerator(ModulePage):
    TITLE = ("Διδασκαλία · Γεννήτρια ασκήσεων με λύσεις", "Teaching · Problem generator with solutions")
    SUBTITLE = ("Άπειρες παραλλαγές: κάθε άσκηση λύνεται από τον ίδιο κώδικα που κινεί τα γραφήματα. "
                "Εξαγωγή σετ για εξετάσεις/εργασίες σε PDF ή απευθείας στο Moodle/eClass.",
                "Endless variants: each problem is solved by the same code that drives the plots. "
                "Export sets for exams/homework as PDF or directly to Moodle/eClass.")

    CHAPTERS = [None, "2", "4", "5", "6", "9", "14", "15"]

    def build_controls(self, form):
        self.chap = combo(form, tr("Κεφάλαιο:", "Chapter:"),
                          [tr("Όλα", "All")] + [tr(f"Κεφ. {c}", f"Ch. {c}") for c in self.CHAPTERS[1:]])
        self.seed = ispin(form, tr("Σπόρος (seed):", "Seed:"), 0, 99999, random.randint(0, 9999))
        button(form, tr("🎲 Νέα άσκηση", "🎲 New problem"), self._new)
        self.answer = QLineEdit(); self.answer.setPlaceholderText(tr("η απάντησή σου…", "your answer…"))
        self.answer.returnPressed.connect(self._check)
        form.addRow(QLabel(tr("Απάντηση:", "Answer:")), self.answer)
        button(form, tr("✔ Έλεγχος", "✔ Check"), self._check)
        button(form, tr("💡 Δείξε τη λύση", "💡 Show solution"), self._solution, secondary=True)
        self.feedback = theme.readout_label()
        form.addRow(self.feedback)
        form.addRow(theme.hline())
        self.count = ispin(form, tr("Ασκήσεις στο σετ:", "Problems in set:"), 1, 200, 10)
        button(form, tr("⤓ Σετ σε PDF (+ λύσεις)", "⤓ Set as PDF (+ solutions)"), lambda: self._export("pdf"))
        button(form, tr("⤓ Σετ σε Moodle XML", "⤓ Set as Moodle XML"), lambda: self._export("xml"))
        button(form, tr("⤓ Σετ σε GIFT", "⤓ Set as GIFT"), lambda: self._export("gift"))
        button(form, tr("⤓ Quiz πολλαπλής επιλογής → Moodle XML", "⤓ Multiple-choice quiz → Moodle XML"),
               self._export_mcq, secondary=True)

    def build_canvas(self):
        self.qlabel = QLabel()
        self.qlabel.setWordWrap(True)
        self.qlabel.setStyleSheet(f"font-size:17px; color:{theme.TEXT}; background:{theme.BG_PANEL};"
                                  f"border:1px solid {theme.GRID}; border-radius:8px; padding:14px;")
        self.canvas_container.addWidget(self.qlabel)
        self.eq = EquationView(figsize=(7, 4.5))
        self.canvas_container.addWidget(self.eq, stretch=1)
        self._new()

    def _chapter(self):
        return self.CHAPTERS[self.chap.currentIndex()]

    def _new(self):
        self.seed.blockSignals(True)
        self.seed.setValue(random.randint(0, 99999))
        self.seed.blockSignals(False)
        self.problem = P.generate(self._chapter(), self.seed.value())[0]
        p = self.problem
        self.qlabel.setText(f"<b>[{tr('Κεφ.', 'Ch.')} {p.chapter}] {html.escape(p.title)}</b><br><br>"
                            f"{html.escape(p.text)}<br><span style='color:{theme.TEXT_DIM}'>"
                            f"{tr('Μονάδα', 'Unit')}: {p.unit or '—'} · {tr('ανοχή', 'tolerance')} ±{p.tol*100:g}%</span>")
        self.answer.clear()
        self.feedback.setText(tr("Λύσε και γράψε το αποτέλεσμα.", "Solve it and type the result."))
        self.eq.show_lines([(tr("Η λύση είναι κρυμμένη", "The solution is hidden"), "title"),
                            (tr("Πάτα «Δείξε τη λύση» όταν τελειώσεις.", "Press “Show solution” when done."), "note")])

    def _check(self):
        try:
            v = float(self.answer.text().replace(",", ".").split()[0])
        except (ValueError, IndexError):
            self.feedback.setText(tr("Γράψε έναν αριθμό.", "Type a number."))
            return
        p = self.problem
        if p.check(v):
            self.feedback.setText(f"<span style='color:{theme.GOOD}'><b>✓ {tr('Σωστό!', 'Correct!')}</b></span> "
                                  f"({p.answer:.4g} {p.unit})")
        else:
            err = (v / p.answer - 1) * 100 if p.answer else float("nan")
            hint = ""
            if p.answer and abs(v / p.answer - 1e3) < 50 or p.answer and abs(v / p.answer - 1e-3) < 1e-4:
                hint = tr(" — έλεγξε τις μονάδες (×1000;)", " — check units (×1000?)")
            elif p.answer and abs(v + p.answer) < p.abs_tol:
                hint = tr(" — έλεγξε το πρόσημο", " — check the sign")
            self.feedback.setText(f"<span style='color:{theme.DANGER}'><b>✗ {tr('Όχι ακόμη', 'Not yet')}</b></span>"
                                  f" ({err:+.1f}%){hint}")

    def _solution(self):
        p = self.problem
        self.eq.show_lines([(p.title, "title")] + p.steps +
                           [(f"{tr('Απάντηση', 'Answer')}: {p.answer:.4g} {p.unit}", "note")])

    def _export(self, kind):
        n = self.count.value()
        probs = P.generate(self._chapter(), self.seed.value(), n)
        ext = {"pdf": "PDF (*.pdf)", "xml": "Moodle XML (*.xml)", "gift": "GIFT (*.txt *.gift)"}[kind]
        name = {"pdf": "problem_set.pdf", "xml": "problem_set.xml", "gift": "problem_set.gift.txt"}[kind]
        path, _ = QFileDialog.getSaveFileName(self, tr("Αποθήκευση", "Save"), name, ext)
        if not path:
            return
        if kind == "pdf":
            P.to_pdf(probs, path, tr("Θεωρία Κεραιών — Σετ ασκήσεων", "Antenna Theory — Problem set")
                     + f" (seed {self.seed.value()})")
        else:
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(P.to_moodle_xml(probs) if kind == "xml" else P.to_gift(probs))
        QMessageBox.information(self, "OK", tr(f"Αποθηκεύτηκαν {n} ασκήσεις.", f"Saved {n} problems."))

    def _export_mcq(self):
        from .quiz import ALL_GENS
        n = self.count.value()
        path, _ = QFileDialog.getSaveFileName(self, tr("Αποθήκευση", "Save"), "quiz_mcq.xml", "Moodle XML (*.xml)")
        if not path:
            return
        random.seed(self.seed.value())
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(mcq_to_moodle_xml([random.choice(ALL_GENS)() for _ in range(n)]))


def mcq_to_moodle_xml(items):
    """items: λίστα (κείμενο, επιλογές, σωστός δείκτης, επεξήγηση) από το quiz."""
    from ..core.i18n import translate
    out = ['<?xml version="1.0" encoding="UTF-8"?>', "<quiz>"]
    for i, (q, opts, ci, expl) in enumerate(items, 1):
        q, expl = translate(q), translate(expl)
        out.append('<question type="multichoice">'
                   f"<name><text>MCQ {i:02d}</text></name>"
                   f'<questiontext format="html"><text><![CDATA[<p>{html.escape(q)}</p>]]></text></questiontext>'
                   f'<generalfeedback format="html"><text><![CDATA[{html.escape(expl)}]]></text></generalfeedback>'
                   "<single>true</single><shuffleanswers>true</shuffleanswers><answernumbering>abc</answernumbering>")
        for k, o in enumerate(opts):
            out.append(f'<answer fraction="{100 if k == ci else 0}" format="html"><text><![CDATA[{html.escape(translate(o))}]]>'
                       "</text></answer>")
        out.append("</question>")
    out.append("</quiz>")
    return "\n".join(out)
