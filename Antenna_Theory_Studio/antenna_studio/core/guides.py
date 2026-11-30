"""
core/guides.py — Πλήρης δίγλωσσος (EL / EN) Οδηγός Φοιτητή & Έξυπνα Tooltips
για ΟΛΕΣ τις 40 σελίδες του Antenna Theory Studio.

Κάθε σελίδα έχει:
  • see      : Τι ακριβώς βλέπεις στα γραφήματα & στο ζωντανό κύμα
  • controls : Τι κάνει κάθε ολισθητής / επιλογή / κουμπί στη σελίδα
  • try_this : Ένα σύντομο πείραμα 30 δευτερολέπτων για άμεση κατανόηση
Επιπλέον παρέχει αυτόματα tooltips για παραμέτρους, κουμπιά και KPI badges.
"""

from .i18n import tr


# ---------------------------------------------------------------------------
#  Οδηγός ανά κλάση σελίδας (40 / 40) — (el, en)
# ---------------------------------------------------------------------------

PAGE_GUIDES = {
    "Chapter1Radiation": dict(
        see=(
            "Βλέπεις το <b>στάσιμο κύμα ρεύματος I(z', t)</b> να ταλαντώνεται πάνω σε ένα λεπτό δίπολο. "
            "Η διακεκομμένη πορτοκαλί γραμμή είναι η περιβάλλουσα |I|, η κόκκινη τελεία είναι το σημείο "
            "τροφοδοσίας (κέντρο) και το ζωντανό κύμα δείχνει πώς ακτινοβολεί το δίπολο στον χώρο.",
            "You are viewing the <b>standing current wave I(z', t)</b> oscillating along a thin dipole. "
            "The dashed orange curve is the amplitude envelope |I|, the pink dot is the centre feedpoint, "
            "and the live wave card shows the resulting radiated wavefronts.",
        ),
        controls=(
            "<b>Προεπιλογή / l/λ:</b> αλλάζει το ηλεκτρικό μήκος του διπόλου. "
            "<b>Περιβάλλουσα:</b> δείχνει το μέγιστο πλάτος σε κάθε σημείο. "
            "<b>Δεσμίδες φορτίου:</b> δείχνει τα εναλλασσόμενα + / − φορτία ανά λ/2.",
            "<b>Preset / l/λ:</b> changes the dipole's electrical length. "
            "<b>Envelope:</b> shows peak current amplitude everywhere. "
            "<b>Charge bunches:</b> marks alternating + / − charge regions every λ/2.",
        ),
        try_this=(
            "Επίλεξε <b>l = λ/2</b> (μέγιστο ρεύμα στο κέντρο ⇒ 73 Ω) και μετά <b>l = λ</b> "
            "(μηδενικό ρεύμα στο κέντρο ⇒ πολύ υψηλή εμπέδηση!).",
            "Compare <b>l = λ/2</b> (maximum current at centre ⇒ 73 Ω) with <b>l = λ</b> "
            "(zero current at the centre ⇒ very high input impedance!).",
        ),
    ),
    "Chapter2Pattern": dict(
        see=(
            "Πάνω: το <b>3D διάγραμμα ακτινοβολίας</b> της κεραίας (πού στέλνει την ισχύ στον 3D χώρο). "
            "Κάτω: η <b>2D πολική τομή</b> με τον κύριο λοβό, τους πλευρικούς λοβούς, τους μηδενισμούς "
            "(nulls) και το εύρος δέσμης HPBW (−3 dB).",
            "Top: the antenna's <b>3D radiation lobe</b> in space. "
            "Bottom: a <b>2D polar slice</b> showing the main lobe, sidelobes, nulls (zero-radiation directions), "
            "and the −3 dB Half-Power Beamwidth (HPBW).",
        ),
        controls=(
            "<b>Διάγραμμα:</b> επιλογή τύπου κεραίας. <b>l/λ:</b> μήκος διπόλου. "
            "<b>n (cosⁿθ):</b> πόσο «στενή» είναι η δέσμη. <b>dB κλίμακα:</b> αποκαλύπτει αδύναμους πλευρικούς λοβούς.",
            "<b>Pattern:</b> choose antenna family. <b>l/λ:</b> dipole length. "
            "<b>Exponent n:</b> controls beam sharpness. <b>dB scale:</b> makes weak sidelobes easy to inspect.",
        ),
        try_this=(
            "Βάλε «Πεπερασμένο δίπολο» και ανέβασε το <b>l/λ στο 1.25 λ</b> (μέγιστη κατευθυντικότητα) "
            "και μετά στο <b>1.50 λ</b> (η δέσμη σπάει σε πολλούς λοβούς!).",
            "Choose Finite Dipole and slide <b>l/λ to 1.25 λ</b> (peak broadside gain), then to <b>1.50 λ</b> "
            "(watch the main lobe split into multiple lobes!).",
        ),
    ),
    "Chapter2Regions": dict(
        see=(
            "Δείχνει τις <b>3 πεδιακές περιοχές</b> γύρω από μια κεραία διαστάσεων D: "
            "αντιδραστικό κοντινό (αποθηκευμένη ενέργεια), Fresnel (ακτινοβολούμενο κοντινό) "
            "και Fraunhofer (μακρινό πεδίο όπου ισχύει το τελικό διάγραμμα ακτινοβολίας).",
            "Shows the <b>3 field zones</b> around an antenna of size D: Reactive Near-Field (stored energy), "
            "Fresnel (radiating near-field), and Fraunhofer Far-Field (where the radiation pattern stabilizes).",
        ),
        controls=(
            "<b>Διάσταση D</b> & <b>Συχνότητα f:</b> καθορίζουν το όριο μακρινού πεδίου R_ff = 2D²/λ.",
            "<b>Size D</b> & <b>Frequency f:</b> determine the far-field boundary R_ff = 2D²/λ.",
        ),
        try_this=(
            "Διπλασίασε τη διάσταση <b>D</b> και δες ότι το όριο μακρινού πεδίου <b>τετραπλασιάζεται (×4)</b>!",
            "Double the antenna size <b>D</b> and notice the far-field distance <b>quadruples (×4)</b>!",
        ),
    ),
    "Chapter2Directivity": dict(
        see=(
            "Συγκρίνει την <b>ακριβή αριθμητική κατευθυντικότητα D₀</b> με τις γρήγορες προσεγγίσεις "
            "Kraus και Tai–Pereira. Όσο πιο στενή η δέσμη (μικρότερο HPBW), τόσο μεγαλύτερο το D₀ (σε dBi).",
            "Compares <b>exact numerical directivity D₀</b> against fast textbook approximations (Kraus, Tai–Pereira). "
            "A narrower beam (smaller HPBW) concentrates power and raises D₀ (in dBi).",
        ),
        controls=(
            "Άλλαξε τα <b>HPBW</b> ή τον εκθέτη <b>n</b> για να δεις πώς μεταβάλλεται η στερεά γωνία Ω_A και το D₀.",
            "Adjust <b>HPBW</b> or exponent <b>n</b> to see how beam solid angle Ω_A and D₀ change.",
        ),
        try_this=(
            "Μείωσε στο μισό και τα δύο HPBW (Θ₁, Θ₂) και επιβεβαίωσε ότι η κατευθυντικότητα αυξάνεται κατά <b>+6 dB</b>.",
            "Cut both HPBWs (Θ₁, Θ₂) in half and confirm directivity jumps by <b>+6 dB</b> (4× power density).",
        ),
    ),
    "Chapter2Polarization": dict(
        see=(
            "Αριστερά: η <b>έλλειψη πόλωσης</b> που διαγράφει η αιχμή του ηλεκτρικού πεδίου E καθώς περνά το κύμα. "
            "Δεξιά: το <b>3D ελικοειδές κύμα</b> καθώς διαδίδεται κατά +z.",
            "Left: the <b>polarization ellipse</b> traced by the tip of the E-field vector as the wave passes. "
            "Right: the <b>3D travelling helix wave</b> propagating along +z.",
        ),
        controls=(
            "<b>E_x0, E_y0:</b> πλάτη των δύο κάθετων συνιστωσών. <b>Δφ:</b> διαφορά φάσης "
            "(0°/180° = γραμμική, ±90° με ίσα πλάτη = κυκλική LHCP/RHCP).",
            "<b>E_x0, E_y0:</b> amplitudes of the two orthogonal E-components. <b>Δφ:</b> phase shift "
            "(0°/180° = linear, ±90° with equal amplitudes = circular LHCP/RHCP).",
        ),
        try_this=(
            "Βάλε <b>E_x0 = E_y0 = 1.0</b> και άλλαξε τη <b>Δφ από +90° σε −90°</b> για να δεις τη φορά περιστροφής να αντιστρέφεται!",
            "Set <b>E_x0 = E_y0 = 1.0</b> and flip <b>Δφ from +90° to −90°</b> to watch the rotation sense reverse (LHCP ↔ RHCP)!",
        ),
    ),
    "Chapter2PLF": dict(
        see=(
            "Δείχνει την <b>απώλεια σύζευξης πόλωσης (PLF)</b> όταν η πόλωση του κύματος δεν ταιριάζει με "
            "την πόλωση της κεραίας λήψης (π.χ. κάθετο κύμα σε οριζόντια κεραία ⇒ 0 ισχύς).",
            "Shows the <b>Polarization Loss Factor (PLF)</b> when incoming wave polarization mismatches the "
            "receiving antenna (e.g., vertical wave hitting a horizontal dipole ⇒ total signal loss).",
        ),
        controls=(
            "Επίλεξε ζεύγος πολώσεων (γραμμική/κυκλική) και άλλαξε τη <b>γωνία κλίσης ψ</b>.",
            "Choose TX/RX polarization pair (linear/circular) and vary the <b>tilt angle ψ</b>.",
        ),
        try_this=(
            "Δοκίμασε <b>Κυκλική → Γραμμική</b>: ανεξάρτητα από τη γωνία ψ, χάνεις πάντα ακριβώς <b>−3 dB</b> (τη μισή ισχύ)!",
            "Try <b>Circular → Linear</b>: no matter how you rotate ψ, you always lose exactly <b>−3 dB</b> (half the power)!",
        ),
    ),
    "Chapter2Friis": dict(
        see=(
            "Καμπύλη <b>λαμβανόμενης ισχύος P_r (dBm)</b> συναρτήσει απόστασης R για ζεύξη επικοινωνίας "
            "(Friis: ∝ 1/R²) ή <b>ραντάρ</b> (∝ 1/R⁴, διπλή διαδρομή!).",
            "Plots <b>received power P_r (dBm)</b> vs. distance R for a wireless link (Friis: ∝ 1/R²) "
            "or a <b>Radar</b> echo (∝ 1/R⁴ two-way path loss!).",
        ),
        controls=(
            "<b>P_t:</b> ισχύς πομπού. <b>G_t, G_r:</b> κέρδη κεραιών (dBi). <b>f:</b> συχνότητα "
            "(υψηλότερη f ⇒ μικρότερο λ ⇒ μεγαλύτερη απώλεια ελεύθερου χώρου). <b>σ:</b> διατομή ραντάρ (RCS).",
            "<b>P_t:</b> transmit power. <b>G_t, G_r:</b> antenna gains (dBi). <b>f:</b> frequency "
            "(higher f ⇒ smaller λ ⇒ higher free-space loss). <b>σ:</b> radar cross section (RCS).",
        ),
        try_this=(
            "Διπλασίασε τη συχνότητα <b>f</b> και παρατήρησε ότι η λαμβανόμενη ισχύς πέφτει κατά <b>6 dB</b> "
            "(γιατί η ενεργός επιφάνεια A_e ∝ λ² μικραίνει!).",
            "Double the frequency <b>f</b> and observe received power drop by <b>6 dB</b> "
            "(because effective aperture A_e ∝ λ² shrinks!).",
        ),
    ),
    "Chapter4Dipole": dict(
        see=(
            "Δείχνει το <b>διάγραμμα ακτινοβολίας</b> και την <b>αντίσταση ακτινοβολίας R_r</b> "
            "(και εισόδου R_in) ενός λεπτού διπόλου συναρτήσει του μήκους l/λ.",
            "Displays the <b>radiation pattern</b> and <b>radiation / input resistance</b> of a thin dipole "
            "as a function of its electrical length l/λ.",
        ),
        controls=(
            "<b>Μήκος l/λ:</b> αλλάζει το μήκος του διπόλου και ενημερώνει ζωντανά το διάγραμμα, το R_r και το R_in.",
            "<b>Length l/λ:</b> sweeps the dipole length and updates the polar pattern, R_r, and R_in live.",
        ),
        try_this=(
            "Σύρε το <b>l/λ από 0.50 σε 1.00</b>: το R_r παραμένει ~200 Ω, αλλά το R_in εκτοξεύεται γιατί το ρεύμα στο κέντρο μηδενίζεται!",
            "Slide <b>l/λ from 0.50 to 1.00</b>: R_r stays ~200 Ω, yet R_in spikes toward infinity because feed current drops to zero!",
        ),
    ),
    "MoMDipole": dict(
        see=(
            "Εδώ λύνονται οι <b>ακριβείς εξισώσεις Maxwell (MoM, όπως στον NEC)</b>! "
            "Βλέπεις το πραγματικό ρεύμα |I| κατά μήκος του σύρματος, τη μιγαδική Zin = R + jX (ή 3D γεωμετρία), "
            "και το πολικό διάγραμμα |E|.",
            "Solves the <b>exact integral equation (MoM, like NEC)</b>! "
            "You see the true current |I| along the wire, complex impedance Zin = R + jX (or 3D wire geometry), "
            "and the far-field polar pattern |E|.",
        ),
        controls=(
            "<b>Γεωμετρία:</b> διάλεξε Ευθύ, V-Δίπολο, Μονόπολο + PEC, Αναδιπλωμένο ή Μεγάλο Βρόχο. "
            "<b>a/λ:</b> πάχος σύρματος. <b>⤓ NEC2 / .s1p:</b> εξαγωγή για 4nec2 ή VNA σύγκριση.",
            "<b>Geometry:</b> pick Straight, V-Dipole, Monopole+PEC, Folded Dipole, or Large Loop. "
            "<b>a/λ:</b> wire radius. <b>⤓ NEC2 / .s1p:</b> export for 4nec2 or VNA comparison.",
        ),
        try_this=(
            "Σύγκρινε <b>Ευθύ δίπολο</b> (~85 Ω) → <b>Μονόπολο + PEC</b> (ακριβώς μισή Z, +3 dB κέρδος) → "
            "<b>Αναδιπλωμένο δίπολο</b> (~4× Z, ~300 Ω)!",
            "Switch from <b>Straight dipole</b> (~85 Ω) → <b>Monopole + PEC</b> (half Z, +3 dB gain) → "
            "<b>Folded dipole</b> (~4× impedance, ~300 Ω)!",
        ),
    ),
    "Chapter4Image": dict(
        see=(
            "Δείχνει πώς ένα <b>μεταλλικό επίπεδο γείωσης (PEC)</b> λειτουργεί σαν «καθρέφτης» (είδωλο) "
            "που συμβάλλει με το άμεσο κύμα δημιουργώντας λοβούς ανύψωσης και μηδενισμούς.",
            "Shows how a <b>metallic ground plane (PEC)</b> acts as an electromagnetic mirror (image), "
            "interfering with the direct wave to form elevation lobes and nulls.",
        ),
        controls=(
            "<b>Ύψος h/λ:</b> απόσταση κεραίας από το έδαφος. <b>Προσανατολισμός:</b> Οριζόντιο (είδωλο −I) vs Κατακόρυφο (είδωλο +I).",
            "<b>Height h/λ:</b> antenna height above ground. <b>Orientation:</b> Horizontal (inverted −I image) vs Vertical (+I image).",
        ),
        try_this=(
            "Με οριζόντιο δίπολο βάλε <b>h = 0.25 λ</b> (ισχυρή δέσμη προς τα πάνω) και μετά <b>h = 0.50 λ</b> "
            "(εμφανίζεται μηδενισμός ακριβώς στο ζενίθ!).",
            "With a horizontal dipole, set <b>h = 0.25 λ</b> (strong overhead beam), then <b>h = 0.50 λ</b> "
            "(a sharp null appears straight overhead!).",
        ),
    ),
    "LoopAntenna": dict(
        see=(
            "Δείχνει το διάγραμμα ακτινοβολίας, την αντίσταση ακτινοβολίας R_r, τις ωμικές απώλειες R_L "
            "και την <b>απόδοση ακτινοβολίας</b> ενός μικρού ή μεγάλου κυκλικού βρόχου.",
            "Shows the radiation pattern, radiation resistance R_r, ohmic loss R_L, and <b>radiation efficiency</b> "
            "of a small or large circular loop antenna.",
        ),
        controls=(
            "<b>Περίμετρος C/λ:</b> μέγεθος βρόχου. <b>Σπείρες N:</b> αυξάνουν το R_r κατά N². "
            "<b>Φερρίτης μ_ce:</b> αυξάνει το R_r κατά μ² (όπως στα ραδιόφωνα AM!).",
            "<b>Circumference C/λ:</b> loop size. <b>Turns N:</b> boosts R_r by N². "
            "<b>Ferrite μ_ce:</b> multiplies R_r by μ² (just like AM radio bar antennas!).",
        ),
        try_this=(
            "Σε μικρό βρόχο (C = 0.1 λ) δες πόσο χαμηλή είναι η απόδοση, και μετά αύξησε τις <b>σπείρες N</b> "
            "ή τον <b>φερρίτη μ</b> για να εκτοξεύσεις το R_r!",
            "Start with a small loop (C = 0.1 λ) to see how low efficiency is, then raise <b>turns N</b> or "
            "<b>ferrite μ</b> to boost R_r dramatically!",
        ),
    ),
    "Chapter6Array": dict(
        see=(
            "Βλέπεις τον <b>παράγοντα διάταξης |AF(θ)|</b> σε πολικό και καρτεσιανό γράφημα, ενώ στο "
            "ζωντανό κύμα βλέπεις τα Ν στοιχεία να στρέφουν τη δέσμη ηλεκτρονικά (beamsteering) χωρίς κινητά μέρη!",
            "Shows the <b>array factor |AF(θ)|</b> in polar and linear/dB views, while the live wave shows all N "
            "elements electronically steering the beam without moving parts!",
        ),
        controls=(
            "<b>N:</b> πλήθος στοιχείων (περισσότερα ⇒ στενότερη δέσμη). <b>d/λ:</b> απόσταση στοιχείων. "
            "<b>Φάση β:</b> στρέφει τη δέσμη (0° = broadside, ±kd = end-fire).",
            "<b>N:</b> element count (more ⇒ narrower beam). <b>d/λ:</b> spacing. "
            "<b>Phase β:</b> steers the beam (0° = broadside, ±kd = end-fire).",
        ),
        try_this=(
            "Αύξησε την απόσταση <b>d/λ πάνω από 1.0</b> και δες στο διάγραμμα & στο ζωντανό κύμα "
            "να ξεπηδούν ανεπιθύμητες δίδυμες δέσμες (<b>grating lobes</b>)!",
            "Push spacing <b>d/λ above 1.0</b> and watch unwanted twin beams (<b>grating lobes</b>) "
            "appear in both the pattern and the live wave!",
        ),
    ),
    "Chapter6Synthesis": dict(
        see=(
            "Συγκρίνει <b>Ομοιόμορφη</b> (υψηλοί πλευρικοί −13.5 dB), <b>Διωνυμική</b> (μηδέν πλευρικοί, "
            "πλατιά δέσμη) και <b>Dolph–Chebyshev</b> (όλοι οι πλευρικοί ίσοι στο στόχο SLL!) διέγερση.",
            "Compares <b>Uniform</b> (−13.5 dB sidelobes), <b>Binomial</b> (zero sidelobes, wide beam), "
            "and <b>Dolph–Chebyshev</b> (equal sidelobes pinned right at your target SLL!) excitations.",
        ),
        controls=(
            "<b>SLL (dB):</b> πόσο χαμηλά θέλεις τους πλευρικούς λοβούς. Το ραβδόγραμμα δείχνει το πλάτος διέγερσης κάθε στοιχείου.",
            "<b>SLL (dB):</b> desired sidelobe suppression. The bar chart displays the amplitude taper across the elements.",
        ),
        try_this=(
            "Στη <b>Dolph–Chebyshev</b> άλλαξε το SLL από −15 dB σε −40 dB: δες τη θεμελιώδη ανταλλαγή "
            "<b>χαμηλότεροι πλευρικοί ⇔ φαρδύτερη κύρια δέσμη</b>!",
            "In <b>Dolph–Chebyshev</b>, sweep SLL from −15 dB to −40 dB to see the fundamental trade-off: "
            "<b>lower sidelobes ⇔ wider main beam</b>!",
        ),
    ),
    "TaylorWoodward": dict(
        see=(
            "Προχωρημένη σύνθεση: <b>Taylor n̄</b> (πρακτικό taper με φθίνοντες μακρινούς πλευρικούς, "
            "χρησιμοποιείται σε ραντάρ) και <b>Woodward–Lawson</b> (σύνθεση αυθαίρετου σχήματος, π.χ. cosec²).",
            "Advanced synthesis: <b>Taylor n̄</b> (practical radar taper with decaying far sidelobes) and "
            "<b>Woodward–Lawson</b> (synthesizes custom shaped beams like sector or radar cosec²).",
        ),
        controls=(
            "<b>Μέθοδος:</b> Taylor / Dolph / Woodward–Lawson. <b>n̄:</b> πόσοι κοντινοί πλευρικοί μένουν σταθεροί. "
            "<b>Σχήμα WL:</b> sector ή cosec².",
            "<b>Method:</b> Taylor / Dolph / Woodward–Lawson. <b>n̄:</b> number of uniform near-in sidelobes. "
            "<b>WL shape:</b> flat-top sector or cosec² radar coverage.",
        ),
        try_this=(
            "Επίλεξε <b>Woodward–Lawson → cosec²</b> και αύξησε το <b>N από 10 σε 30</b> για να δεις "
            "πόσο πιστά προσεγγίζει το επιθυμητό προφίλ!",
            "Switch to <b>Woodward–Lawson → cosec²</b> and raise <b>N from 10 to 30</b> to see how closely "
            "the array matches the desired beam shape!",
        ),
    ),
    "SchelkunoffSynthesis": dict(
        see=(
            "Αριστερά: ο <b>μοναδιαίος κύκλος |z|=1</b> με τις ρίζες z_k (κόκκινες τελείες) και το φωτισμένο "
            "τόξο της <b>ορατής περιοχής</b>. Δεξιά: το διάγραμμα |AF(θ)| και τα βάρη διέγερσης.",
            "Left: the <b>complex unit circle |z|=1</b> with roots z_k (red dots) and the highlighted "
            "<b>visible region arc</b>. Right: the resulting |AF(θ)| pattern and element weights.",
        ),
        controls=(
            "<b>Διαδραστικό:</b> ΠΙΑΣΕ & ΣΥΡΕ οποιαδήποτε κόκκινη τελεία z_k! Κάθε ρίζα μέσα στην ορατή "
            "περιοχή δημιουργεί έναν μηδενισμό (null) στο διάγραμμα.",
            "<b>Interactive:</b> CLICK & DRAG any red root z_k! Every root inside the visible arc places "
            "a deep null directly in the radiation pattern.",
        ),
        try_this=(
            "Ξε-τσεκάρισε το <b>«Κλείδωμα |z|=1»</b> και τράβα μια ρίζα λίγο προς το εσωτερικό του κύκλου "
            "για να δεις το «γέμισμα μηδενισμού» (null fill)!",
            "Uncheck <b>“Snap to |z|=1”</b> and pull a root slightly inward to see real-time null filling!",
        ),
    ),
    "BeamSquintPage": dict(
        see=(
            "Πάνω αριστερά: <b>Ολισθητές φάσης</b> — η χαμηλή (μπλε), κεντρική (πράσινη) και υψηλή (ροζ) "
            "συχνότητα δείχνουν σε ΔΙΑΦΟΡΕΤΙΚΕΣ γωνίες (beam squint!). Πάνω δεξιά: <b>True-Time Delay</b> "
            "(όλες οι συχνότητες κλειδώνουν ακριβώς στο θ₀!). Κάτω: χάρτης συχνότητας vs γωνίας.",
            "Top-left: <b>Phase Shifters</b> — low (blue), centre (teal), and high (pink) frequencies drift to "
            "different angles (beam squint!). Top-right: <b>True-Time Delay</b> (all frequencies stay locked on θ₀!). "
            "Bottom: 2D frequency-vs-angle squint map.",
        ),
        controls=(
            "<b>θ₀:</b> γωνία σάρωσης (όσο μεγαλύτερη, τόσο χειρότερο το squint). <b>BW (%):</b> κλασματικό εύρος ζώνης.",
            "<b>θ₀:</b> scan angle (larger scan = worse squint). <b>BW (%):</b> fractional signal bandwidth.",
        ),
        try_this=(
            "Βάλε <b>θ₀ = 55°</b> και <b>BW = 40%</b>: δες πώς η δέσμη με phase shifters χάνει εντελώς τον στόχο στα άκρα!",
            "Set <b>θ₀ = 55°</b> and <b>BW = 40%</b>: watch the phase-shifter beam completely miss the target at band edges!",
        ),
    ),
    "Chapter6PatternMult": dict(
        see=(
            "Οπτικοποιεί τον <b>Κανόνα Πολλαπλασιασμού Διαγραμμάτων</b>: "
            "Συνολικό Διάγραμμα = <b>Διάγραμμα 1 στοιχείου</b> × <b>Παράγοντας Διάταξης (AF)</b>.",
            "Visualizes the <b>Pattern Multiplication Principle</b>: "
            "Total Pattern = <b>Single Element Pattern</b> × <b>Array Factor (AF)</b>.",
        ),
        controls=(
            "Άλλαξε τύπο στοιχείου, πλήθος <b>N</b>, απόσταση <b>d</b> και φάση <b>β</b> για να δεις πώς "
            "οι μηδενισμοί του στοιχείου «κόβουν» τους λοβούς του AF.",
            "Change element type, count <b>N</b>, spacing <b>d</b>, and phase <b>β</b> to see how element nulls "
            "carve out parts of the array factor.",
        ),
        try_this=(
            "Δοκίμασε <b>end-fire</b> με κατακόρυφα δίπολα vs ισοτροπικά στοιχεία και δες πώς ο μηδενισμός "
            "του διπόλου στον άξονα z αλλάζει το συνολικό διάγραμμα!",
            "Try <b>end-fire</b> with dipoles vs. isotropic elements to see how the dipole's axial null suppresses radiation!",
        ),
    ),
    "Chapter6Planar": dict(
        see=(
            "Αριστερά: το <b>3D (ή 2D κάτοψη)</b> διάγραμμα μιας επίπεδης M×N στοιχειοκεραίας σε όλο το ημισφαίριο. "
            "Δεξιά: η φυσική διάταξη των M×N στοιχείων στο επίπεδο x–y.",
            "Left: the <b>3D (or 2D contour)</b> hemisphere pattern of an M×N planar array. "
            "Right: the physical M×N element grid in the x–y plane.",
        ),
        controls=(
            "<b>M, N:</b> γραμμές/στήλες. <b>dx, dy:</b> αποστάσεις. <b>θ₀, φ₀:</b> 3D στόχευση δέσμης σε ύψος και αζιμούθιο.",
            "<b>M, N:</b> grid size. <b>dx, dy:</b> element spacings. <b>θ₀, φ₀:</b> 3D elevation & azimuth steering.",
        ),
        try_this=(
            "Σάρωσε το <b>θ₀ στις 60°</b> και δες τη δέσμη να «πλαταίνει» (διεύρυνση 1/cosθ₀ = ×2)!",
            "Steer <b>θ₀ to 60°</b> and watch the beam widen by 1/cosθ₀ = ×2 (projected aperture loss)!",
        ),
    ),
    "UVSpace": dict(
        see=(
            "Ο <b>χώρος u–v</b> (u = sinθcosφ, v = sinθsinφ): ο λευκός/διακεκομμένος κύκλος ακτίνας 1 "
            "είναι ο <b>πραγματικός ορατός ουρανός</b>. Οι τελείες έξω από τον κύκλο είναι αόρατα grating lobes — "
            "μόλις μπουν μέσα στον κύκλο, εμφανίζονται ως ανεπιθύμητες δέσμες!",
            "<b>u–v space</b> (u = sinθcosφ, v = sinθsinφ): the unit circle r = 1 is the <b>real visible sky</b>. "
            "Dots outside are invisible grating lobes — the moment one crosses inside the circle, a ghost beam appears!",
        ),
        controls=(
            "<b>Πλέγμα (Ορθογώνιο vs Τριγωνικό):</b> το τριγωνικό πλέγμα απομακρύνει τα grating lobes επιτρέποντας λιγότερα στοιχεία! "
            "<b>u₀, v₀:</b> μετακινούν ολόκληρο το πλέγμα χωρίς παραμόρφωση σχήματος.",
            "<b>Lattice (Rect vs Triangular):</b> triangular packing pushes grating lobes farther away, saving elements! "
            "<b>u₀, v₀:</b> shift the entire pattern rigidly in u–v space.",
        ),
        try_this=(
            "Βάλε <b>dx = dy = 0.65 λ</b>, σάρωσε το <b>u₀ στο 0.6</b> μέχρι να μπει ένα grating lobe στον κύκλο, "
            "και μετά άλλαξε το πλέγμα σε <b>Τριγωνικό</b> για να το δεις να εξαφανίζεται!",
            "Set <b>dx = dy = 0.65 λ</b>, push <b>u₀ to 0.6</b> until a grating lobe enters the circle, then switch "
            "to <b>Triangular lattice</b> and watch it vanish!",
        ),
    ),
    "ArrayImpairments": dict(
        see=(
            "Δείχνει τι συμβαίνει στις <b>πραγματικές στοιχειοκεραίες</b> όταν οι ψηφιακοί ολισθητές φάσης "
            "έχουν λίγα bits (π.χ. 2–3 bits) ή όταν μερικά στοιχεία καούν (failures).",
            "Reveals what happens in <b>real phased arrays</b> when digital phase shifters have few bits (e.g. 2–3 bits) "
            "or when elements fail.",
        ),
        controls=(
            "<b>Bits φάσης:</b> ανάλυση ψηφιακών ολισθητών (0 = ιδανική). <b>Βλάβες:</b> πλήθος νεκρών στοιχείων. "
            "<b>Τυχαία σφάλματα:</b> θόρυβος κατασκευής σε dB / μοίρες.",
            "<b>Phase bits:</b> digital shifter resolution (0 = ideal). <b>Failures:</b> dead element count. "
            "<b>Random errors:</b> manufacturing amplitude/phase jitter.",
        ),
        try_this=(
            "Επίλεξε <b>Taylor −35 dB</b> και βάλε <b>2 bits φάσης</b>: δες τους «λοβούς κβάντισης» να χαλάνε το SLL!",
            "Pick <b>Taylor −35 dB</b> and set <b>2 phase bits</b>: watch quantization lobes ruin the sidelobe floor!",
        ),
    ),
    "MutualCoupling": dict(
        see=(
            "Αριστερά: η <b>αμοιβαία εμπέδηση Z₂₁(d)</b> μεταξύ δύο γειτονικών διπόλων. "
            "Δεξιά: πώς αλλάζει η <b>ενεργός εμπέδηση σάρωσης (Z_scan)</b> του κεντρικού στοιχείου καθώς στρέφεται "
            "η δέσμη — και πώς πέφτει η μεταφερόμενη ισχύς 1−|Γ|² (scan blindness!).",
            "Left: <b>mutual impedance Z₂₁(d)</b> between adjacent dipoles. "
            "Right: how the centre element's <b>active scan impedance Z_scan</b> shifts as the array steers — "
            "and how delivered power 1−|Γ|² drops at steep scan angles.",
        ),
        controls=(
            "<b>N, d/λ:</b> διάταξη. <b>Ύψος πάνω από PEC:</b> προσθέτει ανάκλαση εδάφους. <b>Z₀:</b> εμπέδηση γραμμής τροφοδοσίας.",
            "<b>N, d/λ:</b> array geometry. <b>Height above PEC:</b> adds ground reflection. <b>Z₀:</b> feed line impedance.",
        ),
        try_this=(
            "Βάλε <b>d = 0.6 λ</b> και παρατήρησε την απότομη ανωμαλία στη Z_scan μόλις εμφανιστεί grating lobe στον ορίζοντα!",
            "Set <b>d = 0.6 λ</b> and observe the sharp anomaly in Z_scan right where a grating lobe hits the horizon!",
        ),
    ),
    "SmithMatching": dict(
        see=(
            "Αριστερά: ο <b>χάρτης Smith</b> — η κόκκινη τελεία είναι το φορτίο Z_L, η πράσινη το κέντρο "
            "(τέλεια προσαρμογή 50 Ω), και τα χρωματιστά τόξα δείχνουν τη διαδρομή κάθε στοιχείου (L, C, stub, λ/4). "
            "Δεξιά: πόσο πλατύ είναι το <b>εύρος ζώνης |Γ| < −10 dB</b>. Στο ζωντανό κύμα: στάσιμο vs οδεύον κύμα!",
            "Left: the <b>Smith chart</b> — pink dot is load Z_L, teal dot is the centre (perfect match), and colored "
            "arcs trace each matching step (L, C, stub, λ/4). Right: <b>matched bandwidth |Γ| < −10 dB</b>. "
            "Live wave: standing wave (unmatched) vs. pure travelling wave (matched)!",
        ),
        controls=(
            "<b>Κλικ στον Smith chart:</b> θέτει άμεσα νέο Z_L! <b>Δίκτυο:</b> L-δίκτυο, μονό/διπλό stub, λ/4, Binomial/Chebyshev. "
            "<b>Κύκλοι Y:</b> επικάλυψη αγωγιμότητας. <b>Q στοιχείων:</b> ρεαλιστικές απώλειες πηνίων/πυκνωτών.",
            "<b>Click the Smith chart:</b> sets Z_L directly! <b>Network:</b> L-network, single/double stub, λ/4, Binomial/Chebyshev. "
            "<b>Y circles:</b> admittance grid overlay. <b>Component Q:</b> realistic inductor/capacitor losses.",
        ),
        try_this=(
            "Διάλεξε <b>Πολυβάθμιος Chebyshev (3 τμήματα)</b> και σύγκρινε το εύρος ζώνης του με ένα απλό <b>L-δίκτυο</b>!",
            "Switch to <b>Multi-section Chebyshev (3 sections)</b> and compare its wide bandwidth against a simple <b>L-network</b>!",
        ),
    ),
    "YagiUda": dict(
        see=(
            "Αριστερά: η γεωμετρία των στοιχείων + οι καμπύλες ρεύματος |I(z)| από MoM. "
            "Δεξιά: πολικά διαγράμματα <b>E-επιπέδου</b> και <b>H-επιπέδου</b> (dB). "
            "Στο ζωντανό κύμα: η end-fire δέσμη εκτοξεύεται δεξιά με σκοτεινή ζώνη F/B πίσω από τον ανακλαστήρα!",
            "Left: element layout + true MoM current curves |I(z)|. "
            "Right: <b>E-plane</b> and <b>H-plane</b> polar patterns (dB). "
            "Live wave: end-fire beam launches forward with a dark F/B quiet zone behind the reflector!",
        ),
        controls=(
            "<b>Προεπιλογή / Κατευθυντήρες:</b> αριθμός στοιχείων. <b>Μήκη/Αποστάσεις:</b> συντονισμός φάσης. "
            "<b>⚙ Βελτιστοποίηση:</b> τρέχει αυτόματα στο παρασκήνιο (με κουμπί ακύρωσης). <b>⤓ NEC2:</b> εξαγωγή.",
            "<b>Preset / Directors:</b> element count. <b>Lengths/Spacings:</b> phase tuning. "
            "<b>⚙ Optimize:</b> runs asynchronously in the background (cancellable). <b>⤓ NEC2:</b> export to 4nec2.",
        ),
        try_this=(
            "Διάλεξε <b>6 στοιχεία</b>, πάτα <b>⚙ Βελτιστοποίηση</b> με στόχο «Gain + 50 Ω match» και δες "
            "πώς ανεβαίνει το κέρδος ενώ βελτιώνεται η Zin!",
            "Select <b>6 elements</b> and click <b>⚙ Optimize</b> with “Gain + 50 Ω match” to watch gain and impedance improve live!",
        ),
    ),
    "HelicalAntenna": dict(
        see=(
            "Πάνω αριστερά: η <b>3D γεωμετρία της έλικας</b> πάνω στον δίσκο γείωσης. "
            "Πάνω δεξιά: το πολικό διάγραμμα (end-fire για αξονικό ρυθμό). "
            "Κάτω: πώς ανεβαίνει το κέρδος D₀ και βελτιώνεται ο λόγος αξόνων AR όσο αυξάνουν οι σπείρες N.",
            "Top-left: <b>3D helix geometry</b> over its ground disc. "
            "Top-right: polar pattern (end-fire in axial mode). "
            "Bottom: how gain D₀ rises and Axial Ratio AR approaches 0 dB (pure circular polarization) as turns N increase.",
        ),
        controls=(
            "<b>Σπείρες N:</b> μήκος/κέρδος έλικας. <b>Περίμετρος C/λ:</b> ~1.0 λ = αξονικός ρυθμός (CP), <0.5 λ = κανονικός. "
            "<b>Βήμα S/λ:</b> απόσταση μεταξύ σπειρών.",
            "<b>Turns N:</b> helix length & gain. <b>Circumference C/λ:</b> ~1.0 λ = axial mode (CP), <0.5 λ = normal mode. "
            "<b>Spacing S/λ:</b> turn-to-turn pitch.",
        ),
        try_this=(
            "Κατέβασε το <b>C/λ στο 0.30 λ</b> για να δεις τη μετάβαση στον <b>κανονικό ρυθμό</b> "
            "(η δέσμη γυρίζει 90° σε παντοκατευθυντική)!",
            "Lower <b>C/λ to 0.30 λ</b> to watch the antenna flip from an axial end-fire beam to <b>normal broadside mode</b>!",
        ),
    ),
    "LogPeriodic": dict(
        see=(
            "Πάνω αριστερά: η γεωμετρία LPDA με τα <b>πιο ενεργά στοιχεία φωτισμένα</b> στη συγκεκριμένη συχνότητα. "
            "Πάνω δεξιά: E/H πολικό διάγραμμα. Κάτω: σταθερότητα <b>Zin & κέρδους</b> σε όλη την ευρυζωνική περιοχή!",
            "Top-left: LPDA layout highlighting the <b>active region elements</b> at the current frequency. "
            "Top-right: E/H polar pattern. Bottom: near-constant <b>Zin & gain</b> across a huge frequency band!",
        ),
        controls=(
            "<b>τ, σ:</b> παράμετροι κλίμακας Carrel. <b>Συχνότητα f:</b> μετακινεί την ενεργό περιοχή κατά μήκος της κεραίας. "
            "<b>Σάρωση συχνότητας:</b> υπολογίζει όλη την καμπύλη Zin(f) & D₀(f).",
            "<b>τ, σ:</b> Carrel scaling factors. <b>Frequency f:</b> slides the active region along the boom. "
            "<b>Frequency sweep:</b> computes the full broadband Zin(f) & D₀(f) curves.",
        ),
        try_this=(
            "Σύρε τη <b>συχνότητα f</b> από χαμηλή σε υψηλή και δες την «ενεργό περιοχή» να μετακινείται "
            "από τα μεγάλα πίσω στοιχεία στα μικρά μπροστά!",
            "Sweep <b>frequency f</b> from low to high and watch the glowing “active region” walk from the long back "
            "dipoles toward the short apex elements!",
        ),
    ),
    "ApertureAntenna": dict(
        see=(
            "Συγκρίνει τα διαγράμματα <b>E-επιπέδου</b> και <b>H-επιπέδου</b> ενός ορθογώνιου (ή κυκλικού) ανοίγματος "
            "κυματοδηγού με ομοιόμορφη ή TE₁₀ κατανομή πεδίου.",
            "Compares the <b>E-plane</b> and <b>H-plane</b> radiation patterns of a rectangular (or circular) "
            "waveguide aperture with Uniform or TE₁₀ cosine field distribution.",
        ),
        controls=(
            "<b>a/λ, b/λ:</b> διαστάσεις ανοίγματος (μεγαλύτερο άνοιγμα ⇒ στενότερη δέσμη, μεγαλύτερο D₀). "
            "<b>Κατανομή:</b> Uniform (−13.3 dB SLL) vs TE₁₀ (−23 dB SLL!).",
            "<b>a/λ, b/λ:</b> aperture width & height (larger ⇒ narrower beam, higher D₀). "
            "<b>Distribution:</b> Uniform (−13.3 dB SLL) vs TE₁₀ (−23 dB SLL!).",
        ),
        try_this=(
            "Άλλαξε από <b>Uniform</b> σε <b>TE₁₀</b>: οι πλευρικοί στο H-επίπεδο πέφτουν 10 dB με ελαφρώς μικρότερη απόδοση (81%)!",
            "Switch from <b>Uniform</b> to <b>TE₁₀</b>: H-plane sidelobes plunge by 10 dB at a small aperture-efficiency cost (81%)!",
        ),
    ),
    "SlotBabinet": dict(
        see=(
            "Αριστερά: εμπέδηση διπόλου Z_d(l) από MoM. Κάτω αριστερά: εμπέδηση της <b>συμπληρωματικής σχισμής</b> "
            "Z_s = η₀²/(4 Z_d). Δεξιά: το διάγραμμα ακτινοβολίας (ίδιο σχήμα, αλλά ανεστραμμένα E ↔ H!).",
            "Top-left: dipole impedance Z_d(l) from MoM. Bottom-left: complementary <b>slot impedance</b> "
            "Z_s = η₀²/(4 Z_d). Right: radiation pattern (same shape, with E and H polarizations swapped!).",
        ),
        controls=(
            "<b>Μήκος l/λ:</b> μήκος διπόλου/σχισμής. <b>Ισοδύναμη ακτίνα a/λ:</b> αντιστοιχεί σε πλάτος σχισμής w = 4a.",
            "<b>Length l/λ:</b> dipole/slot length. <b>Equiv. radius a/λ:</b> corresponds to slot width w = 4a.",
        ),
        try_this=(
            "Βάλε <b>l = 0.48 λ</b> (συντονισμός): το δίπολο είναι ~73 Ω, ενώ η σχισμή αντιστρέφεται στα <b>~486 Ω</b>!",
            "Set <b>l = 0.48 λ</b> (resonance): the dipole sits at ~73 Ω while the complementary slot inverts to <b>~486 Ω</b>!",
        ),
    ),
    "HornDesigner": dict(
        see=(
            "Δείχνει τις <b>διαστάσεις (a₁ × b₁, ρ₁, ρ₂)</b> μιας βέλτιστης πυραμιδικής χοάνης για τον στόχο κέρδους G₀ "
            "και τα διαγράμματα E/H επιπέδων με το τετραγωνικό σφάλμα φάσης στο στόμιο.",
            "Shows the <b>optimum pyramidal horn dimensions (a₁ × b₁, ρ₁, ρ₂)</b> for your target gain G₀, "
            "plus E/H-plane patterns including aperture quadratic phase error.",
        ),
        controls=(
            "<b>Στόχος G₀ (dBi), f (GHz), κυματοδηγός a×b:</b> λύνει αυτόματα την εξίσωση Balanis χ ώστε p_e = p_h (υλοποιήσιμη χοάνη).",
            "<b>Target G₀ (dBi), f (GHz), waveguide a×b:</b> solves Balanis's χ equation so p_e = p_h (physically realizable horn).",
        ),
        try_this=(
            "Αύξησε το στόχο <b>G₀ κατά +3 dB</b> και δες πόσο μακρύτερη (ρ₁, ρ₂) πρέπει να γίνει η χοάνη για να κρατήσει το σφάλμα φάσης μικρό!",
            "Raise target <b>G₀ by +3 dB</b> and see how much longer (ρ₁, ρ₂) the flare must become to keep phase error controlled!",
        ),
    ),
    "Chapter14Patch": dict(
        see=(
            "Αριστερά: <b>κάτοψη PCB (mm)</b> του χάλκινου patch με τις 2 ακτινοβολούσες σχισμές (ροζ) "
            "και τη γραμμή τροφοδοσίας 50 Ω (inset y₀). Πάνω δεξιά: καμπύλη <b>Rin(y₀)</b>. "
            "Κάτω δεξιά: ζωντανή καμπύλη <b>|S11(f)|</b> με τις απώλειες υποστρώματος!",
            "Left: <b>PCB top view (mm)</b> showing the copper patch, 2 radiating slots (pink), and 50 Ω inset feed y₀. "
            "Top-right: <b>Rin(y₀)</b> curve. Bottom-right: live <b>|S11(f)|</b> response including dielectric/copper losses!",
        ),
        controls=(
            "<b>fr, Υπόστρωμα (εr), h, tan δ:</b> καθορίζουν W, L, απόδοση e_cd και BW. "
            "<b>⤓ DXF / KiCad / .s1p:</b> εξαγωγή έτοιμου σχεδίου PCB ή S-παραμέτρων!",
            "<b>fr, Substrate (εr), h, tan δ:</b> set W, L, radiation efficiency e_cd, and BW. "
            "<b>⤓ DXF / KiCad / .s1p:</b> export fabrication-ready PCB CAD or S-parameters!",
        ),
        try_this=(
            "Άλλαξε υπόστρωμα από <b>FR-4 (tanδ=0.02)</b> σε <b>RT/duroid 5880 (tanδ=0.0009)</b>: "
            "δες την απόδοση e_cd να εκτοξεύεται από ~45% σε >90%!",
            "Switch substrate from <b>FR-4 (tanδ=0.02)</b> to <b>RT/duroid 5880 (tanδ=0.0009)</b>: "
            "watch radiation efficiency e_cd jump from ~45% to >90%!",
        ),
    ),
    "Chapter14Circular": dict(
        see=(
            "Σχεδιασμός <b>κυκλικού microstrip patch</b>: δείχνει τη φυσική ακτίνα a, την ενεργό ακτίνα a_e "
            "λόγω πεδίων κροσσών και το διάγραμμα ακτινοβολίας του επιλεγμένου ρυθμού (TM₁₁₀ κ.ά.).",
            "Designs a <b>circular microstrip patch</b>: shows physical radius a, effective radius a_e "
            "from fringing fields, and the radiation pattern of the chosen cavity mode (TM₁₁₀, etc.).",
        ),
        controls=(
            "<b>Ρυθμός (TM₁₁₀, TM₂₁₀…):</b> αλλάζει τη ρίζα Bessel χ'_mn. <b>fr, εr, h:</b> υπολογίζουν την ακτίνα a.",
            "<b>Mode (TM₁₁₀, TM₂₁₀…):</b> changes the Bessel root χ'_mn. <b>fr, εr, h:</b> compute patch radius a.",
        ),
        try_this=(
            "Άλλαξε από <b>TM₁₁₀</b> σε <b>TM₂₁₀</b> και δες πώς η ακτίνα a αυξάνεται για την ίδια συχνότητα!",
            "Switch from <b>TM₁₁₀</b> to <b>TM₂₁₀</b> and see how the physical radius a grows at the same frequency!",
        ),
    ),
    "ReflectorAntenna": dict(
        see=(
            "Δείχνει τη γεωμετρία του <b>παραβολικού κατόπτρου</b> (f/D, γωνία ανοίγματος θ₀) και "
            "τις <b>αποδόσεις spillover vs taper</b>: πολύ ανοιχτό πιάτο χάνει ενέργεια απ' έξω (spillover), "
            "πολύ κλειστό φωτίζει ανομοιόμορφα τις ακμές (taper)!",
            "Shows the <b>parabolic dish geometry</b> (f/D, subtended angle θ₀) and the <b>spillover vs. taper "
            "efficiency</b> curves: too shallow wastes feed power past the rim (spillover); too deep under-illuminates edges!",
        ),
        controls=(
            "<b>f/D:</b> βάθος πιάτου. <b>Εκθέτης τροφοδοσίας q (cos^q):</b> πόσο κατευθυντική είναι η χοάνη τροφοδοσίας.",
            "<b>f/D:</b> dish depth ratio. <b>Feed exponent q (cos^q):</b> how directive the feed horn is.",
        ),
        try_this=(
            "Βρες τη μέγιστη <b>ολική απόδοση ε_ap (~83%)</b> ρυθμίζοντας το <b>f/D</b> ώστε ο φωτισμός ακμής να είναι ~−10 dB!",
            "Find the peak <b>aperture efficiency (~83%)</b> by tuning <b>f/D</b> until edge illumination sits near −10 dB!",
        ),
    ),
    "SmartMIMO": dict(
        see=(
            "Πάνω: <b>MVDR Adaptive Beamformer</b> (πράσινη) vs κλασική διάταξη (γκρι) — η MVDR ανοίγει "
            "βαθιούς μηδενισμούς −60 dB ακριβώς στις κόκκινες γραμμές παρεμβολέων! "
            "Κάτω αριστερά: <b>MUSIC / Capon DOA</b> (εντοπισμός κατεύθυνσης πηγών). Κάτω δεξιά: <b>Χωρητικότητα MIMO</b>.",
            "Top: <b>MVDR Adaptive Beamformer</b> (teal) vs. conventional (grey) — MVDR carves −60 dB nulls "
            "right on the red interferer lines! Bottom-left: <b>MUSIC / Capon DOA</b> direction finder. "
            "Bottom-right: <b>MIMO spectral capacity</b> (bits/s/Hz).",
        ),
        controls=(
            "<b>θ_s (SOI):</b> επιθυμητό σήμα. <b>θ_i1, θ_i2:</b> παρεμβολείς. "
            "<b>Συσχέτιση ρ:</b> πόσο συσχετισμένες είναι οι κεραίες MIMO (μικρότερο ρ ⇒ μεγαλύτερη χωρητικότητα).",
            "<b>θ_s (SOI):</b> desired signal angle. <b>θ_i1, θ_i2:</b> interferer angles. "
            "<b>Correlation ρ:</b> antenna coupling/correlation (lower ρ ⇒ higher MIMO capacity).",
        ),
        try_this=(
            "Φέρε τον <b>Παρεμβολέα #1 πολύ κοντά στο θ_s</b> (π.χ. 8° διαφορά): δες τη <b>MUSIC</b> να ξεχωρίζει "
            "τις 2 πηγές ενώ η κλασική Bartlett τις συγχέει σε έναν λοβό!",
            "Move <b>Interferer #1 within ~8° of θ_s</b>: watch <b>MUSIC</b> cleanly resolve both peaks while "
            "classical Bartlett blurs them into one blob!",
        ),
    ),
    "FDTDSandbox": dict(
        see=(
            "Αριστερά: <b>πραγματική 2D επίλυση των εξισώσεων Maxwell σε 60 FPS!</b> Κυανό = +Ez, Φούξια = −Ez, "
            "Γκρι = μέταλλο PEC, Μπλε = διηλεκτρικό εr, Πορτοκαλί κύκλος = αισθητήρας πεδίου. "
            "Δεξιά: πολικό διάγραμμα ισχύος & ζωντανή κυματομορφή Ez(t) στον αισθητήρα.",
            "Left: <b>real-time 60 FPS 2D Maxwell solver!</b> Cyan = +Ez, Magenta = −Ez, Grey = PEC metal, "
            "Blue = dielectric εr, Orange target = field probe. "
            "Right: far-ring polar power pattern & live Ez(t) waveform at the probe.",
        ),
        controls=(
            "<b>Σενάριο:</b> 9 έτοιμα πειράματα (φακός, παραβολή, χοάνη, array…). "
            "<b>Εργαλείο ποντικιού:</b> ζωγράφισε ελεύθερα PEC / Διηλεκτρικό ή μετακίνησε τον αισθητήρα πάνω στον καμβά! "
            "<b>Παλμός Gauss:</b> στέλνει μεμονωμένο κυματοπακέτο.",
            "<b>Scenario:</b> 9 ready-made physics setups (lens, parabola, horn, array…). "
            "<b>Mouse tool:</b> paint custom PEC / Dielectric or drag the probe directly on the canvas! "
            "<b>Gaussian pulse:</b> launches a single wideband wavepacket.",
        ),
        try_this=(
            "Διάλεξε <b>«Διηλεκτρικός φακός» + «Παλμός Gauss»</b> και δες το κύμα να επιβραδύνεται (v=c/√εr) "
            "και να εστιάζεται ακριβώς πάνω στον πορτοκαλί αισθητήρα!",
            "Pick <b>“Dielectric lens” + “Gaussian pulse”</b> and watch the wavepacket slow down (v=c/√εr) "
            "and focus right onto the orange probe!",
        ),
    ),
    "MeasurementCompare": dict(
        see=(
            "Πάνω αριστερά: <b>|S11(f)| από VNA</b> + αυτόματη προσαρμογή RLC + κάθετη γραμμή θεωρητικού patch. "
            "Κάτω αριστερά: <b>Smith chart</b>, <b>Time-Domain TDR (IFFT)</b> ή <b>2-Port S21 & Κέρδος</b>. "
            "Δεξιά: σύγκριση μετρημένου διαγράμματος CSV με θεωρητικό μοντέλο.",
            "Top-left: <b>VNA |S11(f)|</b> + automatic RLC resonator fit + theoretical patch marker. "
            "Bottom-left: <b>Smith chart</b>, <b>Time-Domain TDR (IFFT)</b>, or <b>2-Port S21 & Gain</b>. "
            "Right: measured CSV pattern overlaid on theory.",
        ),
        controls=(
            "<b>📂 VNA / CSV:</b> φόρτωσε πραγματικά αρχεία .s1p/.s2p ή CSV. "
            "<b>Δεύτερο γράφημα:</b> άλλαξε μεταξύ Smith, TDR Gating (αφαιρεί ανακλάσεις δωματίου!) και 2-Port κέρδους.",
            "<b>📂 VNA / CSV:</b> load real .s1p/.s2p or CSV files. "
            "<b>Second plot:</b> switch between Smith, TDR Gating (strips room reflections!), and 2-Port Friis gain.",
        ),
        try_this=(
            "Διάλεξε <b>«Time-Domain TDR & Gating»</b> και ενεργοποίησε το <b>Time-Domain Gate</b>: "
            "δες τη ρυτίδωση από την ανάκλαση δωματίου στα 4.5 ns να εξαφανίζεται από το S11!",
            "Switch to <b>“Time-Domain TDR & Gating”</b> and toggle <b>Time-Domain Gate ON</b>: "
            "watch the 4.5 ns room-reflection ripple disappear from S11!",
        ),
    ),
    "GuidedLabs": dict(
        see=(
            "<b>6 καθοδηγούμενα εργαστήρια σχεδίασης</b> με αυτόματο έλεγχο προδιαγραφών (πράσινο ✓ / κόκκινο ✗) "
            "και σταδιακές υποδείξεις — ακριβώς όπως ένα πανεπιστημιακό εργαστήριο RF.",
            "<b>6 auto-checked design labs</b> with live pass/fail spec checks (green ✓ / red ✗) "
            "and progressive hints — just like a real university RF design lab.",
        ),
        controls=(
            "Διάλεξε εργαστήριο, ρύθμισε τους ολισθητές μέχρι να γίνουν όλα τα κριτήρια ✓, και πάτα "
            "<b>Υπόδειξη</b> αν κολλήσεις.",
            "Choose a lab, tune the sliders until every specification turns green ✓, and click <b>Hint</b> if stuck.",
        ),
        try_this=(
            "Ολοκλήρωσε το <b>Εργαστήριο 2 (Patch 2.45 GHz σε FR-4)</b> και μετά πάτα <b>Ctrl+P</b> "
            "για να εξάγεις την έτοιμη αναφορά PDF!",
            "Complete <b>Lab 2 (2.45 GHz Patch on FR-4)</b>, then press <b>Ctrl+P</b> to export your graded PDF report!",
        ),
    ),
    "PredictReveal": dict(
        see=(
            "Μέθοδος <b>Πρόβλεψη → Αποκάλυψη</b>: βλέπεις ένα σενάριο κεραίας, κάνεις πρώτα τη δική σου πρόβλεψη "
            "και μετά αποκαλύπτεις το πραγματικό αποτέλεσμα του επιλυτή με εξήγηση.",
            "<b>Predict → Reveal</b> active learning: inspect an antenna scenario, commit to your own prediction first, "
            "then reveal the true solver plot and physical explanation.",
        ),
        controls=(
            "Διάλεξε σενάριο, επίλεξε την πρόβλεψή σου και πάτα <b>Αποκάλυψη</b>.",
            "Pick a challenge, select your prediction, and click <b>Reveal</b>.",
        ),
        try_this=(
            "Δοκίμασε να προβλέψεις τι συμβαίνει όταν <b>διπλασιάζεις την απόσταση d</b> ή όταν <b>καίγονται 2 στοιχεία</b>!",
            "Try predicting what happens when you <b>double element spacing d</b> or <b>lose 2 array elements</b>!",
        ),
    ),
    "ProblemGenerator": dict(
        see=(
            "<b>Γεννήτρια άπειρων αριθμητικών ασκήσεων</b> με πλήρη λύση LaTeX βήμα-βήμα και εξαγωγή "
            "ολόκληρων σετ εξετάσεων σε PDF, Moodle XML και GIFT.",
            "<b>Endless numerical problem generator</b> with step-by-step LaTeX solutions and batch exam export "
            "to PDF, Moodle XML, and GIFT.",
        ),
        controls=(
            "<b>Κεφάλαιο / Seed:</b> επιλογή ύλης. <b>Έλεγχος:</b> ελέγχει αυτόματα μονάδες & πρόσημο. "
            "<b>Εξαγωγή σετ:</b> δημιουργεί N μοναδικές ασκήσεις για Moodle/eClass.",
            "<b>Chapter / Seed:</b> pick topic & variant. <b>Check:</b> detects unit (×1000) and sign mistakes. "
            "<b>Export set:</b> creates N unique problems for Moodle/eClass.",
        ),
        try_this=(
            "Πάτα <b>Νέα άσκηση</b>, γράψε μια εκτίμηση και πάτα <b>Δείξε τη λύση</b> για να δεις όλα τα βήματα LaTeX.",
            "Click <b>New problem</b>, test an answer, then press <b>Show solution</b> to inspect every LaTeX step.",
        ),
    ),
    "DerivationStudio": dict(
        see=(
            "<b>Ζωντανές εξισώσεις LaTeX βήμα-προς-βήμα:</b> καθώς κινείς τους ολισθητές, βλέπεις τους "
            "αριθμούς να αντικαθίστανται ζωντανά μέσα στους τύπους Balanis!",
            "<b>Live step-by-step LaTeX derivations:</b> as you drag sliders, every number substitutes live "
            "right inside the Balanis equations!",
        ),
        controls=(
            "Επίλεξε τύπο/κεφάλαιο και μετακίνησε τις παραμέτρους για να παρακολουθήσεις τον υπολογισμό γραμμή-γραμμή.",
            "Choose a formula topic and adjust parameters to follow each algebraic step live.",
        ),
        try_this=(
            "Επίλεξε <b>Σχεδιασμός Patch</b> και παρακολούθησε πώς αλλάζουν τα εreff, ΔL και L βήμα-βήμα!",
            "Open the <b>Patch Design</b> derivation and watch εreff, ΔL, and L update line-by-line!",
        ),
    ),
    "QuizMode": dict(
        see=(
            "<b>Εξάσκηση πολλαπλής επιλογής με σκορ</b> πάνω σε όλη τη θεωρία κεραιών (Balanis), "
            "με άμεση ανατροφοδότηση και αιτιολόγηση.",
            "<b>Scored multiple-choice practice</b> covering antenna theory fundamentals with instant "
            "feedback and explanations.",
        ),
        controls=(
            "Διάλεξε κατηγορία, επίλεξε απάντηση A–D και πάτα <b>Επόμενη ερώτηση</b>.",
            "Select a topic, click an answer A–D, and press <b>Next question</b>.",
        ),
        try_this=(
            "Στόχευσε σε ένα σερί <b>5/5 σωστών απαντήσεων</b> σε μικτές ερωτήσεις!",
            "Aim for a <b>5/5 streak</b> on mixed antenna theory questions!",
        ),
    ),
    "MCQGallery": dict(
        see=(
            "<b>Οπτικοποιητής εννοιών:</b> γρήγορα, καθαρά διαγράμματα που εξηγούν οπτικά κλασικές "
            "ερωτήσεις εξετάσεων (π.χ. γιατί η διωνυμική δεν έχει πλευρικούς, τι κάνει το έδαφος, κ.ά.).",
            "<b>Concept visualizer:</b> crisp visual reference figures answering classic exam questions "
            "(e.g., why binomial has no sidelobes, what ground planes do, etc.).",
        ),
        controls=(
            "Επίλεξε έννοια από τη λίστα για άμεση οπτική επεξήγηση.",
            "Choose any concept from the list for an immediate visual explanation.",
        ),
        try_this=(
            "Περιηγήσου σε 3–4 έννοιες πριν από ένα τεστ για γρήγορη οπτική επανάληψη!",
            "Flip through 3–4 concepts before an exam for instant visual intuition!",
        ),
    ),
}


def build_guide_html(cls_name):
    """Δημιουργεί καθαρό HTML για το αναδιπλούμενο πλαίσιο '? Guide' μιας σελίδας."""
    g = PAGE_GUIDES.get(cls_name)
    if g is None:
        see = tr("Κίνησε τους ολισθητές αριστερά για να δεις ζωντανά πώς αλλάζουν τα διαγράμματα και οι μετρικές.",
                 "Move the sliders on the left to observe how the plots and antenna metrics respond live.")
        ctrl = tr("Όλοι οι ολισθητές και τα κουμπιά ενημερώνουν άμεσα τους επιλυτές.",
                  "All sliders and controls update the physics solvers immediately.")
        try_t = tr("Πάτα ⇄ για να φέρεις το ζωντανό κύμα σε πλήρες μέγεθος!",
                   "Click ⇄ to swap the live wave into the full main stage!")
    else:
        see = tr(*g["see"])
        ctrl = tr(*g["controls"])
        try_t = tr(*g["try_this"])

    toolbar_legend = tr(
        "<b>Κουμπιά διεπαφής:</b> &nbsp;"
        "<b>☰</b> απόκρυψη πλοήγησης · "
        "<b>⇄</b> ανταλλαγή θέσης κύματος ↔ γραφημάτων (F9) · "
        "<b>▶/⏸</b> παύση / συνεχές κύμα (ξεκινά αυτόματα μόλις μπεις στη σελίδα) · "
        "<b>📐</b> εναλλαγή ζωντανού κύματος / τεχνικού σχεδίου · "
        "<b>⤢</b> μεγέθυνση · "
        "<b>Reset / Pan / Zoom / PNG</b> έλεγχος γραφήματος · "
        "<b>Ctrl+T</b> Dark/Light · <b>Ctrl+P</b> PDF",
        "<b>Interface buttons:</b> &nbsp;"
        "<b>☰</b> toggle sidebar · "
        "<b>⇄</b> swap live wave ↔ plots (F9) · "
        "<b>▶/⏸</b> pause / continuous loop (auto-starts on page entry) · "
        "<b>📐</b> toggle live wave / blueprint sketch · "
        "<b>⤢</b> expand · "
        "<b>Reset / Pan / Zoom / PNG</b> plot tools · "
        "<b>Ctrl+T</b> Dark/Light · <b>Ctrl+P</b> PDF",
    )
    return (
        f"<div style='line-height:1.45;'>"
        f"<b>👁 {tr('Τι βλέπεις:', 'What you are seeing:')}</b> {see}<br>"
        f"<b>🎛 {tr('Τι κάνουν τα κουμπιά & οι έλεγχοι:', 'What the controls do:')}</b> {ctrl}<br>"
        f"<b>🧪 {tr('Δοκίμασε αυτό:', 'Try this:')}</b> {try_t}<br>"
        f"<span style='font-size:11px; opacity:0.85;'>{toolbar_legend}</span>"
        f"</div>"
    )


# ---------------------------------------------------------------------------
#  Έξυπνα Hover Tooltips για ΟΛΕΣ τις παραμέτρους, κουμπιά & KPI badges
# ---------------------------------------------------------------------------

_TOOLTIP_RULES = [
    # Κουμπιά εξαγωγής & ενέργειες
    ("dxf", ("Εξαγωγή 2D σχεδίου CAD (mm) για AutoCAD, FreeCAD, HFSS, CST ή KiCad",
             "Export 2D CAD drawing (mm) for AutoCAD, FreeCAD, HFSS, CST, or KiCad")),
    ("kicad", ("Εξαγωγή έτοιμου PCB footprint (.kicad_mod) για απευθείας εισαγωγή στο KiCad",
               "Export a fabrication-ready KiCad PCB footprint (.kicad_mod)")),
    ("nec", ("Εξαγωγή συρμάτινης κεραίας σε μορφή NEC2 (.nec) για επαλήθευση σε 4nec2 / EZNEC",
             "Export wire geometry as a NEC2 (.nec) deck for verification in 4nec2 / EZNEC")),
    (".s1p", ("Αποθήκευση καμπύλης ανάκλασης S11 σε αρχείο Touchstone (.s1p) συμβατό με VNA",
              "Save S11 reflection sweep as a VNA-compatible Touchstone (.s1p) file")),
    ("csv", ("Εξαγωγή ή φόρτωση πίνακα αριθμητικών δεδομένων (CSV)",
             "Export or load tabular measurement/simulation data (CSV)")),
    ("vna", ("Φόρτωση πραγματικών μετρήσεων VNA (.s1p ή 2-port .s2p)",
             "Load real VNA measurements (.s1p or 2-port .s2p)")),
    ("βελτιστοπ", ("Αυτόματη αναζήτηση βέλτιστων διαστάσεων στο παρασκήνιο (πάτα ξανά για ακύρωση)",
                   "Automatically optimize dimensions in the background (click again to cancel)")),
    ("optimiz", ("Αυτόματη αναζήτηση βέλτιστων διαστάσεων στο παρασκήνιο (πάτα ξανά για ακύρωση)",
                 "Automatically optimize dimensions in the background (click again to cancel)")),
    ("παύση", ("Πάγωμα ή συνέχιση της προσομοίωσης κύματος στον χρόνο",
               "Pause or resume the live wave simulation")),
    ("pause", ("Πάγωμα ή συνέχιση της προσομοίωσης κύματος στον χρόνο",
               "Pause or resume the live wave simulation")),
    ("εκκαθάρ", ("Καθαρισμός των πεδίων και επανεκκίνηση της σκηνής από t = 0",
                 "Clear wave fields and restart the scene from t = 0")),
    ("clear", ("Καθαρισμός των πεδίων και επανεκκίνηση της σκηνής από t = 0",
               "Clear wave fields and restart the scene from t = 0")),
    ("βήμα", ("Προώθηση της προσομοίωσης κατά λίγα χρονικά βήματα για λεπτομερή παρατήρηση",
              "Advance the simulation by a few time steps for frame-by-frame inspection")),
    ("step", ("Προώθηση της προσομοίωσης κατά λίγα χρονικά βήματα για λεπτομερή παρατήρηση",
              "Advance the simulation by a few time steps for frame-by-frame inspection")),
    # Παράμετροι RF / Κεραιών
    ("συχνότ", ("Συχνότητα λειτουργίας f (υψηλότερη συχνότητα ⇒ μικρότερο μήκος κύματος λ = c/f)",
                "Operating frequency f (higher frequency ⇒ shorter wavelength λ = c/f)")),
    ("frequen", ("Συχνότητα λειτουργίας f (υψηλότερη συχνότητα ⇒ μικρότερο μήκος κύματος λ = c/f)",
                 "Operating frequency f (higher frequency ⇒ shorter wavelength λ = c/f)")),
    ("υπόστρωμ", ("Υλικό PCB (FR-4: φθηνό με απώλειες, Rogers: χαμηλές απώλειες RF)",
                  "PCB substrate material (FR-4: low-cost/lossy, Rogers: low-loss RF laminate)")),
    ("substrat", ("Υλικό PCB (FR-4: φθηνό με απώλειες, Rogers: χαμηλές απώλειες RF)",
                  "PCB substrate material (FR-4: low-cost/lossy, Rogers: low-loss RF laminate)")),
    ("πάχος h", ("Πάχος διηλεκτρικού υποστρώματος h (μεγαλύτερο h ⇒ ευρύτερο BW αλλά περισσότερα επιφανειακά κύματα)",
                 "Substrate thickness h (thicker h ⇒ wider bandwidth, more surface-wave loss)")),
    ("height h", ("Πάχος διηλεκτρικού υποστρώματος h (μεγαλύτερο h ⇒ ευρύτερο BW αλλά περισσότερα επιφανειακά κύματα)",
                  "Substrate thickness h (thicker h ⇒ wider bandwidth, more surface-wave loss)")),
    ("στοιχεί", ("Αριθμός ακτινοβολούντων στοιχείων N (περισσότερα στοιχεία ⇒ στενότερη δέσμη & υψηλότερο κέρδος)",
                 "Number of radiating elements N (more elements ⇒ narrower beam & higher directivity)")),
    ("element", ("Αριθμός ακτινοβολούντων στοιχείων N (περισσότερα στοιχεία ⇒ στενότερη δέσμη & υψηλότερο κέρδος)",
                 "Number of radiating elements N (more elements ⇒ narrower beam & higher directivity)")),
    ("προεπιλογ", ("Γρήγορη επιλογή κλασικής περίπτωσης / σχολικού παραδείγματος",
                   "Quickly load a classic textbook or engineering preset")),
    ("preset", ("Γρήγορη επιλογή κλασικής περίπτωσης / σχολικού παραδείγματος",
                "Quickly load a classic textbook or engineering preset")),
    ("δίκτυο", ("Επιλογή τοπολογίας δικτύου προσαρμογής εμπέδησης (L, Stub, λ/4, Chebyshev)",
                "Choose impedance-matching topology (L-network, Stub, λ/4, Binomial, Chebyshev)")),
    ("network", ("Επιλογή τοπολογίας δικτύου προσαρμογής εμπέδησης (L, Stub, λ/4, Chebyshev)",
                 "Choose impedance-matching topology (L-network, Stub, λ/4, Binomial, Chebyshev)")),
    ("r_l", ("Πραγματικό μέρος (αντίσταση) του φορτίου Z_L = R_L + jX_L σε Ω",
             "Real part (resistance) of the load impedance Z_L = R_L + jX_L in Ω")),
    ("x_l", ("Φανταστικό μέρος (αντίδραση) του φορτίου: +j = επαγωγικό, −j = χωρητικό",
             "Imaginary part (reactance) of the load: +j = inductive, −j = capacitive")),
    ("κλίμακα db", ("Εμφάνιση σε λογαριθμική κλίμακα dB ώστε να φαίνονται καθαρά οι ασθενείς πλευρικοί λοβοί",
                    "Display on a logarithmic dB scale to inspect weak sidelobes and deep nulls")),
    ("db scale", ("Εμφάνιση σε λογαριθμική κλίμακα dB ώστε να φαίνονται καθαρά οι ασθενείς πλευρικοί λοβοί",
                  "Display on a logarithmic dB scale to inspect weak sidelobes and deep nulls")),
    ("tan δ", ("Εφαπτομένη διηλεκτρικών απωλειών υποστρώματος (FR-4 ≈ 0.020, Rogers ≈ 0.001)",
               "Substrate dielectric loss tangent (FR-4 ≈ 0.020, low-loss Rogers ≈ 0.001)")),
    ("εr", ("Σχετική διηλεκτρική σταθερά υποστρώματος (μεγαλύτερο εr ⇒ μικρότερο patch αλλά στενότερο BW)",
            "Relative permittivity of substrate (higher εr ⇒ smaller patch, narrower bandwidth)")),
    ("d/λ", ("Απόσταση μεταξύ γειτονικών στοιχείων σε μήκη κύματος (d > λ/(1+sinθ) ⇒ grating lobes!)",
             "Inter-element spacing in wavelengths (d > λ/(1+sinθ) creates unwanted grating lobes!)")),
    ("l/λ", ("Ηλεκτρικό μήκος κεραίας σε μήκη κύματος (λ/2 ≈ 0.50 λ είναι το κλασικό συντονισμένο δίπολο)",
             "Electrical antenna length in wavelengths (0.50 λ is the classic half-wave dipole)")),
    ("sll", ("Στόχος στάθμης πλευρικών λοβών (π.χ. −30 dB ⇒ οι πλευρικοί είναι 1000× ασθενέστεροι)",
             "Target Side-Lobe Level (e.g. −30 dB means sidelobes are 1000× weaker than main beam)")),
    ("φάση β", ("Προοδευτική διαφορά φάσης μεταξύ γειτονικών στοιχείων (στρέφει τη δέσμη ηλεκτρονικά)",
                "Progressive phase shift between adjacent elements (electronically steers the beam)")),
    ("phase β", ("Προοδευτική διαφορά φάσης μεταξύ γειτονικών στοιχείων (στρέφει τη δέσμη ηλεκτρονικά)",
                 "Progressive phase shift between adjacent elements (electronically steers the beam)")),
    ("σάρωση", ("Γωνία στόχευσης της κύριας δέσμης από την κάθετο (broadside = 0°)",
                "Main-beam steering angle measured from broadside (0° = straight ahead)")),
    ("scan", ("Γωνία στόχευσης της κύριας δέσμης από την κάθετο (broadside = 0°)",
              "Main-beam steering angle measured from broadside (0° = straight ahead)")),
    ("f/d", ("Λόγος εστιακής απόστασης προς διάμετρο πιάτου (0.35–0.50 είναι η συνήθης βέλτιστη περιοχή)",
             "Focal-length-to-diameter ratio of the dish (0.35–0.50 is typically optimal)")),
    ("z₀", ("Χαρακτηριστική εμπέδηση γραμμής μεταφοράς / συστήματος (συνήθως 50 Ω)",
            "System / transmission-line characteristic impedance (typically 50 Ω)")),
    ("z0", ("Χαρακτηριστική εμπέδηση γραμμής μεταφοράς / συστήματος (συνήθως 50 Ω)",
            "System / transmission-line characteristic impedance (typically 50 Ω)")),
    ("q ", ("Συντελεστής ποιότητας Q (υψηλότερο Q ⇒ στενότερο εύρος ζώνης / μικρότερες απώλειες στοιχείων)",
            "Quality factor Q (higher Q ⇒ narrower bandwidth or lower component loss)")),
    ("gate", ("Χρονική πύλη (Time-Domain Gating): κρατά μόνο τις ανακλάσεις μέσα στο παράθυρο [t_min, t_max]",
              "Time-Domain Gate: keeps only reflections inside [t_min, t_max] to strip room echoes")),
    ("πύλη", ("Χρονική πύλη (Time-Domain Gating): κρατά μόνο τις ανακλάσεις μέσα στο παράθυρο [t_min, t_max]",
              "Time-Domain Gate: keeps only reflections inside [t_min, t_max] to strip room echoes")),
    ("θ_s", ("Γωνία άφιξης του επιθυμητού σήματος (SOI) όπου η διάταξη εστιάζει κέρδος 0 dB",
             "Angle of arrival of the desired Signal of Interest (SOI) where the array points its main beam")),
    ("παρεμβολ", ("Γωνία παρεμβολέα όπου ο MVDR ανοίγει βαθύ μηδενισμό (−60 dB)",
                  "Interferer angle where MVDR carves a deep null (−60 dB)")),
    ("interfer", ("Γωνία παρεμβολέα όπου ο MVDR ανοίγει βαθύ μηδενισμό (−60 dB)",
                  "Interferer angle where MVDR carves a deep null (−60 dB)")),
    ("συσχέτιση", ("Συσχέτιση φακέλου ρ μεταξύ κεραιών MIMO (0 = ανεξάρτητες/μέγιστη χωρητικότητα, 1 = ίδιες)",
                   "Antenna correlation ρ in MIMO (0 = independent/max capacity, 1 = identical)")),
    ("correl", ("Συσχέτιση φακέλου ρ μεταξύ κεραιών MIMO (0 = ανεξάρτητες/μέγιστη χωρητικότητα, 1 = ίδιες)",
                "Antenna correlation ρ in MIMO (0 = independent/max capacity, 1 = identical)")),
    ("snr", ("Λόγος σήματος προς θόρυβο (Signal-to-Noise Ratio) σε dB",
             "Signal-to-Noise Ratio in dB")),
    ("τμήματα", ("Πλήθος διακριτών τμημάτων σύρματος στον επιλυτή MoM (περισσότερα = μεγαλύτερη ακρίβεια)",
                 "Number of wire segments in the MoM solver (more = higher accuracy)")),
    ("segments", ("Πλήθος διακριτών τμημάτων σύρματος στον επιλυτή MoM (περισσότερα = μεγαλύτερη ακρίβεια)",
                  "Number of wire segments in the MoM solver (more = higher accuracy)")),
    ("σπείρες", ("Αριθμός σπειρών της κεραίας (αυξάνει κέρδος / αντίσταση ακτινοβολίας)",
                 "Number of turns (increases gain / radiation resistance)")),
    ("turns", ("Αριθμός σπειρών της κεραίας (αυξάνει κέρδος / αντίσταση ακτινοβολίας)",
               "Number of turns (increases gain / radiation resistance)")),
    ("εργαλείο", ("Επιλογή τι ζωγραφίζεις όταν σύρεις το αριστερό κλικ πάνω στον καμβά FDTD",
                  "Choose what you paint when left-dragging on the live 60 FPS FDTD canvas")),
    ("mouse tool", ("Επιλογή τι ζωγραφίζεις όταν σύρεις το αριστερό κλικ πάνω στον καμβά FDTD",
                    "Choose what you paint when left-dragging on the live 60 FPS FDTD canvas")),
    # KPI Metrics
    ("zin", ("Μιγαδική εμπέδηση εισόδου R + jX (ιδανικά κοντά σε 50 + j0 Ω για μέγιστη μεταφορά ισχύος)",
             "Complex input impedance R + jX (ideally near 50 + j0 Ω for maximum power transfer)")),
    ("d₀", ("Μέγιστη κατευθυντικότητα (dBi) — πόσο πιο ισχυρή είναι η δέσμη σε σχέση με ισοτροπική κεραία",
            "Maximum directivity (dBi) — how strongly power is focused compared to an isotropic radiator")),
    ("f/b", ("Λόγος Εμπρός / Πίσω (Front-to-Back ratio σε dB): πόσο καλύτερα εκπέμπει μπροστά απ' ό,τι πίσω",
             "Front-to-Back ratio (dB): how much stronger forward radiation is than backward radiation")),
    ("vswr", ("Λόγος στάσιμου κύματος τάσης (1.0 = τέλεια προσαρμογή, < 2.0 = καλό, > 3 = ισχυρή ανάκλαση)",
              "Voltage Standing Wave Ratio (1.0 = perfect match, < 2.0 = good, > 3 = strong reflection)")),
    ("hpbw", ("Εύρος δέσμης μισής ισχύος (−3 dB): γωνιακό πλάτος του κύριου λοβού",
              "Half-Power Beamwidth (−3 dB): angular width of the main radiation lobe")),
    ("bw", ("Κλασματικό εύρος ζώνης λειτουργίας (όπου |S11| < −10 dB ή VSWR < 2)",
            "Fractional operating bandwidth (where |S11| < −10 dB or VSWR < 2)")),
    ("axial ratio", ("Λόγος αξόνων (Axial Ratio): 1 (0 dB) = τέλεια κυκλική πόλωση, ∞ = γραμμική πόλωση",
                     "Axial Ratio: 1 (0 dB) = pure circular polarization, ∞ = linear polarization")),
    ("λόγος αξόνων", ("Λόγος αξόνων (Axial Ratio): 1 (0 dB) = τέλεια κυκλική πόλωση, ∞ = γραμμική πόλωση",
                      "Axial Ratio: 1 (0 dB) = pure circular polarization, ∞ = linear polarization")),
    ("ar (db)", ("Λόγος αξόνων (Axial Ratio): 1 (0 dB) = τέλεια κυκλική πόλωση, ∞ = γραμμική πόλωση",
                 "Axial Ratio: 1 (0 dB) = pure circular polarization, ∞ = linear polarization")),
    ("ecc", ("Envelope Correlation Coefficient (στόχος < 0.5 για καλή απόδοση MIMO)",
             "Envelope Correlation Coefficient (target < 0.5 for good MIMO diversity)")),
    ("sinr", ("Λόγος Σήματος προς Παρεμβολή + Θόρυβο (μεγαλύτερο = καλύτερη καταστολή παρεμβολέων)",
              "Signal-to-Interference-plus-Noise Ratio (higher = stronger interferer rejection)")),
    ("e_cd", ("Απόδοση ακτινοβολίας (ποσοστό ισχύος που ακτινοβολείται αντί να χάνεται σε θερμότητα)",
              "Radiation efficiency (fraction of input power actually radiated instead of lost as heat)")),
]


def tooltip_for_text(text):
    """Επιστρέφει φιλικό δίγλωσσο tooltip για οποιοδήποτε label/button/KPI κλειδί (ή '')."""
    if not text:
        return ""
    low = str(text).strip().lower()
    if low in ("ar", "ar:", "ar="):
        return tr("Λόγος αξόνων (Axial Ratio): 1 (0 dB) = τέλεια κυκλική πόλωση, ∞ = γραμμική πόλωση",
                  "Axial Ratio: 1 (0 dB) = pure circular polarization, ∞ = linear polarization")
    for needle, pair in _TOOLTIP_RULES:
        if needle in low:
            return tr(*pair)
    return ""
