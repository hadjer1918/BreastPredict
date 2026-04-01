"""
PDF Report Generator for OnchoScan AI
Uses ReportLab to produce a clinical-style PDF.
"""
import io
import json
from datetime import datetime
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    HRFlowable, KeepTogether
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_RIGHT


# Colors
DARK = colors.HexColor('#0b1221')
BLUE = colors.HexColor('#3b82f6')
RED  = colors.HexColor('#ef4444')
AMB  = colors.HexColor('#f59e0b')
GRN  = colors.HexColor('#10b981')
GRAY = colors.HexColor('#64748b')
LGRAY= colors.HexColor('#f1f5f9')


def risk_color(risk):
    return {'High': RED, 'Moderate': AMB, 'Low': GRN}.get(risk, GRAY)


def generate_pdf(patient: dict, scan: dict, result: dict) -> bytes:
    buf = io.BytesIO()
    doc = SimpleDocTemplate(
        buf, pagesize=A4,
        leftMargin=20*mm, rightMargin=20*mm,
        topMargin=20*mm, bottomMargin=20*mm
    )
    styles = getSampleStyleSheet()
    story = []

    # ── Header bar ───────────────────────────────────────────
    header_data = [[
        Paragraph('<font color="white"><b>OnchoScan AI</b> — Breast Cancer Detection Report</font>',
                  ParagraphStyle('hdr', fontSize=13, textColor=colors.white)),
        Paragraph(f'<font color="white">Generated: {datetime.now().strftime("%d %b %Y  %H:%M")}</font>',
                  ParagraphStyle('hdr2', fontSize=9, textColor=colors.white, alignment=TA_RIGHT))
    ]]
    header_table = Table(header_data, colWidths=[120*mm, 60*mm])
    header_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), DARK),
        ('TOPPADDING', (0,0), (-1,-1), 10),
        ('BOTTOMPADDING', (0,0), (-1,-1), 10),
        ('LEFTPADDING', (0,0), (0,-1), 12),
        ('RIGHTPADDING', (-1,0), (-1,-1), 12),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
    ]))
    story.append(header_table)
    story.append(Spacer(1, 8*mm))

    # ── Patient info ─────────────────────────────────────────
    def section_title(txt):
        return Paragraph(f'<b>{txt}</b>',
            ParagraphStyle('sec', fontSize=10, textColor=BLUE,
                           spaceBefore=4, spaceAfter=4))

    story.append(section_title('PATIENT INFORMATION'))
    story.append(HRFlowable(width='100%', thickness=0.5, color=BLUE))
    story.append(Spacer(1, 3*mm))

    pt_data = [
        ['Name', patient.get('name','—'), 'Age', str(patient.get('age','—'))],
        ['Gender', patient.get('gender','—'), 'Date of Birth', patient.get('dob','—')],
        ['Phone', patient.get('phone','—'), 'Email', patient.get('email','—')],
        ['Clinical Notes', patient.get('notes','None'), '', ''],
    ]
    pt_table = Table(pt_data, colWidths=[35*mm, 65*mm, 30*mm, 50*mm])
    pt_table.setStyle(TableStyle([
        ('FONTSIZE', (0,0), (-1,-1), 9),
        ('FONTNAME', (0,0), (0,-1), 'Helvetica-Bold'),
        ('FONTNAME', (2,0), (2,-2), 'Helvetica-Bold'),
        ('TEXTCOLOR', (0,0), (0,-1), GRAY),
        ('TEXTCOLOR', (2,0), (2,-2), GRAY),
        ('BACKGROUND', (0,0), (-1,-1), LGRAY),
        ('ROWBACKGROUNDS', (0,0), (-1,-1), [colors.white, LGRAY]),
        ('TOPPADDING', (0,0), (-1,-1), 5),
        ('BOTTOMPADDING', (0,0), (-1,-1), 5),
        ('LEFTPADDING', (0,0), (-1,-1), 8),
        ('SPAN', (1, 3), (3, 3)),
    ]))
    story.append(pt_table)
    story.append(Spacer(1, 6*mm))

    # ── AI Results summary ───────────────────────────────────
    story.append(section_title('AI ANALYSIS RESULTS'))
    story.append(HRFlowable(width='100%', thickness=0.5, color=BLUE))
    story.append(Spacer(1, 3*mm))

    risk = result.get('risk_level','—')
    rc = risk_color(risk)
    score = result.get('malignancy_score', 0)

    summary_data = [
        ['Malignancy Score', f"{score}%", 'Risk Level', risk],
        ['Estimated Stage', result.get('stage','—'), 'Detected Zones', str(result.get('zone_count','—'))],
        ['Largest Lesion', f"{result.get('largest_lesion_cm','—')} cm", 'BIRADS', ''],
        ['Scan File', scan.get('filename','—'), 'Analyzed At', result.get('analyzed_at','—')],
    ]
    s_table = Table(summary_data, colWidths=[35*mm, 65*mm, 30*mm, 50*mm])
    s_table.setStyle(TableStyle([
        ('FONTSIZE', (0,0), (-1,-1), 9),
        ('FONTNAME', (0,0), (0,-1), 'Helvetica-Bold'),
        ('FONTNAME', (2,0), (2,-2), 'Helvetica-Bold'),
        ('TEXTCOLOR', (0,0), (0,-1), GRAY),
        ('TEXTCOLOR', (2,0), (2,-2), GRAY),
        ('TEXTCOLOR', (1,0), (1,0), rc),
        ('FONTNAME', (1,0), (1,0), 'Helvetica-Bold'),
        ('TEXTCOLOR', (1,1), (1,1), BLUE),
        ('ROWBACKGROUNDS', (0,0), (-1,-1), [colors.white, LGRAY]),
        ('TOPPADDING', (0,0), (-1,-1), 5),
        ('BOTTOMPADDING', (0,0), (-1,-1), 5),
        ('LEFTPADDING', (0,0), (-1,-1), 8),
    ]))
    story.append(s_table)
    story.append(Spacer(1, 3*mm))

    # BIRADS row
    birads_para = Paragraph(
        f'<b>BIRADS Assessment:</b> {result.get("birads","—")}',
        ParagraphStyle('birads', fontSize=9, textColor=DARK,
                       backColor=LGRAY, borderPad=6,
                       leftIndent=8, spaceBefore=2, spaceAfter=2)
    )
    story.append(birads_para)
    story.append(Spacer(1, 6*mm))

    # ── Detected Zones ───────────────────────────────────────
    zones = result.get('zones', [])
    if isinstance(zones, str):
        try: zones = json.loads(zones)
        except: zones = []

    if zones:
        story.append(section_title('DETECTED ZONES'))
        story.append(HRFlowable(width='100%', thickness=0.5, color=BLUE))
        story.append(Spacer(1, 3*mm))

        zone_header = [['#', 'Zone Label', 'Type / Finding', 'Category', 'Confidence']]
        zone_rows = []
        for z in zones:
            cat_color = {'high': RED, 'suspicious': AMB, 'roi': BLUE, 'normal': GRN}.get(z.get('category',''), GRAY)
            zone_rows.append([
                str(z.get('id','')),
                z.get('label',''),
                Paragraph(z.get('type',''), ParagraphStyle('ztype', fontSize=8)),
                Paragraph(f'<font color="{z.get("color","#000")}"><b>{z.get("category","").upper()}</b></font>',
                          ParagraphStyle('zcat', fontSize=8)),
                f"{round(z.get('confidence',0)*100, 1)}%"
            ])

        zone_table = Table(zone_header + zone_rows,
                           colWidths=[10*mm, 35*mm, 70*mm, 25*mm, 20*mm])
        zone_table.setStyle(TableStyle([
            ('FONTSIZE', (0,0), (-1,-1), 8),
            ('BACKGROUND', (0,0), (-1,0), DARK),
            ('TEXTCOLOR', (0,0), (-1,0), colors.white),
            ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
            ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, LGRAY]),
            ('TOPPADDING', (0,0), (-1,-1), 5),
            ('BOTTOMPADDING', (0,0), (-1,-1), 5),
            ('LEFTPADDING', (0,0), (-1,-1), 6),
            ('ALIGN', (0,0), (0,-1), 'CENTER'),
            ('ALIGN', (4,0), (4,-1), 'CENTER'),
        ]))
        story.append(zone_table)
        story.append(Spacer(1, 6*mm))

    # ── Model confidence ─────────────────────────────────────
    story.append(section_title('MODEL CONFIDENCE SCORES'))
    story.append(HRFlowable(width='100%', thickness=0.5, color=BLUE))
    story.append(Spacer(1, 3*mm))

    conf_data = [
        ['Segmentation (U-Net)', f"{round(result.get('confidence_seg',0)*100,1)}%"],
        ['Classification (ResNet-50)', f"{round(result.get('confidence_cls',0)*100,1)}%"],
        ['Localization (YOLO)', f"{round(result.get('confidence_loc',0)*100,1)}%"],
    ]
    c_table = Table(conf_data, colWidths=[100*mm, 80*mm])
    c_table.setStyle(TableStyle([
        ('FONTSIZE', (0,0), (-1,-1), 9),
        ('ROWBACKGROUNDS', (0,0), (-1,-1), [colors.white, LGRAY]),
        ('FONTNAME', (1,0), (1,-1), 'Helvetica-Bold'),
        ('TEXTCOLOR', (1,0), (1,-1), BLUE),
        ('TOPPADDING', (0,0), (-1,-1), 5),
        ('BOTTOMPADDING', (0,0), (-1,-1), 5),
        ('LEFTPADDING', (0,0), (-1,-1), 8),
    ]))
    story.append(c_table)
    story.append(Spacer(1, 6*mm))

    # ── Recommendation ───────────────────────────────────────
    story.append(section_title('CLINICAL RECOMMENDATION'))
    story.append(HRFlowable(width='100%', thickness=0.5, color=BLUE))
    story.append(Spacer(1, 3*mm))
    rec_style = ParagraphStyle('rec', fontSize=9, leading=14,
                               leftIndent=8, borderPad=8,
                               backColor=LGRAY, textColor=DARK)
    story.append(Paragraph(result.get('recommendation','—'), rec_style))
    story.append(Spacer(1, 6*mm))

    # ── Doctor notes ─────────────────────────────────────────
    doctor_notes = result.get('doctor_notes','')
    if doctor_notes:
        story.append(section_title("DOCTOR'S NOTES"))
        story.append(HRFlowable(width='100%', thickness=0.5, color=BLUE))
        story.append(Spacer(1, 3*mm))
        story.append(Paragraph(doctor_notes,
            ParagraphStyle('dnotes', fontSize=9, leading=14, leftIndent=8)))
        story.append(Spacer(1, 6*mm))

    # ── Disclaimer ───────────────────────────────────────────
    story.append(Spacer(1, 4*mm))
    story.append(HRFlowable(width='100%', thickness=0.5, color=LGRAY))
    story.append(Spacer(1, 2*mm))
    disc = ('This report is generated by OnchoScan AI for investigational purposes only. '
            'It does not constitute a clinical diagnosis. All findings must be reviewed '
            'and confirmed by a licensed radiologist or oncologist. '
            'OnchoScan AI v3.2 · FDA 510(k) Pending.')
    story.append(Paragraph(disc,
        ParagraphStyle('disc', fontSize=7, textColor=GRAY, alignment=TA_CENTER)))

    doc.build(story)
    return buf.getvalue()