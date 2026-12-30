# -*- coding: utf-8 -*-
"""
Présentation clinique PPTX — Chondrosarcome du condyle fémoral externe droit.
Cas AMMOUR Farida — EHU Oran, Service de Chirurgie Orthopédique et Traumatologique.
IMAGES PATIENT = photographies originales du dossier (Rx, IRM, TDM, anapath).
IMAGES IA = uniquement illustrations pédagogiques de la TECHNIQUE opératoire.
Usage : python build_pptx.py
"""
import os
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(HERE, "assets", "pptx")
ORIG = os.path.join(HERE, "assets", "originals")
LOGO = os.path.join(HERE, "assets", "logo_ehu_tight.png")

# ------- couleurs -------
BLUE = RGBColor(0x1F, 0x4E, 0xA1)
DARK = RGBColor(0x0D, 0x2C, 0x5C)
LIGHT = RGBColor(0xE9, 0xF0, 0xFA)
GREY = RGBColor(0x55, 0x5B, 0x63)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
ACCENT = RGBColor(0xC0, 0x39, 0x2B)
GREEN = RGBColor(0x1E, 0x8A, 0x5F)
TAGBLUE = RGBColor(0x14, 0x6A, 0x2C)   # étiquette "image originale"
TAGIA = RGBColor(0x8A, 0x4B, 0x08)     # étiquette "illustration pédagogique (IA)"

SLIDE_W = Inches(13.333)
SLIDE_H = Inches(7.5)

prs = Presentation()
prs.slide_width = SLIDE_W
prs.slide_height = SLIDE_H
BLANK = prs.slide_layouts[6]

TOTAL = 29
_page = [0]

# ------- helpers -------

def add_slide():
    _page[0] += 1
    return prs.slides.add_slide(BLANK)

def rect(s, x, y, w, h, color, line=None):
    sh = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, x, y, w, h)
    sh.fill.solid()
    sh.fill.fore_color.rgb = color
    if line is None:
        sh.line.fill.background()
    else:
        sh.line.color.rgb = line
        sh.line.width = Pt(1)
    sh.shadow.inherit = False
    return sh

def txt(s, x, y, w, h, text, size=18, color=DARK, bold=False, align=PP_ALIGN.LEFT,
        font="Calibri", anchor=MSO_ANCHOR.TOP, line_spacing=1.0, space_after=4):
    tb = s.shapes.add_textbox(x, y, w, h)
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    lines = text.split("\n")
    for i, ln in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.line_spacing = line_spacing
        p.space_after = Pt(space_after)
        r = p.add_run()
        r.text = ln
        r.font.size = Pt(size)
        r.font.bold = bold
        r.font.color.rgb = color
        r.font.name = font
    return tb

def bullets(s, x, y, w, h, items, size=16, color=DARK, gap=6, bullet_color=None,
            line_spacing=1.05):
    tb = s.shapes.add_textbox(x, y, w, h)
    tf = tb.text_frame
    tf.word_wrap = True
    first = True
    for item in items:
        if isinstance(item, tuple):
            text, level = item
        else:
            text, level = item, 0
        p = tf.paragraphs[0] if first else tf.add_paragraph()
        first = False
        p.level = level
        p.space_after = Pt(gap)
        p.line_spacing = line_spacing
        marker = "▪  " if level == 0 else "–  "
        r0 = p.add_run()
        r0.text = marker
        r0.font.size = Pt(size)
        r0.font.color.rgb = bullet_color or BLUE
        r0.font.bold = True
        r0.font.name = "Calibri"
        if ":" in text and text.index(":") < 40:
            label, rest = text.split(":", 1)
            r1 = p.add_run(); r1.text = label + ":"
            r1.font.bold = True; r1.font.size = Pt(size); r1.font.color.rgb = DARK; r1.font.name = "Calibri"
            r2 = p.add_run(); r2.text = rest
            r2.font.size = Pt(size); r2.font.color.rgb = color; r2.font.name = "Calibri"
        else:
            r = p.add_run()
            r.text = text
            r.font.size = Pt(size)
            r.font.color.rgb = color
            r.font.name = "Calibri"
    return tb

def header(s, title, kicker=None):
    rect(s, 0, 0, SLIDE_W, Inches(0.16), BLUE)
    if kicker:
        txt(s, Inches(0.55), Inches(0.28), Inches(9), Inches(0.3), kicker.upper(),
            size=11, color=GREY, bold=True)
        txt(s, Inches(0.55), Inches(0.52), Inches(11.5), Inches(0.75), title,
            size=30, color=DARK, bold=True)
        rect(s, Inches(0.55), Inches(1.28), Inches(1.6), Pt(3.2), BLUE)
    else:
        txt(s, Inches(0.55), Inches(0.35), Inches(11.5), Inches(0.8), title,
            size=30, color=DARK, bold=True)
        rect(s, Inches(0.55), Inches(1.12), Inches(1.6), Pt(3.2), BLUE)
    if os.path.exists(LOGO):
        s.shapes.add_picture(LOGO, SLIDE_W - Inches(1.15), Inches(0.3), height=Inches(0.62))
    footer(s)

def footer(s):
    _f = _page[0]
    rect(s, 0, SLIDE_H - Inches(0.34), SLIDE_W, Inches(0.34), LIGHT)
    txt(s, Inches(0.55), SLIDE_H - Inches(0.33), Inches(7), Inches(0.3),
        "EHU Oran — Chirurgie Orthopédique et Traumatologique   |   Dossier : AMMOUR F.",
        size=10, color=GREY)
    txt(s, SLIDE_W - Inches(1.5), SLIDE_H - Inches(0.33), Inches(1), Inches(0.3),
        "%d / %d" % (_f, TOTAL), size=10, color=GREY, align=PP_ALIGN.RIGHT)

def img_fit(s, path, x, y, max_w, max_h, frame=True):
    im = Image.open(path)
    ratio = im.width / im.height
    w, h = max_w, max_w / ratio
    if h > max_h:
        h = max_h
        w = max_h * ratio
    px = x + (max_w - w) / 2
    py = y + (max_h - h) / 2
    pic = s.shapes.add_picture(path, px, py, width=Emu(int(w)), height=Emu(int(h)))
    if frame:
        pic.line.color.rgb = RGBColor(0xC9, 0xD4, 0xE5)
        pic.line.width = Pt(1.2)
    return pic

def tag(s, x, y, label, color):
    w = Inches(2.9) if len(label) > 24 else Inches(2.35)
    sh = rect(s, x, y, w, Inches(0.32), color)
    tf = sh.text_frame
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run(); r.text = label
    r.font.size = Pt(10.5); r.font.bold = True; r.font.color.rgb = WHITE

def card(s, x, y, w, h, title, body, title_color=BLUE, fill=LIGHT, body_size=14,
         title_size=15):
    rect(s, x, y, w, h, fill)
    txt(s, x + Inches(0.18), y + Inches(0.1), w - Inches(0.36), Inches(0.4), title,
        size=title_size, color=title_color, bold=True)
    txt(s, x + Inches(0.18), y + Inches(0.52), w - Inches(0.36), h - Inches(0.62),
        body, size=body_size, color=DARK, line_spacing=1.02, space_after=3)

def kpi(s, x, y, w, h, big, small, color=BLUE):
    rect(s, x, y, w, h, LIGHT)
    txt(s, x, y + Inches(0.14), w, Inches(0.6), big, size=28, color=color, bold=True,
        align=PP_ALIGN.CENTER)
    txt(s, x + Inches(0.1), y + Inches(0.75), w - Inches(0.2), h - Inches(0.85), small,
        size=12, color=GREY, align=PP_ALIGN.CENTER, line_spacing=0.95)

def table(s, x, y, w, rows, col_widths, header_fill=BLUE, size=13, row_h=0.38):
    n_rows = len(rows)
    n_cols = len(rows[0])
    gt = s.shapes.add_table(n_rows, n_cols, x, y, w, Inches(row_h * n_rows)).table
    for ci, cw in enumerate(col_widths):
        gt.columns[ci].width = cw
    for ri, row in enumerate(rows):
        for ci, val in enumerate(row):
            cell = gt.cell(ri, ci)
            cell.text = str(val)
            cell.margin_left = Inches(0.08); cell.margin_right = Inches(0.05)
            cell.margin_top = Inches(0.02); cell.margin_bottom = Inches(0.02)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            for p in cell.text_frame.paragraphs:
                p.alignment = PP_ALIGN.LEFT if ci == 0 else PP_ALIGN.CENTER
                for r in p.runs:
                    r.font.size = Pt(size)
                    r.font.name = "Calibri"
                    if ri == 0:
                        r.font.bold = True
                        r.font.color.rgb = WHITE
                    else:
                        r.font.color.rgb = DARK
            if ri == 0:
                cell.fill.solid(); cell.fill.fore_color.rgb = header_fill
            elif ri % 2 == 0:
                cell.fill.solid(); cell.fill.fore_color.rgb = LIGHT
            else:
                cell.fill.solid(); cell.fill.fore_color.rgb = WHITE
    return gt

def algo_box(s, x, y, w, h, text, fill=BLUE, tcolor=WHITE, size=13, bold=True):
    sh = rect(s, x, y, w, h, fill)
    tf = sh.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    p.line_spacing = 0.95
    r = p.add_run(); r.text = text
    r.font.size = Pt(size); r.font.bold = bold; r.font.color.rgb = tcolor
    return sh

def arrow_down(s, x, y, h=Inches(0.32)):
    sh = s.shapes.add_shape(MSO_SHAPE.DOWN_ARROW, x, y, Inches(0.5), h)
    sh.fill.solid(); sh.fill.fore_color.rgb = GREY
    sh.line.fill.background()
    sh.shadow.inherit = False

# ================================================================
# S1 — TITRE
# ================================================================
s = add_slide()
s.shapes.add_picture(os.path.join(ASSETS, "img_titre.jpg"), 0, 0, width=SLIDE_W, height=SLIDE_H)
rect(s, 0, Inches(3.1), SLIDE_W, Inches(4.4), RGBColor(0x0D, 0x2C, 0x5C))
if os.path.exists(LOGO):
    s.shapes.add_picture(LOGO, SLIDE_W / 2 - Inches(0.85), Inches(0.5), height=Inches(1.5))
txt(s, Inches(1), Inches(1.15), Inches(11.3), Inches(0.5),
    "RÉPUBLIQUE ALGÉRIENNE DÉMOCRATIQUE ET POPULAIRE",
    size=13, color=RGBColor(0xBE, 0xD0, 0xEE), align=PP_ALIGN.CENTER, bold=True)
txt(s, Inches(1), Inches(1.5), Inches(11.3), Inches(0.5),
    "MINISTÈRE DE LA SANTÉ — ÉTABLISSEMENT HOSPITALIER UNIVERSITAIRE D'ORAN",
    size=12, color=RGBColor(0xBE, 0xD0, 0xEE), align=PP_ALIGN.CENTER)
txt(s, Inches(0.8), Inches(2.15), Inches(11.7), Inches(0.9),
    "SERVICE DE CHIRURGIE ORTHOPÉDIQUE ET TRAUMATOLOGIQUE",
    size=17, color=WHITE, align=PP_ALIGN.CENTER, bold=True)
txt(s, Inches(0.8), Inches(2.55), Inches(11.7), Inches(0.5),
    "Observation clinique commentée", size=15, color=RGBColor(0x9F, 0xB8, 0xE0),
    align=PP_ALIGN.CENTER)
txt(s, Inches(0.6), Inches(3.45), Inches(12.1), Inches(1.5),
    "CHONDROSARCOME CONVENTIONNEL DE BAS GRADE\nDU CONDYLE FÉMORAL EXTERNE DROIT",
    size=34, color=WHITE, bold=True, align=PP_ALIGN.CENTER, line_spacing=1.05)
txt(s, Inches(0.8), Inches(5.15), Inches(11.7), Inches(0.6),
    "Du symptôme au traitement : imagerie du patient · anatomopathologie · conduite à tenir · technique opératoire",
    size=15, color=RGBColor(0xBE, 0xD0, 0xEE), align=PP_ALIGN.CENTER)
txt(s, Inches(0.8), Inches(6.35), Inches(11.7), Inches(0.8),
    "Patiente : Mme AMMOUR Farida, 44 ans        RCP Onco-Sarcome du 07/09/2026",
    size=14, color=WHITE, align=PP_ALIGN.CENTER)

# ================================================================
# S2 — PLAN
# ================================================================
s = add_slide()
header(s, "Plan de la présentation")
plan_l = [
    "1. Anamnèse et motif de consultation",
    "2. Histoire de la maladie (chronologie)",
    "3. Signes fonctionnels",
    "4. Examen clinique général et loco-régional",
    "5. Examens biologiques",
    "6. Imagerie du patient : Rx · IRM · TDM",
    "7. Anatomopathologie et grading",
    "8. Diagnostics différentiels",
]
plan_r = [
    "9. Synthèse multidisciplinaire (RCP)",
    "10. Conduite à tenir (algorithme)",
    "11. Biopsie : règles d'or",
    "12. Technique opératoire pas à pas",
    "13. Variante : résection large / prothèse",
    "14. Suites opératoires et surveillance",
    "15. Pronostic",
    "16. Points clés · Références",
]
rect(s, Inches(0.7), Inches(1.75), Inches(5.9), Inches(5.0), LIGHT)
bullets(s, Inches(1.0), Inches(2.0), Inches(5.4), Inches(4.6), plan_l, size=15, gap=10)
rect(s, Inches(6.85), Inches(1.75), Inches(5.9), Inches(5.0), LIGHT)
bullets(s, Inches(7.15), Inches(2.0), Inches(5.4), Inches(4.6), plan_r, size=15, gap=10)
txt(s, Inches(0.7), Inches(6.9), Inches(12), Inches(0.4),
    "Document établi d'après le dossier réel du patient — illustrations chirurgicales générées uniquement à visée pédagogique.",
    size=11, color=GREY)

# ================================================================
# S3 — ANAMNESE
# ================================================================
s = add_slide()
header(s, "Anamnèse et motif de consultation", "1 · Interrogatoire")
card(s, Inches(0.55), Inches(1.7), Inches(6.1), Inches(2.6),
     "Identité de la patiente",
     "• Mme AMMOUR Farida — 44 ans\n• Née le 07/11/1982 à Chlef\n• Originaire et résidant à Chlef\n• Orientée par : Dr SIATA (chirurgie orthopédique,\n   EHS UMC Oued Tlelat) / Pr BENFODDA",
     body_size=14.5)
card(s, Inches(6.95), Inches(1.7), Inches(5.85), Inches(2.6),
     "Antécédents",
     "• Antécédents personnels : RAS\n• Pas d'antécédent de tumeur osseuse connue\n• Pas d'antécédent familial de sarcome signalé\n• Habitudes : non documentées",
     body_size=14.5)
rect(s, Inches(0.55), Inches(4.55), Inches(12.25), Inches(2.3), LIGHT)
rect(s, Inches(0.55), Inches(4.55), Inches(0.14), Inches(2.3), ACCENT)
txt(s, Inches(0.95), Inches(4.72), Inches(11.6), Inches(0.4), "MOTIF DE CONSULTATION",
    size=15, color=ACCENT, bold=True)
txt(s, Inches(0.95), Inches(5.15), Inches(11.6), Inches(1.6),
    "« Douleurs du genou droit qui s'accentuent avec le temps depuis environ 5 ans » — bilan d'une lésion "
    "ostéolytique du condyle fémoral externe déjà objectivée à l'imagerie, avec confirmation histologique "
    "d'un chondrosarcome de bas grade : prise en charge thérapeutique.",
    size=16, color=DARK, line_spacing=1.15)

# ================================================================
# S4 — CHRONOLOGIE
# ================================================================
s = add_slide()
header(s, "Histoire de la maladie — chronologie", "2 · De la douleur au diagnostic")
events = [
    ("20/04/2026", "Radiographie standard", "Lésion ostéolytique du condyle externe du genou droit (cliché en charge).", BLUE),
    ("21/04/2026", "IRM genou droit", "Lésion épiphyso-métaphysaire condylienne fémorale externe 43 × 38 mm (haut. 45,5 mm) — évoque CSC à cellules claires / chondroblastome.", BLUE),
    ("22/04/2026", "TDM TAP", "Sans particularité — NB : nodules mammaires bilatéraux à explorer.", BLUE),
    ("22/06/2026", "Biopsie osseuse", "Anapath 27/06 : chondrosarcome conventionnel bien différencié de bas grade (grade 1).", ACCENT),
    ("07/09/2026", "RCP Onco-Sarcome", "Exploration des nodules mammaires + actualisation du bilan d'extension avant chirurgie.", BLUE),
    ("15–16/09/2026", "Cytologie mammaire", "Adénofibromes bilatéraux — absence de signe de malignité.", GREEN),
    ("24/09/2026", "IRM genou + fémur", "Rupture corticale externe au trajet de biopsie — absence de skip metastasis.", BLUE),
    ("04–05/11/2026", "Bilan pré-opératoire", "NFS, biochimie, sérologies, ECBU, écho-doppler : normaux / négatifs.", GREEN),
]
y = Inches(1.62)
for date, title, body, col in events:
    rect(s, Inches(1.62), y + Inches(0.12), Inches(11.1), Inches(0.6), LIGHT)
    rect(s, Inches(1.62), y + Inches(0.12), Inches(1.55), Inches(0.6), col)
    txt(s, Inches(1.62), y + Inches(0.2), Inches(1.55), Inches(0.45), date,
        size=12, color=WHITE, bold=True, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    txt(s, Inches(3.32), y + Inches(0.14), Inches(2.35), Inches(0.55), title,
        size=13.5, color=DARK, bold=True, anchor=MSO_ANCHOR.MIDDLE, line_spacing=0.9)
    txt(s, Inches(5.75), y + Inches(0.14), Inches(6.9), Inches(0.55), body,
        size=11.5, color=GREY, anchor=MSO_ANCHOR.MIDDLE, line_spacing=0.9)
    y += Inches(0.665)

# ================================================================
# S5 — SIGNES FONCTIONNELS
# ================================================================
s = add_slide()
header(s, "Signes fonctionnels", "3 · Ce que dit la patiente")
card(s, Inches(0.55), Inches(1.7), Inches(6.1), Inches(3.1),
     "Présentés",
     "• Douleurs du genou droit, progressives,\n   évoluant depuis ≈ 5 ans\n• Douleur s'accentuant avec le temps\n• Pas de traumatisme déclenchant rapporté",
     body_size=15)
card(s, Inches(6.95), Inches(1.7), Inches(5.85), Inches(3.1),
     "Absents (négatifs importants)",
     "• Pas de déformation du membre\n• Pas de troubles vasculo-nerveux\n• Pas de masse inflammatoire signalée\n• Pas de signes généraux (altération de\n   l'état général, fièvre, amaigrissement)",
     body_size=15)
rect(s, Inches(0.55), Inches(5.05), Inches(12.25), Inches(1.8), LIGHT)
rect(s, Inches(0.55), Inches(5.05), Inches(0.14), Inches(1.8), BLUE)
txt(s, Inches(0.95), Inches(5.2), Inches(11.6), Inches(0.4), "MESSAGE CLINIQUE",
    size=14, color=BLUE, bold=True)
txt(s, Inches(0.95), Inches(5.6), Inches(11.6), Inches(1.15),
    "Douleur mécanique progressive et prolongée d'un genou chez l'adulte = red flag : toujours demander une "
    "imagerie, même sans déformation ni masse ; une lésion lytique « silencieuse » peut se révéler être une tumeur cartilagineuse.",
    size=15, color=DARK, line_spacing=1.12)

# ================================================================
# S6 — EXAMEN CLINIQUE
# ================================================================
s = add_slide()
header(s, "Examen clinique — général et régional", "4 · Inspection · Palpation · Mobilité")
card(s, Inches(0.55), Inches(1.65), Inches(6.1), Inches(2.45),
     "Examen général",
     "• Patiente consciente, coopérante\n• Bon état général\n• Pas d'altération de l'état général\n• Pas de ganglion périphérique palpable\n   (documenté)",
     body_size=14)
card(s, Inches(6.95), Inches(1.65), Inches(5.85), Inches(2.45),
     "Examen du genou droit (zone d'appel)",
     "• Inspection : pas de déformation, peau\n   d'allure habituelle en regard\n• Pas de troubles vasculo-nerveux\n• Mobilité et palpation : non détaillées\n   dans les documents fournis",
     body_size=14)
rect(s, Inches(0.55), Inches(4.35), Inches(12.25), Inches(2.55), LIGHT)
rect(s, Inches(0.55), Inches(4.35), Inches(0.14), Inches(2.55), BLUE)
txt(s, Inches(0.95), Inches(4.5), Inches(11.6), Inches(0.4),
    "EXAMEN CLINIQUE TYPIQUE D'UNE TUMEUR DU GENOU — GRILLE COMPLÈTE", size=14, color=BLUE, bold=True)
bullets(s, Inches(0.95), Inches(4.95), Inches(5.9), Inches(1.9), [
    "Inspection : masse, rougeur, cicatrices de biopsie, attitudes vicieuses",
    "Palpation : masse douloureuse, température locale, pouls distaux",
    "Balance articulaire : flexion / extension, amplitudes",
], size=12.5, gap=5)
bullets(s, Inches(6.9), Inches(4.95), Inches(5.8), Inches(1.9), [
    "Stabilité : LCA, LCP, collatéraux (tests méniscaux)",
    "Status vasculo-nerveux : pouls, sensibilité, motricité",
    "Autres appareils : seins, abdomen, aires ganglionnaires",
], size=12.5, gap=5)

# ================================================================
# S7 — BIOLOGIE
# ================================================================
s = add_slide()
header(s, "Examens biologiques", "5 · Bilan pré-opératoire")
rows = [
    ["Paramètre", "Résultat", "Référence", "Interprétation"],
    ["Leucocytes (G.B.)", "6,61 ×10⁹/L", "4–10 ×10⁹/L", "Normal"],
    ["Hématies (G.R.)", "4,46 ×10¹²/L", "4,2–5,4 ×10¹²/L", "Normal"],
    ["Hémoglobine (Hb)", "12,5 g/dL", "12–16 g/dL", "Normal"],
    ["Hématocrite (Ht)", "42,9 %", "36–46 %", "Normal"],
    ["Plaquettes", "269 ×10⁹/L", "150–400 ×10⁹/L", "Normal"],
    ["Urée sanguine", "0,20 g/L", "0,10–0,50 g/L", "Normal"],
    ["Créatininémie", "5,43 mg/L", "5,1–9,5 mg/L", "Normal"],
    ["Sérologies VIH · VHB · VHC · Syphilis", "Négatives", "—", "Négatives"],
    ["ECBU", "Négatif", "—", "Stérile"],
]
table(s, Inches(0.75), Inches(1.7), Inches(11.9), rows,
      [Inches(3.6), Inches(2.4), Inches(2.6), Inches(3.3)], size=13, row_h=0.42)
txt(s, Inches(0.75), Inches(6.3), Inches(12), Inches(0.8),
    "Date : 04–05/11/2026 (NFS, sérologies, ECBU) · 10/09/2026 (biochimie) — Laboratoires Frères Khelif (Chorfa), CMS SOPREC, PolyClinique ZÉBOUDJA. "
    "Marqueurs tumoraux non dosés ; bilan de coagulation (TQ, TP, TCK, INR) à compléter avant le bloc.",
    size=12, color=GREY, line_spacing=1.05)

# ================================================================
# S8 — RADIO (IMAGE ORIGINALE DU PATIENT)
# ================================================================
s = add_slide()
header(s, "Imagerie — radiographie standard (patient)", "6 · Cliché du 20/04/2026 — genou droit EN CHARGE")
img_fit(s, os.path.join(ORIG, "orig_rx_genou_full.jpg"), Inches(0.45), Inches(1.62), Inches(4.35), Inches(4.75))
img_fit(s, os.path.join(ORIG, "orig_rx_genou_zoom.jpg"), Inches(5.0), Inches(1.62), Inches(3.3), Inches(4.75))
tag(s, Inches(0.45), Inches(1.62), "IMAGE ORIGINALE DU PATIENT", TAGBLUE)
tag(s, Inches(5.0), Inches(1.62), "ZOOM CONDYLE EXTERNE", TAGBLUE)
card(s, Inches(8.55), Inches(1.7), Inches(4.3), Inches(4.7),
     "Lecture du cliché",
     "• Lésion ostéolytique géographique du\n   condyle fémoral externe droit\n   (entourage au feutre sur le document)\n• Limites lisérées, matrix chondroïde\n• Corticale laminée, interligne respecté\n• Pas de calcification majeure visible\n• Cliché en charge : fonction conservée",
     body_size=13)
txt(s, Inches(0.45), Inches(6.5), Inches(12.4), Inches(0.5),
    "Source : Cabinet de Traumatologie Dr YOUCEF Samir — 20/04/2026 (DX062836).",
    size=11, color=GREY)

# ================================================================
# S9 — IRM T1 SAGITTAL (ORIGINAL)
# ================================================================
s = add_slide()
header(s, "IRM — séquence T1 sagittale (patient)", "7 · 21/04/2026 — mesure de la hauteur lésionnelle")
img_fit(s, os.path.join(ORIG, "orig_irm_t1_sag.jpg"), Inches(0.45), Inches(1.62), Inches(5.0), Inches(4.75))
tag(s, Inches(0.45), Inches(1.62), "IMAGE ORIGINALE DU PATIENT", TAGBLUE)
card(s, Inches(5.85), Inches(1.7), Inches(7.0), Inches(2.6),
     "Constatations",
     "• Lésion tissulaire épiphyso-métaphysaire du condyle\n   fémoral externe : hyposignal T1 homogène (image)\n• Distance mesurée 3 = 45,3 mm (hauteur lésionnelle)\n• Contours polylobés, limites nettes\n• Os sous-chondral en contact, interligne respecté",
     body_size=13.5)
card(s, Inches(5.85), Inches(4.5), Inches(7.0), Inches(1.85),
     "Interprétation",
     "Lésion centrale d'un os long de l'adulte en hyposignal T1 : matrix cartilagineuse à chercher — "
     "compléter par DP FS (œdème / calcifications) et injection de gadolinium.",
     body_size=13.5)

# ================================================================
# S10 — IRM AXIAL DP FS (ORIGINAL)
# ================================================================
s = add_slide()
header(s, "IRM — coupe axiale DP Fat Sat (patient)", "8 · 21/04/2026 — mesures 43,3 × 38,1 mm")
img_fit(s, os.path.join(ORIG, "orig_irm_axial_dpfs.jpg"), Inches(0.45), Inches(1.62), Inches(5.6), Inches(4.75))
tag(s, Inches(0.45), Inches(1.62), "IMAGE ORIGINALE DU PATIENT", TAGBLUE)
card(s, Inches(6.45), Inches(1.7), Inches(6.4), Inches(3.0),
     "Constatations",
     "• Lésion en hypersignal T2/DP Fat Sat — typique du\n   cartilage (matrix riche en eau)\n• Mesures : distance 1 = 43,3 mm, distance 2 = 38,1 mm\n• Lobulations internes, septas fins\n• Corticale latérale laminée mais continue\n• Pas d'œdème médullaire péri-lésionnel franc",
     body_size=13.5)
card(s, Inches(6.45), Inches(4.9), Inches(6.4), Inches(1.45),
     "Pourquoi DP Fat Sat ?",
     "Le cartilage est « brillant » en DP FS : séquence clé pour voir l'extension médullaire, les lobulations et les calcifications.",
     body_size=13.5)

# ================================================================
# S11 — IRM GADO (ORIGINAL)
# ================================================================
s = add_slide()
header(s, "IRM — injection de gadolinium (patient)", "9 · T1 FS GADO axial — rehaussement périphérique et central")
img_fit(s, os.path.join(ORIG, "orig_irm_gado_axial.jpg"), Inches(0.45), Inches(1.62), Inches(5.6), Inches(4.75))
tag(s, Inches(0.45), Inches(1.62), "IMAGE ORIGINALE DU PATIENT", TAGBLUE)
card(s, Inches(6.45), Inches(1.7), Inches(6.4), Inches(4.6),
     "Constatations",
     "• Prise de contraste périphérique (bande péri-lésionnelle)\n• Rehaussement central par endroits : septas\n   vascularisés / composante tissulaire\n• Fine bande en hyposignal T1 : rim de sclérose,\n   interrompue par endroits\n• Absence d'infiltration des parties molles juxta-\n   articulaires (sur cette coupe)\n• Critère d'agressivité : rehaussement nodulaire\n   interne — éloigne de l'enchondrome simple",
     body_size=13.5)

# ================================================================
# S12 — IRM CONTROLE 24/09 (ORIGINAL)
# ================================================================
s = add_slide()
header(s, "IRM de contrôle — 24/09/2026 (patient)", "10 · Genou + fémur droit : bilan local pré-opératoire")
img_fit(s, os.path.join(ORIG, "orig_irm_controle_2409.jpg"), Inches(0.45), Inches(1.62), Inches(5.6), Inches(4.75))
tag(s, Inches(0.45), Inches(1.62), "IMAGE ORIGINALE DU PATIENT", TAGBLUE)
card(s, Inches(6.45), Inches(1.7), Inches(6.4), Inches(3.3),
     "Évolution vs IRM initiale",
     "• Processus métaphyso-épiphysaire du condyle fémoral\n   externe : 47 × 48 × 39 mm, contours nets polylobés\n• Fin liséré de sclérose, signal normal du reste du fémur\n• Amincissement des corticales inférieure et latérale\n• RUPTURE CORTICALE EXTERNE au regard du trajet de\n   biopsie + petites lyses corticales inférieures",
     body_size=13)
card(s, Inches(6.45), Inches(5.2), Inches(6.4), Inches(1.15),
     "Message",
     "La rupture corticale au trajet de biopsie oblige à réséquer le trajet en monobloc avec la lésion.",
     body_size=13.5)

# ================================================================
# S13 — TDM TAP (ORIGINAL — COMPTE RENDU)
# ================================================================
s = add_slide()
header(s, "Bilan d'extension — TDM TAP (patient)", "11 · Compte rendu CMS SOPREC — 22/04/2026 puis 10/09/2026")
img_fit(s, os.path.join(ORIG, "orig_tdm_tap_rapport.jpg"), Inches(0.45), Inches(1.62), Inches(7.2), Inches(4.75))
tag(s, Inches(0.45), Inches(1.62), "COMPTE RENDU ORIGINAL", TAGBLUE)
card(s, Inches(8.0), Inches(1.7), Inches(4.85), Inches(4.7),
     "Conclusion du bilan",
     "• Pas de nodule pulmonaire suspect\n• Pas d'adénopathie médiastinale\n• Pas d'épanchement pleural\n• Foie, rate, pancréas, reins : normaux\n• Pas de lésion osseuse suspecte\n• NB : nodules mammaires bilatéraux\n   → cytologie : adénofibromes bénins\n\nBilan d'extension NÉGATIF :\ntumeur loco-régionale (stade local).",
     body_size=13)

# ================================================================
# S14 — ANAPATH (ORIGINAL — COMPTE RENDU)
# ================================================================
s = add_slide()
header(s, "Anatomopathologie (patient)", "12 · Biopsie 22/06/2026 — CR Dr KADRI Amine du 27/06/2026")
img_fit(s, os.path.join(ORIG, "..", "..", "..", "google_drive", "IMG20261230113621.jpg"), Inches(0.45), Inches(1.62), Inches(5.9), Inches(4.75))
tag(s, Inches(0.45), Inches(1.62), "COMPTE RENDU ORIGINAL", TAGBLUE)
card(s, Inches(6.7), Inches(1.7), Inches(6.15), Inches(3.1),
     "Données histologiques",
     "• Fragments cartilagineux bien différenciés en lobules\n• Chondrocytes en logettes, atypies nucléaires\n   modérées avec binucléation\n• Chromatine densifiée, vésiculeuse\n• ≈ 5 mitoses / 10 champs (×40)\n• Îlots isogéniques + résorption osseuse focale",
     body_size=13.5)
rect(s, Inches(6.7), Inches(5.0), Inches(6.15), Inches(1.35), LIGHT)
rect(s, Inches(6.7), Inches(5.0), Inches(0.14), Inches(1.35), ACCENT)
txt(s, Inches(7.05), Inches(5.12), Inches(5.7), Inches(1.15),
    "CONCLUSION : chondrosarcome conventionnel bien différencié de bas grade — grade 1 selon O'Neal & Ackerman / OMS 2020.",
    size=14, color=DARK, line_spacing=1.1)

# ================================================================
# S15 — GRADING
# ================================================================
s = add_slide()
header(s, "Grading O'Neal & Ackerman — OMS 2020", "13 · Pourquoi le grade change tout")
rows = [
    ["Grade", "Cellularité", "Atypies", "Mitoses", "Comportement", "Survie à 10 ans"],
    ["Grade 1 (ACT)", "Faible", "Modérées, binucléation", "Rares (≤ 2/10)", "Localement agressif, métastase exceptionnelle", "≈ 83–90 %"],
    ["Grade 2", "Modérée", "Nettes, hyperchromatiques", "Présentes", "Récidive locale, métastases possibles", "≈ 60–70 %"],
    ["Grade 3", "Forte", "Marquées, pléomorphes", "Nombreuses", "Métastases pulmonaires fréquentes", "< 30 %"],
]
table(s, Inches(0.6), Inches(1.75), Inches(12.15), rows,
      [Inches(2.0), Inches(1.7), Inches(2.4), Inches(1.9), Inches(3.1), Inches(1.65)], size=12.5, row_h=0.55)
rect(s, Inches(0.6), Inches(4.6), Inches(12.15), Inches(2.3), LIGHT)
rect(s, Inches(0.6), Inches(4.6), Inches(0.14), Inches(2.3), BLUE)
txt(s, Inches(0.98), Inches(4.75), Inches(11.5), Inches(0.4), "OMS 2020 — POINT CLÉ DE NOMENCLATURE",
    size=14, color=BLUE, bold=True)
txt(s, Inches(0.98), Inches(5.18), Inches(11.5), Inches(1.65),
    "Dans les os longs des membres, le « chondrosarcome grade 1 » est renommé tumeur cartilagineuse atypique (ACT) : "
    "tumeur intermédiaire, localement agressive, qui ne métastase pratiquement jamais — d'où un traitement moins "
    "agressif possible (curetage). Dans le pelvis et le rachis, il garde sa classification maligne → résection large obligatoire.",
    size=14.5, color=DARK, line_spacing=1.12)

# ================================================================
# S16 — DIAGNOSTICS DIFF
# ================================================================
s = add_slide()
header(s, "Diagnostics différentiels", "14 · Devant une lésion lytique du condyle fémoral")
rows = [
    ["Lésion", "Arguments pour", "Arguments contre (notre cas)"],
    ["Enchondrome", "Calcifications en anneaux, indolore", "Douleur progressive, taille 43–47 mm, atypies histologiques"],
    ["Chondroblastome", "Sujet jeune (< 25 ans), épiphyse, sclérose péri-lésionnelle", "Âge 44 ans, volume important, histologie cartilagineuse maligne"],
    ["CSC à cellules claires", "Épiphyse de l'adulte, lytique bien limité", "Histologie : cartilage hyalin et non cellules claires"],
    ["Tumeur à cellules géantes", "Épiphyse, sujet 20–40 ans, lytique pur", "Matrix chondroïde, gradation cartilagineuse"],
    ["Ostéosarcome / Ewing", "Jeune, douleur nocturne, masse, fièvre", "Âge, évolution lente, absence de parties molles (sauf trajet biopsie)"],
    ["Métastase osseuse", "Âge > 50 ans, lésions multiples", "Lésion unique, bilan d'extension négatif"],
]
table(s, Inches(0.6), Inches(1.75), Inches(12.15), rows,
      [Inches(2.5), Inches(4.4), Inches(5.25)], size=12.5, row_h=0.72)

# ================================================================
# S17 — RCP
# ================================================================
s = add_slide()
header(s, "Synthèse multidisciplinaire — RCP Onco-Sarcome", "15 · 07/09/2026 — Centre Hospitalo-Universitaire d'Oran")
card(s, Inches(0.55), Inches(1.7), Inches(6.1), Inches(2.5),
     "Participants",
     "• Pr BENFODDA / Dr SIATA — Chirurgie OTR\n• Dr AMOUCHAS · Pr MEJAHED · Pr BELAID\n• Dr GHAFFOUR · Dr LAKSARI\n• Oncologie médicale : Pr BOUSAHBA · Pr YAMOUNI\n• Pr RABAH · Dr LECHAR · Pr LAHMAR\n• Dr KALAIDJI · Dr AIT EHDADEN",
     body_size=13)
card(s, Inches(6.95), Inches(1.7), Inches(5.85), Inches(2.5),
     "Synthèse du dossier",
     "• Lésion ostéolytique du condyle externe droit\n• IRM : lésion épiphyso-métaphysaire soufflante,\n   laminant la corticale, sans franchissement\n• Anapath : CSC conventionnel bien différencié,\n   grade 1 (O'Neal & Ackerman / OMS 2020)",
     body_size=13)
rect(s, Inches(0.55), Inches(4.5), Inches(12.25), Inches(2.4), LIGHT)
rect(s, Inches(0.55), Inches(4.5), Inches(0.14), Inches(2.4), ACCENT)
txt(s, Inches(0.98), Inches(4.65), Inches(11.5), Inches(0.4), "PROPOSITION DE LA RCP",
    size=15, color=ACCENT, bold=True)
bullets(s, Inches(0.98), Inches(5.1), Inches(11.3), Inches(1.7), [
    "Demander une mammographie et une échographie mammaire avant l'indication chirurgicale (nodules mammaires) — réalisée : adénofibromes bénins",
    "Actualiser le bilan d'extension par TDM TAP — réalisée : sans lésion secondaire",
    "Indication chirurgicale retenue après complétion du bilan",
], size=14.5, gap=7)

# ================================================================
# S18 — ALGORITHME
# ================================================================
s = add_slide()
header(s, "Conduite à tenir — algorithme", "16 · Tumeur osseuse suspecte du genou")
algo_box(s, Inches(0.6), Inches(1.75), Inches(4.1), Inches(0.75), "Suspicion radiologique\nlésion lytique condylienne", fill=DARK, size=13)
arrow_down(s, Inches(2.4), Inches(2.6), Inches(0.3))
algo_box(s, Inches(0.6), Inches(3.0), Inches(4.1), Inches(0.75), "Bilan local : Rx + IRM\n± TDM du segment", fill=BLUE, size=13)
arrow_down(s, Inches(2.4), Inches(3.85), Inches(0.3))
algo_box(s, Inches(0.6), Inches(4.25), Inches(4.1), Inches(0.9), "Bilan d'extension\nTDM TAP + biologie\n± scintigraphie", fill=BLUE, size=13)
arrow_down(s, Inches(2.4), Inches(5.25), Inches(0.3))
algo_box(s, Inches(0.6), Inches(5.65), Inches(4.1), Inches(0.9), "Biopsie (trajet planifié)\n→ Anatomopathologie\n→ Grade O'Neal / OMS", fill=ACCENT, size=13)
algo_box(s, Inches(5.3), Inches(3.0), Inches(3.3), Inches(0.75), "Grade 1 / ACT\n(os long du membre)", fill=GREEN, size=13)
algo_box(s, Inches(9.2), Inches(3.0), Inches(3.55), Inches(0.75), "Grade 2–3\nou pelvis / rachis", fill=ACCENT, size=13)
sh = s.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Inches(4.75), Inches(3.1), Inches(0.5), Inches(0.55))
sh.fill.solid(); sh.fill.fore_color.rgb = GREY; sh.line.fill.background(); sh.shadow.inherit = False
algo_box(s, Inches(5.3), Inches(4.0), Inches(3.3), Inches(1.5),
         "Curetage extensif\n+ fenêtre large + fraisage\n+ adjuvant local (phénol,\ncryothérapie) + ciment/greffe", fill=LIGHT, tcolor=DARK, size=12.5, bold=False)
algo_box(s, Inches(9.2), Inches(4.0), Inches(3.55), Inches(1.5),
         "Résection large (marges saines)\n± reconstruction (prothèse,\ngreffe, arthrodèse)\n→ exérèse du trajet de biopsie", fill=LIGHT, tcolor=DARK, size=12.5, bold=False)
algo_box(s, Inches(5.3), Inches(5.75), Inches(7.45), Inches(0.8),
         "PAS de chimiothérapie ni radiothérapie pour le chondrosarcome conventionnel\n(résistance démontrée) — sauf formes dédifférenciées / mésenchymateuses",
         fill=DARK, size=12.5)
algo_box(s, Inches(5.3), Inches(1.75), Inches(7.45), Inches(0.75),
         "RCP Onco-Sarcome : validation pluridisciplinaire de la stratégie\n(confrontation imagerie ↔ histologie ↔ clinique)",
         fill=BLUE, size=12.5)
sh2 = s.shapes.add_shape(MSO_SHAPE.UP_ARROW, Inches(8.75), Inches(2.55), Inches(0.5), Inches(0.4))
sh2.fill.solid(); sh2.fill.fore_color.rgb = GREY; sh2.line.fill.background(); sh2.shadow.inherit = False

# ================================================================
# S19 — BIOPSIE : REGLES
# ================================================================
s = add_slide()
header(s, "La biopsie — règles d'or", "17 · Le geste qui conditionne tout le traitement")
card(s, Inches(0.55), Inches(1.7), Inches(6.1), Inches(4.6),
     "Principes techniques",
     "• Avant la biopsie : confronter clinique + imagerie\n• Incision longitudinale, dans l'axe du membre\n   (réutilisable pour la chirurgie définitive)\n• Trajet le plus court, à travers un seul compartiment\n• Fenêtre osseuse ovalaire, scellée au ciment\n• Échantillonnage multiple : zones solides,\n   pas que du cartilage mou\n• Matériel et champs dédiés (implantation tumorale)",
     body_size=14)
card(s, Inches(6.95), Inches(1.7), Inches(5.85), Inches(4.6),
     "Erreurs à ne pas commettre",
     "• Biopsie trans-patellaire ou à travers la rotule\n• Trajet postéro-latéral au milieu du nerf fibulaire\n   commun\n• Trajet qui ne sera pas dans le champ de résection\n• Biopsie d'un cap d'ostéochondrome (diagnostique\n   ET thérapeutique = exérèse)\n• Conclure « enchondrome » sans corrélér l'imagerie :\n   le cartilage est pauvre en cellules — sampling error",
     body_size=14)

# ================================================================
# S20 — TECHNIQUE 1 : ABORD
# ================================================================
s = add_slide()
header(s, "Technique opératoire — 1 · Abord et exposition", "18 · Curetage extensif du condyle fémoral externe")
img_fit(s, os.path.join(ASSETS, "ill_abord.jpg"), Inches(0.45), Inches(1.62), Inches(5.3), Inches(4.75))
tag(s, Inches(0.45), Inches(1.62), "ILLUSTRATION PÉDAGOGIQUE (IA)", TAGIA)
card(s, Inches(6.1), Inches(1.7), Inches(6.75), Inches(4.6),
     "Étapes de l'abord latéral",
     "• Anesthésie générale, garrot à la cuisse, décubitus dorsal\n• Incision latérale du distal fémur, dans l'axe (aussi utilisée\n   si conversion en résection)\n• Ouverture du tractus ilio-tibial en avant du septum\n   intermusculaire ; protection du nerf fibulaire commun\n• Détachement du vastus lateralis en sous-périosté\n• Repérage du trajet de biopsie : il sera excisé en monobloc\n   avec la fenêtre corticale\n• Fenêtre corticale large au niveau du condyle externe\n   (au-dessus de l'insertion du ligament collatéral latéral)",
     body_size=13)

# ================================================================
# S21 — TECHNIQUE 2 : CURETAGE
# ================================================================
s = add_slide()
header(s, "Technique opératoire — 2 · Curetage extensif", "19 · Exérèse de la tumeur cartilagineuse")
img_fit(s, os.path.join(ASSETS, "ill_curetage.jpg"), Inches(0.45), Inches(1.62), Inches(5.3), Inches(4.75))
tag(s, Inches(0.45), Inches(1.62), "ILLUSTRATION PÉDAGOGIQUE (IA)", TAGIA)
card(s, Inches(6.1), Inches(1.7), Inches(6.75), Inches(4.6),
     "Étapes de l'exérèse",
     "• Curetage macroscopique complet à la cuillère : toute\n   la tumeur cartilagineuse lobulée est retirée\n• Envoi des fragments pour histologie définitive\n• Fraisage à grande vitesse de toute la cavité :\n   décapage de l'endoste jusqu'à l'os sain saignant\n• Reprise de la corticale amincie : curetage soigneux,\n   pas de perforation\n• Irrigation abondante ; vérification visuelle de la cavité\n   (optique ± fluoroscopie)\n• Lavage : élimination des cellules tumorales résiduelles",
     body_size=13)

# ================================================================
# S22 — TECHNIQUE 3 : ADJUVANTS + PMMA
# ================================================================
s = add_slide()
header(s, "Technique opératoire — 3 · Adjuvants et cimentation", "20 · Réduire le risque de récidive locale")
img_fit(s, os.path.join(ASSETS, "ill_ciment.jpg"), Inches(0.45), Inches(1.62), Inches(5.3), Inches(4.75))
tag(s, Inches(0.45), Inches(1.62), "ILLUSTRATION PÉDAGOGIQUE (IA)", TAGIA)
card(s, Inches(6.1), Inches(1.7), Inches(6.75), Inches(4.6),
     "Adjuvants locaux + reconstruction",
     "• Adjuvant chimique : phénol 5 % sur les parois, puis\n   alcool, puis lavage au sérum (nécrose de surface)\n• Alternative/complément : cryothérapie liquide (azote),\n   hydrogène peroxydé\n• Cimentation au PMMA (polyméthylméthacrylate) :\n   remplit la cavité, exothermie cytotoxique locale,\n   contrôle radiologique immédiat de la récidive\n• Greffe osseuse (allogreffe) si besoin biologique :\n   chez le sujet jeune, à distance du cartilage de croissance\n• Fermeture sur drainage ; mobilisation précoce",
     body_size=13)

# ================================================================
# S23 — VARIANTE : RESECTION LARGE
# ================================================================
s = add_slide()
header(s, "Variante — résection large et reconstruction", "21 · Si le grade monte ou si la corticale est franchie")
img_fit(s, os.path.join(ASSETS, "ill_resection.jpg"), Inches(0.45), Inches(1.62), Inches(6.4), Inches(4.75))
tag(s, Inches(0.45), Inches(1.62), "ILLUSTRATION PÉDAGOGIQUE (IA)", TAGIA)
card(s, Inches(7.2), Inches(1.7), Inches(5.65), Inches(4.6),
     "Quand et comment ?",
     "• Grades 2–3, récidive, ou franchissement cortical\n   étendu avec masse des parties molles\n• Résection en bloc : segment distal du fémur + tumeur\n   + trajet de biopsie + parties molles sus-jacentes,\n   marges saines\n• Reconstruction : méga-prothèse modulaire du fémur\n   distal (image), allogreffe massive, ou arthrodèse\n• Réhabilitation : rééducation, appui progressif\n• Dans notre cas : rupture corticale localisée au trajet\n   de biopsie — la décision (curetage + exérèse du trajet\n   vs résegment) se prend sur l'imagerie définitive",
     body_size=13)

# ================================================================
# S24 — SUITES + SURVEILLANCE
# ================================================================
s = add_slide()
header(s, "Suites opératoires et surveillance", "22 · Après le bloc")
card(s, Inches(0.55), Inches(1.7), Inches(6.1), Inches(2.9),
     "Suites opératoires",
     "• Antalgie · prophylaxie antithrombotique\n• Rééducation précoce du genou\n• Contrôle radiologique post-op\n• Inventaire et comptes rendus : opérateur,\n   aides, instrumentiste\n• Définition de la marge par l'anapath\n   (pièce opératoire)",
     body_size=14)
card(s, Inches(6.95), Inches(1.7), Inches(5.85), Inches(2.9),
     "Surveillance",
     "• Clinique + radiographie locale : tous les 3 mois\n   la 1re année, puis 6 mois, puis annuelle\n• IRM locale pour toute douleur ou suspicion\n   de récidive\n• TDM thoracique : selon grade et protocole\n   du centre\n• Durée : ≥ 10 ans (récidives tardives possibles)",
     body_size=14)
rect(s, Inches(0.55), Inches(4.9), Inches(12.25), Inches(2.0), LIGHT)
rect(s, Inches(0.55), Inches(4.9), Inches(0.14), Inches(2.0), ACCENT)
txt(s, Inches(0.98), Inches(5.05), Inches(11.5), Inches(0.4), "RISQUES À CONNAÎTRE", size=14, color=ACCENT, bold=True)
bullets(s, Inches(0.98), Inches(5.45), Inches(11.3), Inches(1.4), [
    "Récidive locale : ≈ 12–20 % pour le grade 1 selon la marge — la marge marginale multiplie le risque",
    "Dédifférenciation : 5–10 % des récidives de grade 1 se transforment en grade supérieur → re-biopsie systématique de toute récidive",
    "Complications mécaniques : fracture, instabilité, raideur, infection du site",
], size=13.5, gap=6)

# ================================================================
# S25 — PRONOSTIC
# ================================================================
s = add_slide()
header(s, "Pronostic", "23 · Ce que dit la littérature")
kpi(s, Inches(0.7), Inches(1.85), Inches(2.85), Inches(1.75), "≈ 90 %", "Survie globale à 10 ans\n(grade 1 — séries modernes)", GREEN)
kpi(s, Inches(3.75), Inches(1.85), Inches(2.85), Inches(1.75), "≈ 5 %", "Risque de métastase\ndu grade 1 sur os long", GREEN)
kpi(s, Inches(6.8), Inches(1.85), Inches(2.85), Inches(1.75), "83–96 %", "Survie sans récidive locale\nà 5 ans selon la marge", BLUE)
kpi(s, Inches(9.85), Inches(1.85), Inches(2.85), Inches(1.75), "5–10 %", "Dédifférenciation\ndes récidives de grade 1", ACCENT)
rect(s, Inches(0.7), Inches(4.0), Inches(12.0), Inches(2.85), LIGHT)
rect(s, Inches(0.7), Inches(4.0), Inches(0.14), Inches(2.85), GREEN)
txt(s, Inches(1.08), Inches(4.18), Inches(11.3), Inches(0.4), "FACTEURS PRONOSTIQUES (littérature)", size=14, color=BLUE, bold=True)
bullets(s, Inches(1.08), Inches(4.6), Inches(11.2), Inches(2.1), [
    "Grade histologique : le facteur pronostique le plus puissant (O'Neal & Ackerman)",
    "Qualité de la marge chirurgicale : détermine la récidive locale (R0 vs R1, p < 0,05)",
    "Localisation : pelvis / rachis = pronostic plus sombre que les os longs des membres",
    "Taille > 8 cm, composante extra-osseuse, fracture pathologique : facteurs péjoratifs",
    "Notre cas : grade 1, membre inférieur (profil favorable), mais rupture corticale au trajet de biopsie → exigence de marges",
], size=13.5, gap=5)

# ================================================================
# S26 — POINTS CLES
# ================================================================
s = add_slide()
header(s, "Points clés à retenir", "24 · Enseignements")
pts = [
    "Douleur progressive prolongée du genou de l'adulte = demander l'imagerie, même sans masse.",
    "Toute lésion lytique condylienne suspecte → Rx + IRM, puis biopsie avec trajet planifié dans le champ de résection.",
    "Corrélation imagerie ↔ histologie obligatoire : un « enchondrome » histologique n'exclut pas le chondrosarcome.",
    "Grade 1 = ACT sur os long : tumeur localement agressive, quasi jamais métastatique — curetage extensif adjuvé possible.",
    "Le chondrosarcome conventionnel est résistant à la chimio- et à la radiothérapie : la chirurgie est le seul levier.",
    "Marge carcinologique = pronostic ; toute récidive doit être re-biopsiée (risque de dédifférenciation).",
]
y = Inches(1.8)
for i, item in enumerate(pts):
    title = item[0] if isinstance(item, tuple) else item
    col = BLUE if i % 2 == 0 else DARK
    rect(s, Inches(0.7), y, Inches(0.55), Inches(0.55), col)
    txt(s, Inches(0.7), y + Inches(0.03), Inches(0.55), Inches(0.45), str(i + 1),
        size=20, color=WHITE, bold=True, align=PP_ALIGN.CENTER)
    txt(s, Inches(1.5), y, Inches(11.2), Inches(0.8), title, size=15.5, color=DARK,
        anchor=MSO_ANCHOR.MIDDLE, line_spacing=1.0)
    y += Inches(0.82)

# ================================================================
# S27 — REFERENCES
# ================================================================
s = add_slide()
header(s, "Références", "25 · Bibliographie")
refs = [
    "OMS — Classification of Tumours of Bone (5e éd., 2020) : ACT / chondrosarcome grade 1.",
    "O'NEAL LW, ACKERMAN LV — Chondrosarcoma grading, Cancer 1952.",
    "NCCN Guidelines — Bone Cancer: Chondrosarcoma (v. 2024).",
    "ESMO-PaedCan-EURACAN / GPOH guidelines — Bone Sarcomas (Ann Oncol).",
    "Gelderblom AJ et al. — The clinical presentation and management of chondrosarcoma (UpToDate, 2026).",
    "Weinschenk RC, Wang WL, Lewis VO — Chondrosarcoma, J Am Acad Orthop Surg 2021;29(13):553-562.",
    "Andreou D et al. — Survival and prognostic factors in conventional G1 chondrosarcoma, World J Surg Oncol 2019;17:167.",
    "Ucla E et al. — Facteurs pronostiques des chondrosarcomes (180 cas), Rev Chir Orthop 1991;77:301-11.",
    "Dossier patient : CR anapath Dr KADRI (27/06 & 16/09/2026) · RCP Onco-Sarcome 07/09/2026 · imagerie CMS SOPREC · laboratoires Chlef.",
]
y = Inches(1.8)
for r in refs:
    txt(s, Inches(0.8), y, Inches(11.8), Inches(0.5), "•  " + r, size=14, color=DARK)
    y += Inches(0.52)

# ================================================================
# S28 — DOCUMENTS
# ================================================================
s = add_slide()
header(s, "Documents sources du dossier", "26 · Traçabilité")
card(s, Inches(0.55), Inches(1.7), Inches(6.1), Inches(2.7),
     "Anatomopathologie",
     "• CR histo-pathologique n° 1261.6B du 27/06/2026\n   (biopsie osseuse) — Dr KADRI Amine\n• CR n° 0863.9C du 16/09/2026 (cytologie mammaire)\n   → adénofibromes bilatéraux bénins",
     body_size=13.5)
card(s, Inches(6.95), Inches(1.7), Inches(5.85), Inches(2.7),
     "Imagerie",
     "• Rx genou droit 20/04/2026 (Dr YOUCEF Samir)\n• IRM 21/04/2026 (Dr MERABET) · 24/09/2026 (Dr MEKDOUR)\n• TDM TAP 22/04 & 10/09/2026 (CMS SOPREC)\n• Écho-doppler des MI 04/11/2026 (Dr DEKKICHE)",
     body_size=13.5)
card(s, Inches(0.55), Inches(4.65), Inches(6.1), Inches(2.2),
     "Biologie",
     "• NFS 04/11/2026 — Laboratoire Frères Khelif, Chorfa (Chlef)\n• ECBU 05/11/2026 — Dr FELLAGUE CHEBRA\n• Biochimie 10/09/2026 — CMS SOPREC",
     body_size=13.5)
card(s, Inches(6.95), Inches(4.65), Inches(5.85), Inches(2.2),
     "Réunions de concertation",
     "• RCP Onco-Sarcome CHU Oran — 07/09/2026\n   Pr BENFODDA / Dr SIATA + experts sarcomes\n• Fiche patiente RCP n° 1",
     body_size=13.5)

# ================================================================
# S29 — FIN
# ================================================================
s = add_slide()
rect(s, 0, 0, SLIDE_W, SLIDE_H, DARK)
rect(s, 0, Inches(3.0), SLIDE_W, Inches(4.5), RGBColor(0x0D, 0x2C, 0x5C))
if os.path.exists(LOGO):
    s.shapes.add_picture(LOGO, SLIDE_W / 2 - Inches(0.7), Inches(0.7), height=Inches(1.3))
txt(s, Inches(1), Inches(3.5), Inches(11.3), Inches(1.0), "MERCI DE VOTRE ATTENTION",
    size=38, color=WHITE, bold=True, align=PP_ALIGN.CENTER)
txt(s, Inches(1), Inches(4.7), Inches(11.3), Inches(0.6),
    "Service de Chirurgie Orthopédique et Traumatologique — EHU Oran",
    size=17, color=RGBColor(0xBE, 0xD0, 0xEE), align=PP_ALIGN.CENTER)
txt(s, Inches(1), Inches(5.35), Inches(11.3), Inches(0.6),
    "Dossier : AMMOUR Farida — Chondrosarcome grade 1 du condyle fémoral externe droit",
    size=14, color=RGBColor(0x9F, 0xB8, 0xE0), align=PP_ALIGN.CENTER)
txt(s, Inches(1), Inches(6.35), Inches(11.3), Inches(0.5),
    "Document médico-pédagogique établi à partir des documents originaux du dossier patient.",
    size=12, color=RGBColor(0x7E, 0x95, 0xBF), align=PP_ALIGN.CENTER)

out = os.path.join(HERE, "..", "PRESENTATION_CHONDROSARCOME_AMMOUR_FARIDA.pptx")
prs.save(out)
print("OK ->", os.path.abspath(out))
