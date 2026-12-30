# -*- coding: utf-8 -*-
"""
Fiche clinique narrative (style « observation commentée ») —
Chondrosarcome du condyle fémoral externe droit (44 ans) — AMMOUR Farida.
Même structure que la fiche « pied paralytique post-traumatique (17 ans) ».
Usage : python build_fiche_narrative.py
"""
import os
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import cm
from reportlab.lib import colors
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, Table,
                                TableStyle, KeepTogether, ListFlowable, ListItem)
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "FICHE_CLINIQUE_CHONDROSARCOME_AMMOUR_FARIDA.pdf")

pdfmetrics.registerFont(TTFont("Sans", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"))
pdfmetrics.registerFont(TTFont("SansB", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"))
pdfmetrics.registerFont(TTFont("Serif", "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"))
pdfmetrics.registerFont(TTFont("SerifB", "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"))
pdfmetrics.registerFont(TTFont("SansI", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"))

INK = colors.HexColor("#1a1a1a")
GREY = colors.HexColor("#666666")
LINE = colors.HexColor("#bbbbbb")
FILL = colors.HexColor("#f2f2f2")

title_st = ParagraphStyle("title", fontName="SerifB", fontSize=17, leading=22, textColor=INK)
meta_st = ParagraphStyle("meta", fontName="Sans", fontSize=10.5, leading=14, textColor=GREY)
h1_st = ParagraphStyle("h1", fontName="SansB", fontSize=13, leading=17, spaceBefore=16,
                       spaceAfter=6, textColor=INK)
h2_st = ParagraphStyle("h2", fontName="SansB", fontSize=11, leading=15, spaceBefore=10,
                       spaceAfter=4, textColor=INK)
body_st = ParagraphStyle("body", fontName="Sans", fontSize=10.3, leading=14.2, textColor=INK,
                         spaceAfter=6)
bullet_st = ParagraphStyle("bullet", parent=body_st, leftIndent=14, bulletIndent=2, spaceAfter=3)
note_st = ParagraphStyle("note", fontName="SansI", fontSize=9.3, leading=12.5,
                         textColor=GREY, spaceBefore=2, spaceAfter=6)
cell_st = ParagraphStyle("cell", fontName="Sans", fontSize=9.6, leading=12.8, textColor=INK)
cellb_st = ParagraphStyle("cellb", fontName="SansB", fontSize=9.6, leading=12.8, textColor=INK)

PAGES = [0]

def footer(canvas, doc):
    PAGES[0] = doc.page
    canvas.saveState()
    canvas.setFont("Sans", 9)
    canvas.setFillColor(GREY)
    canvas.drawCentredString(letter[0] / 2, 1.5 * cm, "%d / %d" % (doc.page, TOTAL[0]))
    canvas.restoreState()

TOTAL = [19]

doc = SimpleDocTemplate(OUT, pagesize=letter,
                        leftMargin=2.1 * cm, rightMargin=2.1 * cm,
                        topMargin=2.0 * cm, bottomMargin=2.4 * cm,
                        title="Fiche clinique - chondrosarcome du condyle fémoral externe droit (44 ans)")
E = []

def H1(t): E.append(Paragraph(t, h1_st))
def H2(t): E.append(Paragraph(t, h2_st))
def B(t): E.append(Paragraph(t, body_st))
def NOTE(t): E.append(Paragraph(t, note_st))

def bullets(items, style=bullet_st):
    E.append(ListFlowable([ListItem(Paragraph(i, style), leftIndent=16) for i in items],
                          bulletType="bullet", start="•", leftIndent=10,
                          bulletFontSize=9))

def table(rows, widths, header=True):
    data = []
    for ri, row in enumerate(rows):
        st = cellb_st if (header and ri == 0) else cell_st
        data.append([Paragraph(str(c), st) for c in row])
    t = Table(data, colWidths=widths, repeatRows=1 if header else 0)
    t.setStyle(TableStyle([
        ("GRID", (0, 0), (-1, -1), 0.5, LINE),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, FILL]),
    ] + ([("BACKGROUND", (0, 0), (-1, 0), FILL)] if header else [])))
    E.append(t)
    E.append(Spacer(1, 8))

# ============================================================
# PAGE DE TITRE (inline)
# ============================================================
E.append(Paragraph("Fiche clinique - chondrosarcome du condyle fémoral externe droit (44 ans)", title_st))
E.append(Spacer(1, 4))
E.append(Paragraph("30/12/2026 · EHU Oran — chirurgie orthopédique et traumatologique", meta_st))
E.append(Spacer(1, 10))

# ------------------------------------------------------------
H1("Identité et sources du dossier")
B("Patiente de 44 ans, hospitalisée en chirurgie orthopédique et traumatologique à Oran pour la "
  "prise en charge chirurgicale d'un chondrosarcome conventionnel bien différencié de bas grade du "
  "condyle fémoral externe droit, diagnostiqué par biopsie et validé en réunion de concertation "
  "pluridisciplinaire (RCP Onco-Sarcome du 07/09/2026).")
table([
    ["Champ", "Donnée"],
    ["Nom, prénom", "AMMOUR Farida (écrit aussi « AMOUR Farida » sur les comptes rendus d'imagerie "
     "et de laboratoire ; orthographe à confirmer)"],
    ["Sexe", "Féminin"],
    ["Âge", "44 ans ; 43 ans sur les documents d'avril 2026 (cohérent si l'anniversaire est entre "
     "avril et novembre)"],
    ["Date de naissance", "07/11/1982 (CR de laboratoire du 10/09/2026)"],
    ["Lieu de naissance", "Chlef (fiche RCP)"],
    ["Résidence", "Chlef"],
    ["Téléphone", "Non reproduit volontairement"],
    ["Côté atteint", "Droit (genou droit, condyle fémoral externe)"],
    ["Service", "Chirurgie orthopédique et traumatologique, EHU Oran "
     "(proposition d'hospitalisation : médecin chef Pr A.D. Midas)"],
    ["Médecins traitants", "Service de chirurgie orthopédique et traumatologique — EHU d'Oran ; "
     "orientation depuis l'EHS UMC Oued Tlelat"],
    ["RCP", "RCP Onco-Sarcome du 07/09/2026, fiche patiente n° 1, Centre Hospitalo-Universitaire Oran"],
    ["Mode d'entrée", "Non précisé (Consultation / Urgence / Transfert) : à compléter"],
    ["Chambre, lit", "À compléter"],
    ["Groupe sanguin", "À compléter (recherche en cours dans le dossier)"],
], [4.2 * cm, 12.4 * cm])
B("Sources : deux comptes rendus d'anatomopathologie (Dr Kadri Amine, 27/06/2026 et 16/09/2026), "
  "fiche RCP Onco-Sarcome du 07/09/2026, radiographie du genou droit (20/04/2026), deux IRM "
  "(21/04/2026 et 24/09/2026), deux TDM thoraco-abdomino-pelviennes (22/04/2026 et 10/09/2026), "
  "NFS (04/11/2026), ECBU (05/11/2026), biochimie (10/09/2026), sérologies virales, écho-doppler "
  "des membres inférieurs (04/11/2026), ordonnance EHU et proposition d'hospitalisation "
  "photographiées, et l'ensemble des documents transmis pour ce dossier.")
B("La fiche ne dispose pas d'observation écrite d'examen clinique : l'examen reprend la fiche RCP "
  "et les données indirectes des comptes rendus ; les champs non documentés sont marqués "
  "« à compléter ».")

# ------------------------------------------------------------
H1("Motif d'hospitalisation")
B("Hospitalisation pour traitement chirurgical d'un chondrosarcome conventionnel bien différencié "
  "de bas grade (grade 1) du condyle fémoral externe du genou droit : résection large en "
  "monobloc avec reconstruction par prothèse massive modulaire du genou, avec exérèse du "
  "trajet de biopsie, proposée en RCP le 07/09/2026.")
B("Motif de consultation : douleurs du genou droit s'accentuant depuis environ 5 ans, bilan "
  "d'une lésion ostéolytique du condyle fémoral externe confirmée histologiquement.")

# ------------------------------------------------------------
H1("Antécédents")
table([
    ["Type", "Données"],
    ["Médicaux", "RAS (fiche RCP). Pas de polyneuropathie ni de diabète signalés."],
    ["Chirurgicaux", "RAS (fiche RCP) ; biopsie osseuse du condyle fémoral externe du 22/06/2026 "
     "(trajet à exciser lors de la chirurgie définitive)"],
    ["Gynéco-obstétricaux", "À compléter (patiente de 44 ans)"],
    ["Nodules mammaires", "Formations nodulaires bilatérales découvertes sur la TDM du 22/04/2026 ; "
     "cytologie du 16/09/2026 : adénofibromes bilatéraux bénins"],
    ["Allergies", "À compléter"],
    ["Familiaux", "À compléter (pas de sarcome familial signalé)"],
    ["Mode de vie", "Profession, tabac, activité : non précisés dans le dossier"],
], [4.2 * cm, 12.4 * cm])

# ------------------------------------------------------------
H1("Histoire de la maladie")
B("Douleurs du genou droit progressives depuis environ 5 ans, sans traumatisme déclenchant "
  "rapporté, amenant à une imagerie en avril 2026 qui découvre une lésion ostéolytique du "
  "condyle fémoral externe ; la biopsie en confirme la nature tumorale maligne de bas grade.")
table([
    ["Date", "Événement"],
    ["≈ 2021", "Début supposé des douleurs du genou droit, progressives (évolution « environ 5 ans » "
     "selon la fiche RCP)"],
    ["20/04/2026", "Radiographie du genou droit en charge (cabinet Dr Youcef Samir) : lésion "
     "ostéolytique du condyle externe, entourée au feutre sur le document"],
    ["21/04/2026", "IRM du genou droit (CMS SOPREC, Dr Merabet) : lésion ostéolytique tissulaire "
     "épiphyso-métaphysaire condylienne fémorale externe 43 × 38 mm sur hauteur 45,5 mm ; évoque "
     "chondrosarcome à cellules claires / chondroblastome"],
    ["22/04/2026", "TDM TAP (CMS SOPREC) : sans particularité ; NB : nodules mammaires bilatéraux "
     "à confronter à la mammographie / échographie"],
    ["22/06/2026", "Biopsie osseuse du condyle fémoral externe"],
    ["27/06/2026", "Anatomopathologie (Dr Kadri) : chondrosarcome conventionnel bien différencié "
     "de bas grade, grade 1 (O'Neal & Ackerman / OMS 2020)"],
    ["07/09/2026", "RCP Onco-Sarcome : mammographie / échographie mammaire avant la chirurgie et "
     "actualisation du bilan d'extension ; indication opératoire retenue"],
    ["10/09/2026", "TDM TAP de contrôle : absence de lésion secondaire ; biochimie normale"],
    ["15–16/09/2026", "Cytologie mammaire (Dr Kadri) : adénofibromes bilatéraux, absence de "
     "signe de malignité"],
    ["24/09/2026", "IRM genou + fémur droit : processus 47 × 48 × 39 mm ; rupture corticale "
     "externe en regard du trajet de biopsie ; absence de skip metastasis"],
    ["04–05/11/2026", "Bilan pré-opératoire : NFS, sérologies virales, ECBU, écho-doppler des "
     "membres inférieurs : normaux / négatifs"],
], [3.2 * cm, 13.4 * cm])
H2("Mécanisme et interprétation")
B("Tumeur maligne primitive de l'os, de différenciation cartilagineuse, découverte à un stade "
  "local : l'évolution lente sur plusieurs années et le caractère « silencieux » de la lésion "
  "(pas de masse, pas de fracture) sont typiques du chondrosarcome de bas grade. La croissance "
  "progressive explique le laminement cortical sans fracture. L'hypothèse diagnostique initiale "
  "(chondrosarcome à cellules claires ou chondroblastome, suggérée par l'IRM d'avril) a été "
  "corrigée par l'histologie : chondrosarcome conventionnel bien différencié.")
H2("Traitements déjà reçus")
B("Rééducation / antalgiques : non précisés, à compléter. Aucune chimiothérapie ni "
  "radiothérapie préalable (ce qui est cohérent : elles ne sont pas indiquées dans cette tumeur).")

# ------------------------------------------------------------
H1("Signes fonctionnels")
bullets([
    "Douleurs du genou droit, progressives, évoluant depuis environ 5 ans, s'accentuant avec le temps.",
    "Pas de déformation du membre décrite à l'examen.",
    "Pas de troubles vasculo-nerveux signalés (confirmé par l'écho-doppler normal).",
    "Pas de masse des parties molles signalée en dehors du trajet de biopsie (IRM).",
    "Pas de signes généraux décrits (altération de l'état général, fièvre, amaigrissement) : à documenter.",
])

# ------------------------------------------------------------
H1("Examen clinique")
B("Patiente consciente, coopérante, en bon état général (fiche RCP). Genou droit : pas de "
  "déformation à l'examen clinique, peau d'allure habituelle en regard ; absence de troubles "
  "vasculo-nerveux ; genou et hanche fonctionnels. Les données ci-dessous viennent de la fiche "
  "RCP et des comptes rendus ; les colonnes de droite listent ce qui reste à documenter.")
table([
    ["Rubrique", "Données", "À documenter"],
    ["Examen général", "Bon état général (fiche RCP) ; ECG et bilan pré-opératoire normaux "
     "(04–05/11/2026)", "Poids, taille, TA, périmètre de marche"],
    ["Inspection", "Pas de déformation ; peau d'allure habituelle en regard ; cicatrice de "
     "biopsie du condyle externe à situer", "Photos cliniques, cicatrice de biopsie (longueur, "
     "inflammation), amyotrophie du quadriceps"],
    ["Palpation", "Non décrite en détail", "Masse douloureuse, chaleur locale, point de "
     "cortical rompu, trajet du nerf fibulaire commun"],
    ["Mobilité du genou", "Balance articulaire non chiffrée", "Amplitudes actives/passives "
     "au goniomètre ; test de Lachman et tiroirs (sécurité)"],
    ["Examen vasculaire", "Absence de troubles vasculo-nerveux ; écho-doppler des membres "
     "inférieurs normal (04/11/2026)", "Pouls pédieux et tibial postérieur, temps de recoloration"],
    ["Examen neurologique", "Absence de troubles vasculo-nerveux (fiche RCP)", "Sensibilité du "
     "territoire fibulaire commun, force cotée 0–5 des loges de la jambe (référence pré-opératoire)"],
    ["Autres appareils", "Seins : adénofibromes bilatéraux bénins (cytologie 16/09/2026) ; "
     "TDM thoraco-abdomino-pelvienne normale", "Examen cardio-vasculaire et pleuro-pulmonaire "
     "chiffré pour l'anesthésie"],
], [3.0 * cm, 6.8 * cm, 6.8 * cm])

# ------------------------------------------------------------
H1("Résumé clinique")
B("Patiente de 44 ans, sans antécédent, suivie depuis avril 2026 pour des douleurs progressives "
  "du genou droit ayant révélé une lésion ostéolytique du condyle fémoral externe. L'IRM "
  "(43 × 38 mm sur hauteur 45,5 mm) montrait une lésion épiphyso-métaphysaire laminant la "
  "corticale sans franchissement de l'os sous-chondral. La biopsie du 22/06/2026 a conclu à un "
  "chondrosarcome conventionnel bien différencié de bas grade (grade 1 — O'Neal & Ackerman / "
  "OMS 2020).")
B("La RCP Onco-Sarcome du 07/09/2026 a demandé l'exploration des nodules mammaires (réalisée : "
  "adénofibromes bénins) et l'actualisation du bilan d'extension (TDM TAP du 10/09/2026 : "
  "normale). L'IRM du 24/09/2026 retrouve un processus de 47 × 48 × 39 mm avec rupture corticale "
  "externe localisée en regard du trajet de biopsie, sans skip metastasis. Le bilan "
  "pré-opératoire (biologie, sérologies, ECBU, écho-doppler) est sans anomalie. Une chirurgie "
  "à visée carcinologique est programmée : résection large en monobloc avec reconstruction par "
  "prothèse massive modulaire du genou et exérèse du trajet de biopsie.")

# ------------------------------------------------------------
H1("Examens biologiques")
table([
    ["Paramètre", "Résultat", "Référence", "Interprétation"],
    ["Leucocytes (G.B.)", "6,61 ×10⁹/L", "4–10 ×10⁹/L", "Normal"],
    ["Hématies (G.R.)", "4,46 ×10¹²/L", "4,2–5,4 ×10¹²/L", "Normal"],
    ["Hémoglobine (Hb)", "12,5 g/dL", "12–16 g/dL", "Normal"],
    ["Hématocrite (Ht)", "42,9 %", "36–46 %", "Normal"],
    ["Plaquettes", "269 ×10⁹/L", "150–400 ×10⁹/L", "Normal"],
    ["Urée sanguine", "0,20 g/L", "0,10–0,50 g/L", "Normal"],
    ["Créatininémie", "5,43 mg/L", "Femme : 5,1–9,5 mg/L", "Normal"],
    ["Sérologies VIH, VHB (HBs, HBc), VHC, syphilis", "Négatives", "—", "Négatives"],
    ["ECBU", "Limpide, leucocytes rares < 10/μL, culture négative", "—", "Stérile"],
], [4.6 * cm, 5.0 * cm, 3.4 * cm, 3.6 * cm])
B("Dates : NFS et sérologies du 04/11/2026 (laboratoire Frères Khelif, Chorfa), ECBU du "
  "05/11/2026 (Dr Fellague Chebra), biochimie du 10/09/2026 (CMS SOPREC). Marqueurs tumoraux "
  "(AFP, CEA, CA 19-9, NSE, CA 15-5, CA 125) : non dosés. Bilan de coagulation (TQ, TP, TCK, "
  "INR) et groupe sanguin avec RAI : à compléter avant le bloc.")

# ------------------------------------------------------------
H1("Examen radiologique")
H2("Radiographie du genou droit (20/04/2026, en charge)")
B("Lésion ostéolytique géographique du condyle fémoral externe, entourée au feutre sur le "
  "document photographié : limites lisérées, corticale laminée sans rupture visible sur ce "
  "cliché, interligne respecté. Pas de calcification majeure du matrix sur le cliché.")
H2("IRM du genou droit (21/04/2026, CMS SOPREC, Dr Merabet)")
B("Lésion ostéolytique tissulaire épiphyso-métaphysaire condylienne fémorale externe, "
  "discrètement soufflante, ovalaire, bien limitée, excentrée : 43 × 38 mm sur hauteur 45,5 mm. "
  "En hyposignal T1, hypersignal T2-DP, hypersignal diffusion ; prise de contraste périphérique "
  "et centrale par endroits entourée d'une fine bande en hyposignal. Lamine la corticale et "
  "arrive au niveau de l'os sous-chondral sans franchissement ; absence d'œdème osseux franc et "
  "d'infiltration des parties molles. Lésion méniscale interne grade 1 et externe grade 2 ; "
  "hydarthrose de minime abondance. La lésion évoquait un chondrosarcome à cellules claires / "
  "chondroblastome.")
H2("IRM de contrôle genou + fémur droit (24/09/2026, Dr Mekdour)")
B("Processus tumoral métaphyso-épiphysaire du condyle fémoral externe : contours nets polylobés, "
  "47 mm sur hauteur 48 mm et 39 mm de grand axe, fin liséré de sclérose, signal normal du reste "
  "du fémur. Amincissement des corticales inférieure et latérale, rupture corticale externe en "
  "regard du trajet de biopsie avec petites lyses corticales inférieures ; hypersignal T2 "
  "intense, rehaussement arciforme et floconneux ; absence d'extension intra-articulaire ou aux "
  "parties molles ; absence de lésion du reste du fémur (pas de skip metastasis).")
H2("TDM thoraco-abdomino-pelvienne (22/04/2026 puis 10/09/2026, CMS SOPREC)")
B("Étage thoracique : pas de nodule suspect, pas d'adénopathie médiastinale, pas d'épanchement. "
  "Étage abdomino-pelvien : foie, rate, pancréas, reins, surrénales normaux ; pas de masse "
  "profonde, pas de lésion osseuse suspecte. Conclusion : absence de lésion secondaire ; NB "
  "sur la première TDM : formations nodulaires mammaires bilatérales (résolues : adénofibromes "
  "bénins).")
H2("Écho-doppler vasculaire des membres inférieurs (04/11/2026, Dr Dekkiche)")
B("Pas de thrombose veineuse profonde récente, semi-récente ni séquellaire ; pas de lésion des "
  "artères des membres inférieurs.")

# ------------------------------------------------------------
H1("Anatomopathologie et grading")
B("Biopsie du 22/06/2026 (Dr Kadri Amine, laboratoire d'anatomie pathologique, USTO-Oran ; "
  "CR n° 1261.6B du 27/06/2026) : fragments de 5 à 8 mm ; substance cartilagineuse bien "
  "différenciée en lobules de matrice chondroïde englobant des logettes de tailles différentes ; "
  "chondrocytes avec atypies nucléaires modérées et binucléation ; chromatine densifiée et "
  "vésiculeuse ; environ 5 mitoses / 10 champs (×40) ; îlots isogéniques et résorption osseuse "
  "focale.")
B("Conclusion : aspect histologique d'un chondrosarcome conventionnel bien différencié de bas "
  "grade — tumeur grade 1 selon la classification O'Neal & Ackerman / OMS 2020.")
table([
    ["Grade", "Cellularité", "Atypies", "Mitoses", "Comportement", "Survie à 10 ans"],
    ["Grade 1 (ACT)", "Faible", "Modérées, binucléation", "Rares (≤ 2/10)", "Localement agressif, "
     "métastase exceptionnelle", "≈ 83–90 %"],
    ["Grade 2", "Modérée", "Nettes, hyperchromatiques", "Présentes", "Récidive locale, métastases "
     "possibles", "≈ 60–70 %"],
    ["Grade 3", "Forte", "Marquées, pléomorphes", "Nombreuses", "Métastases pulmonaires "
     "fréquentes", "< 30 %"],
], [2.4 * cm, 2.2 * cm, 3.3 * cm, 2.4 * cm, 4.5 * cm, 2.0 * cm])
B("OMS 2020 : dans les os longs des membres, le « chondrosarcome grade 1 » est renommé tumeur "
  "cartilagineuse atypique (ACT) — tumeur intermédiaire, localement agressive, qui ne "
  "métastase pratiquement jamais ; un traitement intra-lésional étendu est alors acceptable. "
  "Dans le pelvis et le rachis, la lésion garde sa classification maligne et impose une résection "
  "large. Le présent cas (condyle fémoral) se situe dans le premier groupe, avec deux éléments "
  "de prudence : la taille (43–47 mm) et la rupture corticale au trajet de biopsie.")

# ------------------------------------------------------------
H1("Diagnostics différentiels")
table([
    ["Lésion", "Arguments pour", "Arguments contre (notre cas)"],
    ["Enchondrome", "Calcifications en anneaux, indolore", "Douleur progressive, taille 43–47 mm, "
     "atypies histologiques, rehaussement nodulaire"],
    ["Chondroblastome", "Sujet jeune (< 25 ans), épiphyse, sclérose péri-lésionnelle", "Âge 44 ans, "
     "volume important, histologie maligne"],
    ["Chondrosarcome à cellules claires", "Épiphyse de l'adulte, lytique bien limité", "Histologie : "
     "cartilage hyalin conventionnel, pas de cellules claires"],
    ["Tumeur à cellules géantes", "Épiphyse, sujet 20–40 ans, lytique pur", "Matrix chondroïde, "
     "gradation cartilagineuse"],
    ["Ostéosarcome / sarcome d'Ewing", "Sujet jeune, douleur nocturne, masse, fièvre", "Âge, "
     "évolution lente, absence de composante des parties molles (sauf trajet de biopsie)"],
    ["Métastase osseuse", "Âge > 50 ans, lésions multiples", "Lésion unique, bilan d'extension "
     "négatif, histologie cartilagineuse"],
], [3.4 * cm, 6.0 * cm, 7.2 * cm])
NOTE("La confrontation clinique + imagerie + histologie reste la règle d'or : la biopsie d'une "
     "tumeur cartilagineuse est pauvre en cellules et l'erreur d'échantillonnage est fréquente ; "
     "un « enchondrome » histologique n'exclut jamais un chondrosarcome si l'imagerie est "
     "suspecte.")

# ------------------------------------------------------------
H1("RCP Onco-Sarcome du 07/09/2026")
table([
    ["Champ", "Donnée"],
    ["Participants", "Équipe de chirurgie orthopédique et traumatologique (EHU d'Oran) ; "
     "réunion pluridisciplinaire onco-sarcome"],
    ["Organe", "Fémur distal (condyle fémoral externe droit)"],
    ["Synthèse", "Radio standard 20/04/2026 : lésion ostéolytique du condyle externe ; IRM du "
     "21/04/2026 : lésion épiphyso-métaphysaire soufflante laminant la corticale sans "
     "franchissement ; anapath 27/06/2026 : chondrosarcome conventionnel bien différencié de bas "
     "grade, grade 1 (O'Neal & Ackerman / OMS 2020)"],
    ["Proposition", "Demander une mammographie et une échographie mammaire pour explorer les "
     "nodules mammaires avant l'indication chirurgicale ; actualisation du bilan d'extension "
     "(TDM TAP) ; puis traitement chirurgical"],
    ["Suivi", "Cytologie mammaire 16/09/2026 : adénofibromes bénins ; TDM TAP 10/09/2026 : "
     "normale ; IRM 24/09/2026 : rupture corticale au trajet de biopsie — chirurgie programmée"],
], [3.2 * cm, 13.4 * cm])

# ------------------------------------------------------------
H1("Traitement")
H2("Indication")
bullets([
    "Confirmation histologique d'un chondrosarcome conventionnel bien différencié grade 1 (ACT) "
    "après biopsie du 22/06/2026.",
    "Lésion symptomatique et évolutive : douleurs progressives depuis ≈ 5 ans.",
    "Volume lésionnel significatif : 43–47 mm avec laminement cortical (IRM des 21/04 et 24/09/2026).",
    "Rupture corticale externe localisée en regard du trajet de biopsie (IRM du 24/09/2026) — "
    "impose une résection large en bloc (contre-indique le simple curetage).",
    "Bilan d'extension négatif (TDM TAP du 10/09/2026) ; adénofibromes mammaires bénins (16/09/2026).",
    "Bilan pré-opératoire sans anomalie (04–05/11/2026) : patiente opérable.",
    "Indication validée en RCP Onco-Sarcome du 07/09/2026.",
])
H2("But du traitement")
bullets([
    "Exérèse carcinologique complète en monobloc : marges saines, prévenir la récidive locale "
    "et la dédifférenciation (5–10 % des récidives de grade 1 se transforment).",
    "Résection large emportant le trajet de biopsie et la corticale rompue (contamination tumorale).",
    "Reconstruction par prothèse massive modulaire du genou : stabilité immédiate et fonction du membre.",
    "Cartographie histologique fiable : pièce de résection + prélèvements médullaires (examen extemporané).",
    "Éviter toute dissémination : jamais d'effraction tumorale, exérèse en un seul bloc.",
])
H2("Méthodes")
B("Méthode retenue : résection large en monobloc du fémur distal, avec exérèse du trajet de "
  "biopsie et reconstruction par prothèse massive modulaire du genou (endoprothèse fémorale "
  "distale à charnière rotative, cimentée au polyméthylméthacrylate, PMMA).")
bullets([
    "Voie d'abord latérale du fémur distal ; exérèse en monobloc du trajet de biopsie (fenêtre "
    "cutanée et corticale).",
    "Résection en bloc selon la cartographie IRM : tumeur + condyle externe + marges osseuses "
    "et parties molles saines.",
    "Contrôle des marges : prélèvements médullaires proximaux et sur tranche → examen "
    "extemporané (anatomopathologie).",
    "Préparation du fémur restant et du tibia proximal (fraisage) ; mise en place de la "
    "prothèse massive modulaire cimentée ; réinsertion de l'appareil extenseur.",
    "NB : le curetage adjuvé (phénol / PMMA) est réservé aux grades 1 strictement intra-osseux "
    "sans rupture corticale — non applicable ici (rupture corticale au trajet de biopsie).",
    "Pas de chimiothérapie ni de radiothérapie : le chondrosarcome conventionnel est résistant "
    "(recommandations NCCN et ESMO-PaedCan-EURACAN ; la chirurgie est le seul traitement efficace).",
])
H2("Conduite de l'intervention (résection en monobloc + prothèse massive)")
bullets([
    "1. AG, décubitus dorsal, garrot à la cuisse ; antisepsie ; champage laissant visible le "
    "trajet de biopsie.",
    "2. Voie d'abord latérale du fémur distal ; exérèse en monobloc du trajet de biopsie "
    "(jamais disséqué isolément).",
    "3. Exposition du fémur distal ; décollement aux marges ; protection du nerf fibulaire commun.",
    "4. Résection large en bloc : ostéotomie fémorale sus-condylienne selon la cartographie "
    "IRM, emportant tumeur + condyle externe + trajet de biopsie en un seul fragment.",
    "5. Contrôle des marges : prélèvements médullaires → examen extemporané.",
    "6. Préparation du fémur restant : fraisage du canal médullaire ; préparation du tibia "
    "proximal (cupule).",
    "7. Mise en place de la prothèse massive modulaire (charnière rotative), cimentée au PMMA ; "
    "essais puis implant définitif.",
    "8. Réinsertion / stabilisation de l'appareil extenseur ; contrôle fluoroscopique de l'axe "
    "et de la stabilité.",
    "9. Hémostase, drainage, fermeture plan par plan.",
    "10. Pièce de résection en anatomopathologie : marges définitives et gradation ; compte "
    "rendu opératoire (opérateur, aides, instrumentiste, inventaire).",
    "11. Suites : antalgie, prophylaxie antithrombotique, rééducation précoce, appui protégé "
    "puis complet selon contrôle radiologique ; surveillance prolongée ≥ 10 ans.",
])
H2("Alternatives per-opératoires")
bullets([
    "Adaptation du niveau de résection selon l'examen extemporané ; si marge médullaire "
    "insuffisante → résection fémorale complémentaire.",
    "Choix de la contrainte prothétique : charnière rotative selon l'état ligamentaire ; "
    "allogreffe composite ou arthrodèse selon les situations.",
    "Effraction articulaire per-opératoire : lavage, traitement du cartilage, décision "
    "d'arthroplastie différée.",
])
NOTE("La résection large en monobloc avec reconstruction prothétique s'appuie sur la "
     "cartographie IRM pré-opératoire et la topographie exacte de la rupture corticale ; la "
     "décision per-opératoire revient au chirurgien en charge.")

# ------------------------------------------------------------
H1("Suites opératoires et surveillance")
bullets([
    "Immobilisation courte selon protocole du service ; rééducation précoce du genou ; appui "
    "protégé puis complet selon contrôle radiologique.",
    "Contrôle radiographique post-opératoire immédiat (ciment, axe, interligne).",
    "Anatomopathologie de la pièce : confirmation du grade 1, marges du trajet de biopsie.",
    "Surveillance : clinique + radiographie locale tous les 3 mois la première année, puis tous "
    "les 6 mois, puis annuelle ; IRM locale devant toute douleur ou suspicion de récidive ; TDM "
    "thoracique selon le protocole du centre ; durée ≥ 10 ans (récidives tardives possibles).",
    "Risques à connaître : récidive locale ≈ 12–20 % selon la marge ; dédifférenciation de 5–10 % "
    "des récidives de grade 1 (re-biopsie systématique de toute récidive) ; fracture, "
    "instabilité, raideur, infection du site.",
])

# ------------------------------------------------------------
H1("Anatomie utile pour l'oral")
H2("Condyle fémoral externe et abords")
bullets([
    "Épiphyse distale du fémur : condyle externe (latéral) et condyle interne séparés par la "
    "notch intercondylienne ; face articulaire couverte de cartilage hyalin ; l'os sous-chondral "
    "est la limite naturelle vers l'interligne.",
    "Structures latérales, de superficie en profondeur : tractus ilio-tibial, vastus lateralis, "
    "septum intermusculaire latéral, ligament collatéral latéral (s'insère sur l'épicondyle "
    "latéral), tendon poplité, nerf fibulaire commun contournant le col de la fibula — à "
    "protéger lors de l'abord latéral.",
    "Vascularisation : artère fémorale → artère poplitée → artères géniculées supérieure et "
    "inférieure latérales (chemin de l'abord latéral) ; métaphyse vascularisée par les "
    "artères nourricières et la circulation périostée.",
    "Nerf fibulaire commun : à repérer et protéger lors de l'abord latéral ; insertion du LCL "
    "et appareil extenseur : éléments de reconstruction autour de la prothèse.",
])
H2("Cartilage et tumeurs cartilagineuses")
bullets([
    "Le cartilage hyalin est pauvre en cellules et riche en matrice : d'où l'hyposignal T1 / "
    "hypersignal T2-DP et le sampling error histologique.",
    "Grading O'Neal & Ackerman sur la cellularité, les atypies et les mitoses ; la binucléation "
    "des chondrocytes est le signe d'appel.",
    "PMMA : ciment de fixation de la prothèse massive ; polymérisation exothermique, radiopaque, "
    "rigide : stabilité mécanique immédiate et surveillance radiologique facilitée.",
])

# ------------------------------------------------------------
H1("Questions probables d'un examinateur")
table([
    ["Question", "Réponse courte"],
    ["Quel est le diagnostic final ?", "Chondrosarcome conventionnel bien différencié de bas "
     "grade (grade 1 — O'Neal & Ackerman / OMS 2020) du condyle fémoral externe droit"],
    ["Pourquoi pas de chimiothérapie ?", "Le chondrosarcome conventionnel est résistant ; la "
     "chirurgie est le seul traitement efficace (sauf formes dédifférenciées et mésenchymateuses)"],
    ["Pourquoi exciser le trajet de biopsie ?", "Il est implanté par les cellules tumorales ; "
     "l'IRM montre même une rupture corticale à ce niveau — il doit partir en monobloc"],
    ["Pourquoi une résection large plutôt qu'un curetage ?", "Rupture corticale externe au "
     "trajet de biopsie (IRM 24/09/2026) : contamination tumorale → résection en monobloc avec "
     "marges saines ; reconstruction par prothèse massive modulaire du genou"],
    ["Quel est le facteur pronostique principal ?", "Le grade histologique, puis la qualité de "
     "la marge chirurgicale (R0 vs R1)"],
    ["Que faire devant une récidive ?", "Re-biopsie systématique (risque de dédifférenciation "
     "5–10 %) ; le plus souvent résection large"],
    ["Quel bilan manque-t-il avant le bloc ?", "Groupe sanguin + RAI, bilan de coagulation "
     "(TQ, TP, TCK, INR), mammographie confirmée dans le dossier"],
    ["Quelle surveillance après l'intervention ?", "Clinique + radio tous les 3 mois la 1re "
     "année, puis 6 mois puis annuelle ; IRM locale si doute ; ≥ 10 ans"],
], [6.2 * cm, 10.4 * cm])

# ------------------------------------------------------------
H1("Points à vérifier dans le dossier")
bullets([
    "Orthographe du nom : « AMMOUR Farida » (anapath, RCP, NFS) contre « AMOUR Farida » "
    "(imagerie, laboratoire) : à harmoniser.",
    "Âge : 43 ans sur les documents d'avril–septembre 2026, 44 ans depuis (naissance 07/11/1982) : "
    "cohérent, à unifier sur les documents finaux.",
    "Groupe sanguin avec RAI : non retrouvé dans le dossier transmis : à compléter avant le bloc.",
    "Bilan de coagulation (TQ, TP, TCK, INR) : non fourni : à compléter.",
    "Chambre, lit, mode d'entrée, dates d'entrée et de sortie : à compléter (fiche DOSSIER "
    "MEDICAL EHU).",
    "IRM initiale du 21/04/2026 : hypothèse diagnostique « chondrosarcome à cellules claires / "
    "chondroblastome » corrigée par l'histologie ; à garder comme donnée d'évolution.",
    "Mammographie : demandée par la RCP et cytologie réalisée ; le compte rendu de mammographie "
    "proprement dit n'est pas dans le dossier transmis.",
    "Testing musculaire chiffré et amplitudes du genou : non documentés : à établir comme "
    "référence pré-opératoire.",
    "Numéro de téléphone des formulaires : non reproduit volontairement.",
])

# ------------------------------------------------------------
H1("Sources")
B("Pages effectivement consultées dans le dossier :")
bullets([
    "Compte rendu histo-pathologique n° 1261.6B du 27/06/2026 (biopsie osseuse) et n° 0863.9C du "
    "16/09/2026 (cytologie mammaire) — Dr Kadri Amine.",
    "Fiche patiente RCP Onco-Sarcome du 07/09/2026 — Centre Hospitalo-Universitaire Oran.",
    "Radiographie du genou droit du 20/04/2026 — Cabinet de traumatologie Dr Youcef Samir.",
    "IRM du genou droit du 21/04/2026 (Dr Merabet) et IRM genou + fémur du 24/09/2026 "
    "(Dr Mekdour) — CMS SOPREC.",
    "TDM thoraco-abdomino-pelviennes des 22/04/2026 et 10/09/2026 — CMS SOPREC.",
    "NFS du 04/11/2026 (laboratoire Frères Khelif, Chorfa), ECBU du 05/11/2026 (Dr Fellague "
    "Chebra), biochimie du 10/09/2026 (CMS SOPREC), sérologies virales (EPH Frères Khelif).",
    "Écho-doppler vasculaire des membres inférieurs du 04/11/2026 (Dr Dekkiche).",
    "Ordonnance EHU et proposition d'hospitalisation photographiées.",
])
B("Références utilisées pour la conduite à tenir :")
bullets([
    "OMS — Classification of Tumours of Bone, 5e édition, 2020 (ACT / chondrosarcome grade 1).",
    "NCCN Guidelines — Bone Cancer : Chondrosarcoma (version 2024).",
    "ESMO-PaedCan-EURACAN — Bone Sarcomas Clinical Practice Guidelines.",
    "Weinschenk RC, Wang WL, Lewis VO. Chondrosarcoma. J Am Acad Orthop Surg 2021;29(13):553-562.",
    "Andreou D et al. Survival and prognostic factors in conventional G1 chondrosarcoma. World J "
    "Surg Oncol 2019;17:167.",
    "Ucla E, Tomeno B, Forest M. Facteurs pronostiques des chondrosarcomes (180 cas). Rev Chir "
    "Orthop 1991;77:301-11.",
])
NOTE("Les temps opératoires détaillés (résection en monobloc, fraisage, prothèse massive "
     "modulaire, cimentation PMMA) viennent des connaissances orthopédiques générales et des "
     "recommandations citées ; à confronter au protocole du service.")

# ---------- build (deux passes pour le bon nombre de pages) ----------
import io, copy
buf = io.BytesIO()
doc_t = SimpleDocTemplate(buf, pagesize=letter,
                          leftMargin=2.1 * cm, rightMargin=2.1 * cm,
                          topMargin=2.0 * cm, bottomMargin=2.4 * cm,
                          title="Fiche clinique")
doc_t.build([copy.deepcopy(f) for f in E])
import pymupdf
TOTAL[0] = len(pymupdf.open(stream=buf.getvalue(), filetype="pdf"))
doc.build(E, onFirstPage=footer, onLaterPages=footer)
print("OK ->", os.path.abspath(OUT), "| pages:", TOTAL[0])
