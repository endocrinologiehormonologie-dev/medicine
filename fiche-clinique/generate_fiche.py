# -*- coding: utf-8 -*-
"""
Générateur de DOSSIER MEDICAL (EHU Oran — Chirurgie Orthopédique et Traumatologique).
Usage : python generate_fiche.py <patient.json> <sortie.pdf>
Structure reproduite d'après la fiche EHU d'Oran (18 pages).
"""
import json, sys, os

import arabic_reshaper
from bidi.algorithm import get_display

import cv2
import numpy as np

from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import simpleSplit
from reportlab.lib.colors import HexColor, white

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(HERE, "assets")
LOGO = os.path.join(ASSETS, "logo_ehu_tight.png")

# ---------- fonts ----------
pdfmetrics.registerFont(TTFont("DejaVu", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"))
pdfmetrics.registerFont(TTFont("DejaVu-Bold", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"))

W, H = A4  # 595 x 842
M = 45.0           # marge
CW = W - 2 * M     # largeur utile

BLUE = HexColor("#1F4EA1")
INK = HexColor("#111111")
GREY = HexColor("#777777")
RULE_GREY = HexColor("#9DB6DC")

def ar(text):
    return get_display(arabic_reshaper.reshape(text))

def crop_logo(src, dst):
    img = cv2.imread(src)
    g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    ys, xs = np.where(g < 240)
    y0, y1, x0, x1 = ys.min(), ys.max(), xs.min(), xs.max()
    pad = 6
    y0, x0 = max(0, y0 - pad), max(0, x0 - pad)
    y1, x1 = min(img.shape[0], y1 + pad), min(img.shape[1], x1 + pad)
    cv2.imwrite(dst, img[y0:y1, x0:x1])

# ---------- primitives ----------

def dots(c, x1, x2, y, size=10):
    if x2 - x1 <= 4:
        return
    n = int((x2 - x1) / (0.545 * size))
    if n <= 0:
        return
    c.setFont("Helvetica", size)
    c.setFillColor(GREY)
    c.drawString(x1, y, "." * n)
    c.setFillColor(INK)

def field(c, label, value, y, x1=M, x2=W - M, label_size=10, value_size=10,
          label_font="Helvetica-Bold", value_font="DejaVu", gap=4):
    """Étiquette bleue + pointillés + valeur en noir posée sur les pointillés.
    Retourne le y du bas de la ligne (pour enchaîner proprement)."""
    if label:
        c.setFont(label_font, label_size)
        c.setFillColor(BLUE)
        c.drawString(x1, y, label)
        lx = x1 + c.stringWidth(label, label_font, label_size) + gap
    else:
        lx = x1
    c.setFillColor(INK)
    pitch = label_size + 3
    if value:
        c.setFont(value_font, value_size)
        vw = c.stringWidth(value, value_font, value_size)
        if lx + vw > x2:  # valeur longue -> retour à la ligne
            lines = simpleSplit(value, value_font, value_size, x2 - lx)
            dots(c, lx, x2, y, label_size)
            c.setFillColor(white)
            c.rect(lx - 2, y - 2.2, min(vw, x2 - lx) + 4, value_size + 2.5, stroke=0, fill=1)
            c.setFillColor(INK)
            c.setFont(value_font, value_size)
            c.drawString(lx, y, lines[0])
            rest = " ".join(lines[1:])
            sub = value_size - 0.5
            yy = y - (value_size + 4)
            for ln in simpleSplit(rest, value_font, sub, x2 - x1 - 2):
                c.setFillColor(white)
                c.rect(x1 - 2, yy - 2.2, c.stringWidth(ln, value_font, sub) + 4, sub + 2, stroke=0, fill=1)
                c.setFillColor(INK)
                c.setFont(value_font, sub)
                c.drawString(x1, yy, ln)
                yy -= (sub + 3.4)
            return yy + (sub + 3.4) - pitch
        dots(c, lx, x2, y, label_size)
        c.setFillColor(white)
        c.rect(lx - 2, y - 2.2, vw + 4, value_size + 2.5, stroke=0, fill=1)
        c.setFillColor(INK)
        c.setFont(value_font, value_size)
        c.drawString(lx, y, value)
        return y - pitch
    dots(c, lx, x2, y, label_size)
    return y - pitch

def para(c, text, x, y, w, size=9.5, leading=13, font="DejaVu", color=INK):
    lines = []
    for chunk in text.split("\n"):
        if chunk.strip() == "":
            lines.append("")
        else:
            lines.extend(simpleSplit(chunk, font, size, w))
    c.setFont(font, size)
    c.setFillColor(color)
    yy = y
    for ln in lines:
        if ln:
            c.drawString(x, yy, ln)
        yy -= leading
    return yy

def rule(c, y, x1=M, x2=W - M, color=BLUE, width=0.8):
    c.setStrokeColor(color)
    c.setLineWidth(width)
    c.line(x1, y, x2, y)

def ruled_lines(c, y_from, y_to, step=24):
    c.setStrokeColor(RULE_GREY)
    c.setLineWidth(0.7)
    yy = y_from
    while yy > y_to:
        c.line(M, yy, W - M, yy)
        yy -= step

# ---------- en-têtes ----------

def big_header(c, d):
    c.setFillColor(BLUE)
    c.setFont("DejaVu", 13.5)
    c.drawCentredString(W / 2, 800, ar("الجمهورية الجزائرية الديمقراطية الشعبية"))
    c.setFont("Helvetica-Bold", 10)
    c.drawCentredString(W / 2, 785, "REPUBLIQUE ALGERIENNE DEMOCRATIQUE ET POPULAIRE")
    c.setFont("DejaVu", 12)
    c.drawCentredString(W / 2, 768, ar("وزارة الصحة و السكان و اصلاح المستشفيات"))
    c.setFont("Helvetica-Bold", 9.5)
    c.drawCentredString(W / 2, 753, "MINISTERE DE LA SANTE DE LA POPULATION ET DE LA REFORME HOSPITALIERE")
    rule(c, 744, M + 120, W - M - 120, BLUE, 1)
    if os.path.exists(LOGO):
        c.drawImage(LOGO, W / 2 - 37, 663, 74, 74, mask=None)
    c.setFont("DejaVu", 11.5)
    c.drawCentredString(W / 2, 646, ar("المؤسسة الإستشفائية الجامعية اوران"))
    c.setFont("Helvetica-Bold", 11)
    c.drawCentredString(W / 2, 630, "ETABLISSEMENT HOSPITALIER UNIVERSITAIRE D'ORAN")
    c.setFont("DejaVu", 11)
    c.drawCentredString(W / 2, 612, ar("قسم جراحة العظام"))
    c.setFont("Helvetica-Bold", 11)
    c.drawCentredString(W / 2, 596, "SERVICE DE CHIRURGIE ORTHOPEDIQUE")
    c.drawCentredString(W / 2, 582, "ET TRAUMATOLOGIQUE")
    c.setFont("Helvetica-Bold", 10)
    c.drawCentredString(W / 2, 560, "Service du Professeur")
    sp = d.get("dossier", {}).get("service_professeur", "")
    dots(c, W / 2 - 110, W / 2 + 110, 543, 10)
    if sp:
        c.setFillColor(white)
        c.rect(W / 2 - 108, 541, 216, 12, stroke=0, fill=1)
        c.setFillColor(INK)
        c.setFont("DejaVu", 9.5)
        c.drawCentredString(W / 2, 543, sp)

def slim_header(c, d, page_no, total):
    if os.path.exists(LOGO):
        c.drawImage(LOGO, M, 802, 26, 26, mask=None)
    c.setFillColor(BLUE)
    c.setFont("Helvetica-Bold", 9.5)
    c.drawString(M + 34, 816, "ETABLISSEMENT HOSPITALIER UNIVERSITAIRE D'ORAN")
    c.setFont("Helvetica", 8.5)
    c.drawString(M + 34, 805, "SERVICE DE CHIRURGIE ORTHOPEDIQUE ET TRAUMATOLOGIQUE")
    rule(c, 796)
    c.setFillColor(GREY)
    c.setFont("Helvetica", 7.5)
    nom = (d.get("identite", {}).get("nom", "") + " " + d.get("identite", {}).get("prenom", "")).strip()
    foot = "DOSSIER MEDICAL"
    if nom:
        foot += "  —  " + nom
    c.drawString(M, 20, foot)
    c.drawRightString(W - M, 20, "Page %d/%d" % (page_no, total))
    c.setFillColor(INK)

# ---------- sections utilitaires ----------

def titre(c, txt, y, size=13):
    c.setFillColor(BLUE)
    c.setFont("Helvetica-Bold", size)
    c.drawCentredString(W / 2, y, txt)
    rule(c, y - 7, W / 2 - 90, W / 2 + 90, BLUE, 0.9)
    c.setFillColor(INK)
    return y - 26

def checkbox_line(c, y, label, options, chosen=None):
    c.setFont("Helvetica-Bold", 10)
    c.setFillColor(BLUE)
    c.drawString(M, y, label)
    c.setFillColor(INK)
    x = M + c.stringWidth(label, "Helvetica-Bold", 10) + 10
    for opt in options:
        txt = opt + "  (    )   "
        c.setFont("DejaVu", 9.5)
        c.drawString(x, y, txt)
        if chosen and chosen.lower().startswith(opt[:4].lower()):
            px = x + c.stringWidth(opt + "  (", "DejaVu", 9.5)
            c.setFont("DejaVu-Bold", 10)
            c.setFillColor(BLUE)
            c.drawString(px + 1, y - 0.5, "X")
            c.setFillColor(INK)
        x += c.stringWidth(txt, "DejaVu", 9.5) + 4
    return y - 16

def sub(c, label, value, y, x1=M + 24, x2=W - M, value_size=9):
    return field(c, label, value, y, x1=x1, x2=x2, value_size=value_size)

# ---------- pages ----------

def page1(c, d):
    big_header(c, d)
    c.setFillColor(BLUE)
    c.setFont("Helvetica-Bold", 23)
    c.drawCentredString(W / 2, 505, "DOSSIER  MEDICAL")
    c.setFont("Helvetica-Bold", 13)
    c.drawString(W / 2 - 66, 478, "N°")
    bx = W / 2 - 40
    for i in range(7):
        c.rect(bx + i * 24, 474, 20, 20, stroke=1, fill=0)
    c.setFillColor(INK)

    idt = d["identite"]
    y = 438
    # NOM ......... NOM DE JEUNE FILLE .....
    y = field(c, "NOM :", idt["nom"], y, x2=M + 260)
    field(c, "NOM DE JEUNE FILLE :", idt["nom_de_jeunefille"], y + 13, x1=M + 270)
    y = field(c, "PRENOM :", idt["prenom"], y - 14)
    y = field(c, "SEXE :", idt["sexe"], y - 6)
    yb = y - 8
    field(c, "DATE DE NAISSANCE :", idt["date_de_naissance"], yb, x2=M + 320)
    field(c, "AGE :", idt["age"], yb, x1=M + 330)
    yb2 = yb - 22
    field(c, "LIT N° :", idt["lit"], yb2, x2=M + 300)
    field(c, "CHAMBRE N° :", idt["chambre"], yb2, x1=M + 310)
    yv = yb2 - 30

    c.setStrokeColor(BLUE); c.setLineWidth(1.1)
    c.rect(M, yv - 106, CW, 106, stroke=1, fill=0)
    c.setFont("Helvetica-Bold", 11); c.setFillColor(BLUE)
    c.drawString(M + 10, yv - 20, "DIAGNOSTIC :")
    c.setFillColor(INK)
    para(c, d["diagnostic"], M + 12, yv - 40, CW - 24, 10, 14)

    y2 = yv - 140
    field(c, "GROUPAGE SANGUIN :", idt["groupe_sanguin"], y2)
    c.showPage()

def page2(c, d):
    slim_header(c, d, 2, 18)
    y = titre(c, "ETAT CIVIL  —  ADMISSION", 766)
    idt = d["identite"]
    y = field(c, "NOM :", idt["nom"], y, x2=M + 240)
    field(c, "NOM DE JEUNE FILLE :", idt["nom_de_jeunefille"], y + 13, x1=M + 250)
    y = field(c, "PRENOM :", idt["prenom"], y - 14)
    y = field(c, "DATE ET LIEU DE NAISSANCE :", idt["date_et_lieu_de_naissance"], y - 6)
    y -= 12
    y = checkbox_line(c, y, "ETAT CIVIL :", ["Marie(e)", "Celibataire", "Divorce(e)", "Veuf(ve)"], idt["etat_civil"])
    y = field(c, "Nombre d'enfants :", idt["nombre_d_enfants"], y + 2, x2=M + 200)
    y = field(c, "PROFESSION :", idt["profession"], y + 2)
    y = field(c, "ADRESSE :", idt["adresse"], y + 2)
    yb = y + 2
    field(c, "TELEPHONE PERSONNEL :", idt["telephone_personnel"], yb, x2=M + 300)
    field(c, "TELEPHONE PROFESSIONNEL :", idt["telephone_professionnel"], yb, x1=M + 310)
    y = yb - 24
    y = field(c, "ORIENTE(E) PAR :", idt["oriente_par"], y, value_size=8.8)
    y -= 6
    y = checkbox_line(c, y, "MODE D'ENTREE :", ["Consultation", "Urgence", "Transfert"], idt["mode_d_entree"])
    yb = y + 6
    field(c, "DATE D'ENTREE :", idt["date_d_entree"], yb, x2=M + 280)
    field(c, "DATE DE SORTIE :", idt["date_de_sortie"], yb, x1=M + 290)
    y = yb - 36
    c.setStrokeColor(BLUE); c.setLineWidth(1)
    bh = 74
    c.rect(M, y - bh, CW, bh, stroke=1, fill=0)
    c.setFont("Helvetica-Bold", 10); c.setFillColor(BLUE)
    c.drawString(M + 8, y - 16, "DIAGNOSTIC :")
    c.setFillColor(INK)
    para(c, d["diagnostic"], M + 10, y - 34, CW - 20, 9.5, 12.5)
    y -= bh + 20
    checkbox_line(c, y, "STATUT :", ["Interne", "Resident", "Assistant"], None)
    c.showPage()

def page3(c, d):
    slim_header(c, d, 3, 18)
    y = titre(c, "MOTIF D'HOSPITALISATION", 766)
    bh = 112
    c.setStrokeColor(BLUE); c.rect(M, y - bh, CW, bh, stroke=1, fill=0)
    para(c, d["motif_d_hospitalisation"], M + 10, y - 18, CW - 20, 9.5, 13)
    y -= bh + 26

    y = field(c, "ANTECEDENTS :", "", y)
    y = sub(c, "PERSONNELS :", d["antecedents"]["personnels"], y - 4)
    y = sub(c, "MEDICAUX :", d["antecedents"]["medicaux"], y - 2)
    y = sub(c, "CHIRURGICAUX :", d["antecedents"]["chirurgicaux"], y - 2)
    y = sub(c, "OBSTETRICAUX :", d["antecedents"]["obstetricaux"], y - 2)
    y -= 14
    y = field(c, "HABITUDES :", "", y)
    yb = y - 4
    sub(c, "Tabac :", d["habitudes"]["tabac"], yb, x2=M + 250)
    sub(c, "Alcool :", d["habitudes"]["alcool"], yb, x1=M + 270)
    yb2 = yb - 20
    sub(c, "Toxicomanie :", d["habitudes"]["toxicomanie"], yb2, x2=M + 250)
    sub(c, "Autres :", d["habitudes"]["autres"], yb2, x1=M + 270)
    y = yb2 - 26
    field(c, "FAMILIAUX :", d["antecedents_familiaux"], y)
    c.showPage()

def page4(c, d):
    slim_header(c, d, 4, 18)
    y = titre(c, "SIGNES FONCTIONNELS", 766)
    bh = 190
    c.setStrokeColor(BLUE); c.rect(M, y - bh, CW, bh, stroke=1, fill=0)
    para(c, d["signes_fonctionnels"], M + 10, y - 18, CW - 20, 9.5, 13)
    y -= bh + 24
    y = field(c, "Histoire de la maladie / Date et Mecanismes :", "", y, value_size=9)
    c.setStrokeColor(RULE_GREY); c.setLineWidth(0.7)
    yy = para(c, d["histoire_de_la_maladie"], M + 6, y - 4, CW - 12, 9.2, 13.4)
    c.showPage()

def page5(c, d):
    slim_header(c, d, 5, 18)
    y = titre(c, "EXAMEN CLINIQUE", 766)
    ec = d["examen_clinique"]
    y = field(c, "Etat general :", ec["etat_general"], y, value_size=9.5)
    y -= 12
    y = field(c, "Examen de la Zone d'appel :", "", y)
    y = sub(c, "Inspection :", ec["zone_d_appel_inspection"], y - 4)
    y = sub(c, "Palpation :", ec["zone_d_appel_palpation"], y - 2)
    if ec.get("zone_d_appel_autre"):
        y = sub(c, "Autres :", ec["zone_d_appel_autre"], y - 2)
    ruled_lines(c, y - 14, 70, 26)
    c.showPage()

def page6(c, d):
    slim_header(c, d, 6, 18)
    y = titre(c, "EXAMEN CLINIQUE", 766)
    ec = d["examen_clinique"]
    y = field(c, "Examen Vasculaire :", ec["examen_vasculaire"], y, value_size=9)
    y -= 16
    y = field(c, "Examen Neurologique :", ec["examen_neurologique"], y, value_size=9)
    ruled_lines(c, y - 16, 70, 26)
    c.showPage()

def page7(c, d):
    slim_header(c, d, 7, 18)
    y = titre(c, "EXAMEN CLINIQUE", 766)
    ec = d["examen_clinique"]
    y = field(c, "Abdomen :", ec["abdomen"], y)
    y -= 14
    y = field(c, "Examen du reste de l'appareil locomoteur :", ec["reste_appareil_locomoteur"], y, value_size=9)
    y -= 16
    y = field(c, "Examen des autres appareils :", "", y)
    y = sub(c, "Examen Cardio-Vasculaire :", ec["examen_cardio_vasculaire"], y - 4)
    y = sub(c, "Examen Pleuro-Pulmonaire :", ec["examen_pleuro_pulmonaire"], y - 2)
    y = sub(c, "Seins :", ec.get("examen_autres_appareils", ""), y - 2)
    ruled_lines(c, y - 14, 70, 26)
    c.showPage()

def page8(c, d):
    slim_header(c, d, 8, 18)
    y = titre(c, "EXAMEN CLINIQUE", 766)
    ec = d["examen_clinique"]
    y = field(c, "Abdomen :", ec["abdomen"], y)
    y -= 16
    y = field(c, "Examen Lympho-Ganglionnaire :", ec["examen_lympho_ganglionnaire"], y)
    y -= 8
    y = field(c, "Examen Uro-Genital :", ec["examen_uro_genital"], y)
    y -= 8
    y = field(c, "Autres :", ec["autres"], y)
    ruled_lines(c, y - 16, 70, 26)
    c.showPage()

def page9(c, d):
    slim_header(c, d, 9, 18)
    y = titre(c, "RESUME CLINIQUE", 766)
    y = field(c, "Date :", d["resume_clinique"]["date"], y, x2=M + 220, value_size=9.5)
    y -= 6
    c.setStrokeColor(BLUE); c.setLineWidth(1)
    c.rect(M, 46, CW, y - 46, stroke=1, fill=0)
    para(c, d["resume_clinique"]["texte"], M + 10, y - 16, CW - 20, 8.8, 12.2)
    c.showPage()

def page10(c, d):
    slim_header(c, d, 10, 18)
    y = titre(c, "EXAMEN BIOLOGIQUE", 766)
    b = d["biologie"]
    y = field(c, "Date :", b["date"], y, value_size=8.6)
    y = field(c, "Organisme :", b["organisme"], y - 4, value_size=8.6)
    y = field(c, "Groupe sanguin rhesus :", b["groupe_sanguin_rhesus"], y - 6, x2=M + 280)
    y -= 16
    y = field(c, "NFS :", "", y)
    yb = y - 4
    field(c, "G.R. :", b["gr"], yb, x1=M + 24, x2=M + 130, value_size=9)
    field(c, "G.B. :", b["gb"], yb, x1=M + 150, x2=M + 265, value_size=9)
    field(c, "Hb :", b["hb"], yb, x1=M + 285, x2=M + 385, value_size=9)
    field(c, "Ht :", b["ht"], yb, x1=M + 405, x2=M + 480, value_size=9)
    yb2 = yb - 20
    field(c, "Plaquettes :", b["plaquettes"], yb2, x1=M + 24, x2=M + 220, value_size=9)
    y = field(c, "Remarque :", b.get("nfs_remorque", ""), yb2 - 20, x1=M + 24, value_size=7.8)
    y -= 14
    yb = y
    field(c, "TCK :", b["tck"], yb, x1=M + 24, x2=M + 130)
    field(c, "TQ :", b["tq"], yb, x1=M + 150, x2=M + 260)
    field(c, "TP :", b["tp"], yb, x1=M + 280, x2=M + 380)
    field(c, "INR :", b["inr"], yb, x1=M + 400)
    y = yb - 26
    yb = y
    field(c, "Glycemie :", b["glycemie"], yb, x1=M + 24, x2=M + 200)
    field(c, "Calcemie :", b["calcemie"], yb, x1=M + 220, x2=M + 400)
    yb2 = y - 22
    field(c, "Phosphoremie :", b["phosphoremie"], yb2, x1=M + 24, x2=M + 200)
    field(c, "Protidemie :", b["protidemie"], yb2, x1=M + 220, x2=M + 400)
    y = field(c, "Uree sg :", b["uree_sg"], yb2 - 24, x1=M + 24, x2=M + 320, value_size=8.6)
    y = field(c, "Creatinine sg :", b["creatinine_sg"], y - 4, x1=M + 24, x2=M + 340, value_size=8.6)
    yb = y - 6
    field(c, "Acide urique :", b["acide_urique"], yb, x1=M + 24, x2=M + 200)
    field(c, "Ph. Alcalines :", b["ph_alcalines"], yb, x1=M + 220, x2=M + 400)
    yb2 = yb - 22
    field(c, "Cholesterol :", b["cholesterol"], yb2, x1=M + 24, x2=M + 200)
    field(c, "Triglycerides :", b["triglycerides"], yb2, x1=M + 220, x2=M + 400)
    y = yb2 - 28
    y = field(c, "Ionogramme sg :", "", y)
    yb = y - 4
    sub(c, "- Sodium :", b["sodium"], yb, x2=M + 170)
    sub(c, "- Potassium :", b["potassium"], yb, x1=M + 200, x2=M + 360)
    sub(c, "- Chlore :", b["chlore"], yb, x1=M + 380)
    c.showPage()

def page11(c, d):
    slim_header(c, d, 11, 18)
    y = titre(c, "EXAMEN BIOLOGIQUE  (suite)", 766)
    b = d["biologie"]
    y = field(c, "Serologie :", "", y)
    yb = y - 4
    sub(c, "- VIH :", b["serologie_vih"], yb, x2=M + 200)
    sub(c, "- VHB :", b["serologie_vhb"], yb, x1=M + 220, value_size=8.6)
    yb2 = yb - 20
    sub(c, "- VHC :", b["serologie_vhc"], yb2, x2=M + 200)
    sub(c, "- Syphilis :", b["serologie_syphilis"], yb2, x1=M + 220)
    y = yb2 - 22
    y = para(c, b.get("serologie_note", ""), M + 24, y, CW - 30, 8.2, 11)
    y -= 16
    y = field(c, "Marqueurs tumoraux :", "", y)
    yb = y - 4
    sub(c, "- AFP :", b["afp"], yb, x2=M + 140)
    sub(c, "- CEA :", b["cea"], yb, x1=M + 170, x2=M + 300)
    sub(c, "- CA 19.9 :", b["ca_19_9"], yb, x1=M + 320, x2=M + 450)
    yb2 = yb - 20
    sub(c, "- NSE :", b["nse"], yb2, x2=M + 140)
    sub(c, "- CA 15.5 :", b["ca_15_5"], yb2, x1=M + 170, x2=M + 300)
    sub(c, "- CA 125 :", b["ca_125"], yb2, x1=M + 320, x2=M + 450)
    y = yb2 - 28
    y = field(c, "Serologie hydatique :", "", y)
    yb = y - 4
    sub(c, "- Hemaglutination :", b["serologie_hydatique_hemagglutination"], yb, x2=M + 230)
    sub(c, "- Immunofluorescence :", b["serologie_hydatique_immunofluorescence"], yb, x1=M + 250)
    y = field(c, "- ELISA :", b["serologie_hydatique_elisa"], yb - 20, x1=M + 24, x2=M + 230)
    y -= 14
    y = field(c, "ECB :", b["ecb"], y, value_size=8.6)
    c.showPage()

def page12(c, d):
    slim_header(c, d, 12, 18)
    y = titre(c, "RADIOGRAPHIES STANDARDS", 766)
    bh = 150
    c.setStrokeColor(BLUE); c.rect(M, y - bh, CW, bh, stroke=1, fill=0)
    para(c, d["radiographies_standards"], M + 10, y - 18, CW - 20, 9.5, 13)
    ruled_lines(c, y - bh - 24, 70, 26)
    c.showPage()

def page13(c, d):
    slim_header(c, d, 13, 18)
    y = titre(c, "EXAMEN RADIOLOGIQUE", 766)
    r = d["radiologie"]
    y = field(c, "Echographie :", r["echographie"], y, value_size=8.8)
    y -= 18
    y = field(c, "IRM / TDM :", r["irm_tdm"], y, value_size=8.6)
    y -= 16
    y = field(c, "Autres :", r["autres"], y, value_size=8.8)
    c.showPage()

def page14(c, d):
    slim_header(c, d, 14, 18)
    y = titre(c, "CONCLUSION RADIO-CLINIQUE", 766)
    c.setStrokeColor(BLUE); c.setLineWidth(1.1)
    c.rect(M, 56, CW, y - 56, stroke=1, fill=0)
    para(c, d["conclusion_radio_clinique"], M + 12, y - 20, CW - 24, 9.6, 13.5)
    c.showPage()

def page15(c, d):
    slim_header(c, d, 15, 18)
    y = titre(c, "SYNTHESE", 766)
    s = d["synthese"]
    y = field(c, "Diagnostic :", s["diagnostic"], y, value_size=9)
    y -= 20
    y = field(c, "Traitement :", s["traitement"], y, value_size=9)
    y -= 22
    y = field(c, "But :", s["but"], y)
    y -= 8
    y = field(c, "Methodes :", s["methodes"], y)
    ruled_lines(c, y - 16, 70, 26)
    c.showPage()

def page16(c, d):
    slim_header(c, d, 16, 18)
    y = titre(c, "METHODES", 766)
    ruled_lines(c, y - 20, 60, 26)
    c.showPage()

def page17(c, d):
    slim_header(c, d, 17, 18)
    y = titre(c, "METHODE", 766)
    ch = d["chirurgie"]
    y = field(c, "Indications :", ch["indications"], y, value_size=9)
    y -= 18
    y = field(c, "Conduite de l'intervention :", ch["conduite"], y)
    ruled_lines(c, y - 16, 70, 26)
    c.showPage()

def page18(c, d):
    slim_header(c, d, 18, 18)
    y = titre(c, "SUITES OPERATOIRES", 766)
    so = d["suites_operatoires"]
    yb = y
    field(c, "Operateur :", so["operateur"], yb, x2=M + 300)
    field(c, "Aides :", so["aides"], yb, x1=M + 320)
    y = field(c, "Instrumentiste :", so["instrumentiste"], yb - 24, x2=M + 300)
    y = field(c, "Diagnostic :", so["diagnostic"], y - 10, value_size=9)
    y = field(c, "Inventaire :", so["inventaire"], y - 8)
    ruled_lines(c, y - 16, 96, 26)
    field(c, "Date de l'intervention :", so["date"], 74, x2=M + 280)
    c.showPage()

# ---------- main ----------

def main():
    data_path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "patient_amour_farida.json")
    out_path = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, "DOSSIER_MEDICAL.pdf")
    with open(data_path, encoding="utf-8") as fh:
        d = json.load(fh)

    src = os.path.join(ASSETS, "logo_ehu.png")
    if os.path.exists(src) and not os.path.exists(LOGO):
        crop_logo(src, LOGO)

    c = canvas.Canvas(out_path, pagesize=A4)
    c.setTitle("DOSSIER MEDICAL")
    for fn in (page1, page2, page3, page4, page5, page6, page7, page8,
               page9, page10, page11, page12, page13, page14, page15,
               page16, page17, page18):
        fn(c, d)
    c.save()
    print("OK ->", out_path)

if __name__ == "__main__":
    main()
