"""
core/problems.py — Γεννήτρια αριθμητικών ασκήσεων με πλήρεις λύσεις βήμα-βήμα.

Κάθε γεννήτρια παίρνει random.Random και επιστρέφει Problem: κείμενο (στη
γλώσσα του UI), απάντηση, μονάδα, ανοχή και βήματα λύσης (mathtext).
Εξαγωγή: Moodle XML (numerical), GIFT, PDF (φύλλο ασκήσεων + λύσεις).
Οι τιμές υπολογίζονται από τις ΙΔΙΕΣ συναρτήσεις του core (formulas, aperture, …).
"""

import html
import random
from dataclasses import dataclass, field

import numpy as np

from . import formulas as F
from . import aperture as AP
from . import wire_antennas as W
from .i18n import tr

C0 = F.C0


@dataclass
class Problem:
    chapter: str
    title: str
    text: str
    answer: float
    unit: str
    tol: float                     # σχετική ανοχή (π.χ. 0.02 = 2%)
    steps: list = field(default_factory=list)   # [(mathtext, kind)]

    @property
    def abs_tol(self):
        return abs(self.answer) * self.tol + 1e-12

    def check(self, value):
        return abs(value - self.answer) <= self.abs_tol


def _r(rng, choices):
    return rng.choice(choices)


# --------------------------------------------------------------------------
#  Γεννήτριες
# --------------------------------------------------------------------------

def p_far_field(rng):
    D = _r(rng, [0.3, 0.5, 0.6, 1.0, 1.2, 2.0])
    f = _r(rng, [1, 2.4, 5, 10, 12, 24])
    lam = C0 / (f * 1e9)
    R = 2 * D ** 2 / lam
    return Problem("2", tr("Όριο μακρινού πεδίου", "Far-field distance"),
                   tr(f"Κεραία με μέγιστη διάσταση D = {D:g} m λειτουργεί στα {f:g} GHz. "
                      f"Από ποια απόσταση (m) ισχύει το μακρινό πεδίο (σφάλμα φάσης π/8);",
                      f"An antenna with largest dimension D = {D:g} m operates at {f:g} GHz. "
                      f"Beyond what distance (m) does the far field apply (π/8 phase error)?"),
                   R, "m", 0.02,
                   [(r"$\lambda=c/f=%.4f$ m" % lam, "sub"),
                    (r"$R_{ff}=2D^2/\lambda$", "eq"),
                    (r"$R_{ff}=2(%.2f)^2/%.4f=%.2f$ m" % (D, lam, R), "result")])


def p_friis(rng):
    f = _r(rng, [0.9, 2.4, 5.8, 10])
    Rk = _r(rng, [0.5, 1, 2, 5, 10, 20])
    Pt = _r(rng, [10, 20, 27, 30])
    Gt = _r(rng, [2.15, 6, 10, 15, 20])
    Gr = _r(rng, [2.15, 6, 10, 15, 20])
    lam = C0 / (f * 1e9)
    fsl = 20 * np.log10(4 * np.pi * Rk * 1e3 / lam)
    Pr = Pt + Gt + Gr - fsl
    return Problem("2", tr("Ζεύξη Friis", "Friis link"),
                   tr(f"Πομπός {Pt} dBm, G_t = {Gt} dBi, G_r = {Gr} dBi, f = {f} GHz, R = {Rk} km, "
                      f"προσαρμοσμένες πολώσεις. Λαμβανόμενη ισχύς P_r (dBm);",
                      f"Transmitter {Pt} dBm, G_t = {Gt} dBi, G_r = {Gr} dBi, f = {f} GHz, R = {Rk} km, "
                      f"matched polarizations. Received power P_r (dBm)?"),
                   Pr, "dBm", 0.01,
                   [(r"$\lambda=%.4f$ m" % lam, "sub"),
                    (r"$FSL=20\log_{10}(4\pi R/\lambda)=%.2f$ dB" % fsl, "eq"),
                    (r"$P_r=P_t+G_t+G_r-FSL$", "eq"),
                    (r"$P_r=%g+%g+%g-%.2f=%.2f$ dBm" % (Pt, Gt, Gr, fsl, Pr), "result")])


def p_kraus(rng):
    h1 = _r(rng, [5, 8, 10, 15, 20, 30]); h2 = _r(rng, [5, 8, 10, 15, 20, 30])
    D = F.directivity_kraus(h1, h2)
    Ddb = 10 * np.log10(D)
    return Problem("2", tr("Κατευθυντικότητα (Kraus)", "Directivity (Kraus)"),
                   tr(f"Δέσμη-μολύβι με HPBW {h1}° και {h2}° στα δύο κύρια επίπεδα. D₀ (dBi);",
                      f"Pencil beam with HPBW {h1}° and {h2}° in the principal planes. D₀ (dBi)?"),
                   Ddb, "dBi", 0.01,
                   [(r"$D_0\approx 41253/(\Theta_1\Theta_2)$", "eq"),
                    (r"$D_0=41253/(%d\cdot%d)=%.1f$" % (h1, h2, D), "sub"),
                    (r"$D_0=10\log_{10}(%.1f)=%.2f$ dBi" % (D, Ddb), "result")])


def p_plf(rng):
    a = _r(rng, [15, 30, 45, 60, 75])
    plf = np.cos(np.radians(a)) ** 2
    return Problem("2", "PLF", tr(f"Γραμμικά πολωμένο κύμα προσπίπτει σε γραμμικά πολωμένη κεραία με γωνία "
                                   f"{a}° μεταξύ των διανυσμάτων πόλωσης. PLF (dB);",
                                   f"A linearly polarized wave hits a linearly polarized antenna with {a}° "
                                   f"between polarization vectors. PLF (dB)?"),
                   10 * np.log10(plf), "dB", 0.01,
                   [(r"$PLF=|\hat\rho_w\cdot\hat\rho_a|^2=\cos^2\psi_p$", "eq"),
                    (r"$PLF=\cos^2(%d^\circ)=%.4f$" % (a, plf), "sub"),
                    (r"$PLF=%.2f$ dB" % (10 * np.log10(plf)), "result")])


def p_radar(rng):
    f = _r(rng, [3, 5, 10]); sig = _r(rng, [0.1, 1, 10]); G = _r(rng, [20, 25, 30])
    R = _r(rng, [1, 2, 5, 10]); Pt = _r(rng, [40, 50, 60])
    lam = C0 / (f * 1e9)
    g = 10 ** (G / 10)
    ratio = sig * g * g / (4 * np.pi) * (lam / (4 * np.pi * (R * 1e3) ** 2)) ** 2
    Pr = Pt + 10 * np.log10(ratio)
    return Problem("2", tr("Εξίσωση ραντάρ", "Radar equation"),
                   tr(f"Μονοστατικό ραντάρ: P_t = {Pt} dBm, G = {G} dBi (ίδια κεραία), f = {f} GHz, "
                      f"στόχος σ = {sig} m² σε R = {R} km. P_r (dBm);",
                      f"Monostatic radar: P_t = {Pt} dBm, G = {G} dBi (same antenna), f = {f} GHz, "
                      f"target σ = {sig} m² at R = {R} km. P_r (dBm)?"),
                   Pr, "dBm", 0.01,
                   [(r"$\dfrac{P_r}{P_t}=\dfrac{\sigma G^2}{4\pi}\left(\dfrac{\lambda}{4\pi R^2}\right)^2$", "eq"),
                    (r"$\lambda=%.4f$ m, $G=%.0f$" % (lam, g), "sub"),
                    (r"$P_r/P_t=%.2f$ dB" % (10 * np.log10(ratio)), "sub"),
                    (r"$P_r=%.2f$ dBm" % Pr, "result")])


def p_dipole_vswr(rng):
    L = _r(rng, [0.25, 0.5, 0.75])
    Z0 = _r(rng, [50, 75, 300])
    Rin = F.dipole_input_resistance(L)
    v = F.vswr_from_R(Rin, Z0)
    return Problem("4", tr("Δίπολο — VSWR", "Dipole — VSWR"),
                   tr(f"Δίπολο μήκους l = {L}λ (αγνοήστε την αντίδραση) τροφοδοτείται από γραμμή {Z0} Ω. VSWR;",
                      f"A dipole of length l = {L}λ (ignore reactance) is fed by a {Z0} Ω line. VSWR?"),
                   v, "", 0.03,
                   [(r"$R_{in}=R_{r,max}/\sin^2(\pi l/\lambda)=%.1f\,\Omega$" % Rin, "eq"),
                    (r"$\Gamma=(R_{in}-Z_0)/(R_{in}+Z_0)=%.3f$" % ((Rin - Z0) / (Rin + Z0)), "sub"),
                    (r"$VSWR=(1+|\Gamma|)/(1-|\Gamma|)=%.2f$" % v, "result")])


def p_small_dipole(rng):
    n = _r(rng, [20, 25, 50, 100])
    Rr = F.Rr_infinitesimal(1 / n)
    return Problem("4", tr("Απειροστό δίπολο", "Infinitesimal dipole"),
                   tr(f"Αντίσταση ακτινοβολίας απειροστού διπόλου μήκους λ/{n} (Ω);",
                      f"Radiation resistance of an infinitesimal dipole of length λ/{n} (Ω)?"),
                   Rr, "Ω", 0.02,
                   [(r"$R_r=80\pi^2(l/\lambda)^2$", "eq"),
                    (r"$R_r=80\pi^2(1/%d)^2=%.4f\,\Omega$" % (n, Rr), "result")])


def p_small_loop(rng):
    C = _r(rng, [0.05, 0.08, 0.1, 0.15]); N = _r(rng, [1, 4, 8, 10])
    Rr = W.small_loop_Rr(C, N)
    return Problem("5", tr("Μικρός βρόχος", "Small loop"),
                   tr(f"Βρόχος {N} σπειρών με περιφέρεια C = {C}λ. Αντίσταση ακτινοβολίας (Ω);",
                      f"A loop of {N} turns with circumference C = {C}λ. Radiation resistance (Ω)?"),
                   Rr, "Ω", 0.02,
                   [(r"$R_r=20\pi^2(C/\lambda)^4N^2$", "eq"),
                    (r"$R_r=20\pi^2(%g)^4(%d)^2=%.4g\,\Omega$" % (C, N, Rr), "result")])


def p_uniform_array(rng):
    N = _r(rng, [8, 10, 16, 20]); d = _r(rng, [0.25, 0.5, 0.75])
    D = F.uniform_directivity_broadside(N, d)
    return Problem("6", tr("Ομοιόμορφη broadside", "Uniform broadside"),
                   tr(f"Ομοιόμορφη broadside στοιχειοκεραία N = {N}, d = {d}λ. D₀ (dBi) με την προσέγγιση μεγάλου N;",
                      f"Uniform broadside array N = {N}, d = {d}λ. D₀ (dBi) using the large-N approximation?"),
                   10 * np.log10(D), "dBi", 0.01,
                   [(r"$D_0\approx 2N\,d/\lambda$", "eq"),
                    (r"$D_0=2(%d)(%g)=%.1f$" % (N, d, D), "sub"),
                    (r"$D_0=%.2f$ dBi" % (10 * np.log10(D)), "result")])


def p_dolph_x0(rng):
    N = _r(rng, [5, 6, 8, 10]); s = _r(rng, [20, 25, 30, 40])
    _, x0, R0 = F.dolph_tschebyscheff_coeffs(N, s)
    return Problem("6", "Dolph–Tschebyscheff x₀",
                   tr(f"Σχεδίαση Dolph–Tschebyscheff N = {N}, SLL = −{s} dB. Βρείτε x₀.",
                      f"Dolph–Tschebyscheff design N = {N}, SLL = −{s} dB. Find x₀."),
                   x0, "", 0.005,
                   [(r"$R_0=10^{%d/20}=%.3f$" % (s, R0), "sub"),
                    (r"$x_0=\cosh\left[\dfrac{\cosh^{-1}R_0}{N-1}\right]$", "eq"),
                    (r"$x_0=\cosh(%.4f/%d)=%.4f$" % (np.arccosh(R0), N - 1, x0), "result")])


def p_hansen(rng):
    N = _r(rng, [5, 10, 20]); d = _r(rng, [0.2, 0.25, 0.3])
    b = F.beta_hansen_woodyard(d, N)
    return Problem("6", "Hansen–Woodyard",
                   tr(f"End-fire Hansen–Woodyard (μέγιστο στο θ=0°), N = {N}, d = {d}λ. Προοδευτική φάση β (μοίρες);",
                      f"Hansen–Woodyard end-fire (maximum at θ=0°), N = {N}, d = {d}λ. Progressive phase β (degrees)?"),
                   b, "°", 0.01,
                   [(r"$\beta=-(kd+\pi/N)$", "eq"),
                    (r"$kd=360^\circ\cdot%g=%.1f^\circ,\ \pi/N=%.1f^\circ$" % (d, 360 * d, 180 / N), "sub"),
                    (r"$\beta=%.1f^\circ$" % b, "result")])


def p_grating(rng):
    t = _r(rng, [15, 30, 45, 60])
    dmax = 1 / (1 + np.sin(np.radians(t)))
    return Problem("6", tr("Grating lobes", "Grating lobes"),
                   tr(f"Γραμμική στοιχειοκεραία σαρώνει έως {t}° από broadside. Μέγιστο d/λ χωρίς grating lobes;",
                      f"A linear array scans up to {t}° from broadside. Maximum d/λ without grating lobes?"),
                   dmax, "λ", 0.01,
                   [(r"$d/\lambda<1/(1+|\sin\theta_0|)$", "eq"),
                    (r"$d/\lambda<1/(1+\sin%d^\circ)=%.3f$" % (t, dmax), "result")])


def p_patch(rng):
    f = _r(rng, [2.4, 2.45, 3.5, 5.8]); er = _r(rng, [2.2, 3.0, 4.4]); h = _r(rng, [0.787, 1.52, 1.6])
    d = F.patch_design(f * 1e9, er, h * 1e-3)
    return Problem("14", tr("Patch — μήκος L", "Patch — length L"),
                   tr(f"Ορθογώνιο patch στα {f} GHz, εr = {er}, h = {h} mm (W από τον τύπο σχεδίασης). Μήκος L (mm);",
                      f"Rectangular patch at {f} GHz, εr = {er}, h = {h} mm (W from the design formula). Length L (mm)?"),
                   d["L"] * 1e3, "mm", 0.01,
                   [(r"$W=\dfrac{c}{2f_r}\sqrt{\dfrac{2}{\varepsilon_r+1}}=%.2f$ mm" % (d["W"] * 1e3), "eq"),
                    (r"$\varepsilon_{reff}=%.3f$" % d["eps_reff"], "sub"),
                    (r"$\Delta L=%.3f$ mm" % (d["dL"] * 1e3), "sub"),
                    (r"$L=\dfrac{c}{2f_r\sqrt{\varepsilon_{reff}}}-2\Delta L=%.2f$ mm" % (d["L"] * 1e3), "result")])


def p_inset(rng):
    f = _r(rng, [2.4, 5.8]); er = _r(rng, [2.2, 4.4]); h = _r(rng, [0.787, 1.6]); R = _r(rng, [50, 75])
    d = F.patch_design(f * 1e9, er, h * 1e-3)
    y0 = F.inset_feed_position(d["Rin"], R, d["L"])
    return Problem("14", tr("Patch — inset feed", "Patch — inset feed"),
                   tr(f"Patch {f} GHz, εr = {er}, h = {h} mm, Rin(ακμή) = {d['Rin']:.1f} Ω (με G₁₂). "
                      f"Βάθος εσοχής y₀ (mm) για {R} Ω;",
                      f"Patch {f} GHz, εr = {er}, h = {h} mm, Rin(edge) = {d['Rin']:.1f} Ω (with G₁₂). "
                      f"Inset depth y₀ (mm) for {R} Ω?"),
                   y0 * 1e3, "mm", 0.02,
                   [(r"$R_{in}(y_0)=R_{in}(0)\cos^2(\pi y_0/L)$", "eq"),
                    (r"$L=%.2f$ mm" % (d["L"] * 1e3), "sub"),
                    (r"$y_0=\dfrac{L}{\pi}\cos^{-1}\sqrt{%d/%.1f}=%.2f$ mm" % (R, d["Rin"], y0 * 1e3), "result")])


def p_reflector(rng):
    D = _r(rng, [0.6, 1.2, 2.4, 3.0]); f = _r(rng, [4, 12, 20]); e = _r(rng, [0.55, 0.6, 0.65, 0.7])
    G = AP.reflector_gain_dB(D, f * 1e9, e)
    return Problem("15", tr("Κέρδος ανακλαστήρα", "Reflector gain"),
                   tr(f"Παραβολικό κάτοπτρο D = {D} m στα {f} GHz με απόδοση ανοίγματος {int(e*100)}%. Κέρδος (dBi);",
                      f"Parabolic dish D = {D} m at {f} GHz with {int(e*100)}% aperture efficiency. Gain (dBi)?"),
                   G, "dBi", 0.005,
                   [(r"$G=\varepsilon_{ap}(\pi D/\lambda)^2$", "eq"),
                    (r"$\lambda=%.4f$ m" % (C0 / (f * 1e9)), "sub"),
                    (r"$G=%.2f$ dBi" % G, "result")])


def p_qwt(rng):
    R = _r(rng, [12.5, 25, 100, 150, 200]); Z0 = _r(rng, [50, 75])
    Z1 = np.sqrt(R * Z0)
    return Problem("9", tr("Μετασχηματιστής λ/4", "Quarter-wave transformer"),
                   tr(f"Πραγματικό φορτίο {R} Ω προσαρμόζεται σε γραμμή {Z0} Ω με μετασχηματιστή λ/4. Z₁ (Ω);",
                      f"A real load of {R} Ω is matched to a {Z0} Ω line with a λ/4 transformer. Z₁ (Ω)?"),
                   Z1, "Ω", 0.01,
                   [(r"$Z_1=\sqrt{Z_0R_L}$", "eq"), (r"$Z_1=\sqrt{%g\cdot%g}=%.2f\,\Omega$" % (Z0, R, Z1), "result")])


GENERATORS = {
    "2": [p_far_field, p_friis, p_kraus, p_plf, p_radar],
    "4": [p_dipole_vswr, p_small_dipole],
    "5": [p_small_loop],
    "6": [p_uniform_array, p_dolph_x0, p_hansen, p_grating],
    "9": [p_qwt],
    "14": [p_patch, p_inset],
    "15": [p_reflector],
}


def generate(chapter=None, seed=None, n=1):
    rng = random.Random(seed)
    pool = [g for k, v in GENERATORS.items() if chapter in (None, k) for g in v]
    return [rng.choice(pool)(rng) for _ in range(n)]


# --------------------------------------------------------------------------
#  Εξαγωγή
# --------------------------------------------------------------------------

def _plain(m):
    """Χοντρική μετατροπή mathtext → απλό κείμενο για Moodle/GIFT."""
    s = m.replace("$", "")
    for a, b in ((r"\dfrac", "frac"), (r"\left", ""), (r"\right", ""), (r"\,", " "), (r"\ ", " "),
                 (r"\cdot", "·"), (r"\pi", "π"), (r"\lambda", "λ"), (r"\sigma", "σ"), (r"\beta", "β"),
                 (r"\Gamma", "Γ"), (r"\Theta", "Θ"), (r"\theta", "θ"), (r"\varepsilon", "ε"),
                 (r"\hat\rho", "ρ̂"), (r"\Omega", "Ω"), (r"^\circ", "°"), (r"\sqrt", "√"), (r"\cos", "cos"),
                 (r"\sin", "sin"), (r"\cosh", "cosh"), (r"\log", "log"), (r"\Delta", "Δ"), (r"\approx", "≈"),
                 ("{", "("), ("}", ")")):
        s = s.replace(a, b)
    return s


def to_moodle_xml(problems, category="Antenna Theory Studio"):
    out = ['<?xml version="1.0" encoding="UTF-8"?>', "<quiz>",
           f'<question type="category"><category><text>$course$/{html.escape(category)}</text></category></question>']
    for i, p in enumerate(problems, 1):
        sol = "<br>".join(html.escape(_plain(s)) for s, _ in p.steps)
        out.append(
            '<question type="numerical">'
            f"<name><text>{i:02d} · {html.escape(p.title)}</text></name>"
            f'<questiontext format="html"><text><![CDATA[<p>{html.escape(p.text)}</p>'
            f'<p>[{html.escape(p.unit)}]</p>]]></text></questiontext>'
            f'<generalfeedback format="html"><text><![CDATA[{sol}]]></text></generalfeedback>'
            "<defaultgrade>1</defaultgrade><penalty>0.1</penalty>"
            f'<answer fraction="100" format="moodle_auto_format"><text>{p.answer:.6g}</text>'
            f"<tolerance>{p.abs_tol:.6g}</tolerance><feedback format=\"html\"><text></text></feedback></answer>"
            "</question>")
    out.append("</quiz>")
    return "\n".join(out)


def _gift_escape(s):
    for c in "~=#{}:":
        s = s.replace(c, "\\" + c)
    return s


def to_gift(problems):
    lines = []
    for i, p in enumerate(problems, 1):
        sol = " | ".join(_plain(s) for s, _ in p.steps)
        lines.append(f"::{i:02d} {_gift_escape(p.title)}::{_gift_escape(p.text)} [{_gift_escape(p.unit)}] "
                     f"{{#{p.answer:.6g}:{p.abs_tol:.6g}#{_gift_escape(sol)}}}")
        lines.append("")
    return "\n".join(lines)


def to_pdf(problems, path, title="Antenna Theory — Problem set", with_solutions=True):
    from matplotlib.backends.backend_pdf import PdfPages
    from matplotlib.figure import Figure
    import textwrap
    with PdfPages(path) as pdf:
        def new_page():
            fig = Figure(figsize=(8.27, 11.69))
            ax = fig.add_axes([0.08, 0.04, 0.84, 0.92]); ax.axis("off")
            return fig, ax
        fig, ax = new_page(); y = 1.0
        ax.text(0, y, title, fontsize=15, weight="bold", va="top"); y -= 0.05
        for i, p in enumerate(problems, 1):
            body = textwrap.wrap(p.text, 95)
            need = 0.03 + 0.022 * len(body)
            if y - need < 0:
                pdf.savefig(fig); fig, ax = new_page(); y = 1.0
            ax.text(0, y, f"{i}. [{tr('Κεφ.', 'Ch.')} {p.chapter}] {p.title}", fontsize=10.5, weight="bold", va="top")
            y -= 0.026
            for line in body:
                ax.text(0.03, y, line, fontsize=9.5, va="top"); y -= 0.02
            y -= 0.012
        pdf.savefig(fig)
        if with_solutions:
            fig, ax = new_page(); y = 1.0
            ax.text(0, y, tr("Λύσεις", "Solutions"), fontsize=15, weight="bold", va="top"); y -= 0.05
            for i, p in enumerate(problems, 1):
                need = 0.035 + 0.032 * len(p.steps)
                if y - need < 0:
                    pdf.savefig(fig); fig, ax = new_page(); y = 1.0
                ax.text(0, y, f"{i}. {p.title}  →  {p.answer:.4g} {p.unit}", fontsize=10.5, weight="bold",
                        va="top", color="#00785f"); y -= 0.03
                for s, kind in p.steps:
                    try:
                        ax.text(0.04, y, s, fontsize=10, va="top")
                    except Exception:
                        ax.text(0.04, y, _plain(s), fontsize=10, va="top")
                    y -= 0.032
                y -= 0.01
            pdf.savefig(fig)
