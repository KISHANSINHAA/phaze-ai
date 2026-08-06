import io
import html
import logging
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, KeepTogether, HRFlowable

from backend.models import AuditReport

logger = logging.getLogger(__name__)

def safe_p(text: str) -> str:
    if not text:
        return ""
    return html.escape(str(text))

def generate_pdf_report(report: AuditReport) -> bytes:
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=letter,
        rightMargin=36,
        leftMargin=36,
        topMargin=36,
        bottomMargin=36
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Heading1'],
        fontName='Helvetica-Bold',
        fontSize=20,
        leading=24,
        textColor=colors.HexColor('#1E1E2E')
    )

    subtitle_style = ParagraphStyle(
        'DocSubtitle',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=10,
        leading=14,
        textColor=colors.HexColor('#555555')
    )

    h2_style = ParagraphStyle(
        'SectionH2',
        parent=styles['Heading2'],
        fontName='Helvetica-Bold',
        fontSize=13,
        leading=17,
        textColor=colors.HexColor('#6C5CE7'),
        spaceBefore=10,
        spaceAfter=6
    )

    body_style = ParagraphStyle(
        'BodyDark',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=9.5,
        leading=13.5,
        textColor=colors.HexColor('#2D3436')
    )

    code_style = ParagraphStyle(
        'CodeStyle',
        parent=styles['Normal'],
        fontName='Courier',
        fontSize=7.5,
        leading=9.5,
        textColor=colors.HexColor('#D63031'),
        backColor=colors.HexColor('#F8F9FA'),
        borderColor=colors.HexColor('#DFE6E9'),
        borderWidth=0.5,
        borderPadding=5,
        spaceBefore=4,
        spaceAfter=4
    )

    story = []

    story.append(Paragraph(f"GEO Audit Report: {safe_p(report.business_name)}", title_style))
    story.append(Paragraph(f"<b>Target URL:</b> {safe_p(report.target_url)} | <b>Date:</b> {safe_p(report.timestamp)} | <b>Report ID:</b> #{safe_p(report.report_id)}", subtitle_style))
    story.append(Spacer(1, 8))
    story.append(HRFlowable(width="100%", thickness=1.5, color=colors.HexColor('#6C5CE7'), spaceAfter=12))

    grade_color = colors.HexColor('#00B894') if report.overall_score >= 80 else colors.HexColor('#FDCB6E') if report.overall_score >= 60 else colors.HexColor('#D63031')
    
    score_data = [
        [
            Paragraph(f"<font size=9 color='#636E72'>OVERALL GEO VISIBILITY SCORE</font><br/><font size=28 color='#1E1E2E'><b>{report.overall_score}</b></font><font size=14 color='#636E72'> / 100</font>", body_style),
            Paragraph(f"<font size=9 color='#636E72'>VISIBILITY GRADE</font><br/><font size=28 color='{grade_color.hexval()}'><b>{report.visibility_grade}</b></font>", body_style),
            Paragraph(f"<font size=9 color='#636E72'>INDUSTRY BENCHMARK</font><br/><font size=11 color='#2D3436'><b>{safe_p(report.industry)}</b></font><br/><font size=8.5 color='#636E72'>AI Engine Citation Confidence: {report.llm_benchmark.get('citation_confidence', 60)}%</font>", body_style)
        ]
    ]
    
    score_table = Table(score_data, colWidths=[2.3*inch, 2.0*inch, 3.0*inch])
    score_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), colors.HexColor('#F0F3F8')),
        ('BOX', (0,0), (-1,-1), 1, colors.HexColor('#DCDDE1')),
        ('INNERGRID', (0,0), (-1,-1), 0.5, colors.HexColor('#DCDDE1')),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('TOPPADDING', (0,0), (-1,-1), 8),
        ('BOTTOMPADDING', (0,0), (-1,-1), 8),
        ('LEFTPADDING', (0,0), (-1,-1), 10),
        ('RIGHTPADDING', (0,0), (-1,-1), 10),
    ]))
    story.append(score_table)
    story.append(Spacer(1, 12))

    story.append(Paragraph("1. GEO Audit Category Score Breakdown", h2_style))
    
    cat_headers = ["Check Category", "Score", "Weight", "Category Description"]
    cat_rows = [[Paragraph(f"<b>{h}</b>", body_style) for h in cat_headers]]
    
    for c in report.categories:
        cat_rows.append([
            Paragraph(f"<b>{safe_p(c.name)}</b>", body_style),
            Paragraph(f"<b>{c.score}</b> / {c.max_score}", body_style),
            Paragraph(f"{c.weight_percentage}%", body_style),
            Paragraph(safe_p(c.summary), body_style)
        ])

    cat_table = Table(cat_rows, colWidths=[2.2*inch, 1.0*inch, 0.8*inch, 3.3*inch])
    cat_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#6C5CE7')),
        ('TEXTCOLOR', (0,0), (-1,0), colors.white),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#DFE6E9')),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('TOPPADDING', (0,0), (-1,-1), 5),
        ('BOTTOMPADDING', (0,0), (-1,-1), 5),
    ]))
    story.append(cat_table)
    story.append(Spacer(1, 12))

    story.append(Paragraph("2. Technical Audit Evidence & Proof", h2_style))
    for ev in report.evidence:
        status_txt = colors.HexColor('#27AE60') if ev.status == 'PASS' else colors.HexColor('#F39C12') if ev.status == 'WARNING' else colors.HexColor('#E74C3C')

        ev_block = []
        ev_block.append(Paragraph(f"<b>{safe_p(ev.check_name)}</b> - <font color='{status_txt.hexval()}'><b>[{safe_p(ev.status)}]</b></font> ({ev.score_earned}/{ev.max_score} pts)", ParagraphStyle('EvH', parent=body_style, fontName='Helvetica-Bold', fontSize=10)))
        ev_block.append(Paragraph(f"<b>Page:</b> {safe_p(ev.affected_page)}", subtitle_style))
        ev_block.append(Paragraph(safe_p(ev.evidence_detail), body_style))
        if ev.exact_code_found:
            ev_block.append(Paragraph(f"<b>Evidence Found / Missing:</b><br/>{safe_p(ev.exact_code_found[:400])}", code_style))
        ev_block.append(Spacer(1, 6))
        story.append(KeepTogether(ev_block))

    story.append(Paragraph("3. Prioritized Fix Plan (Impact x Effort Matrix)", h2_style))
    for fix in report.prioritized_fixes:
        fix_block = []
        fix_block.append(Paragraph(f"<b>Priority #{fix.id}: {safe_p(fix.title)}</b> [Impact: {safe_p(fix.impact)} | Effort: {safe_p(fix.effort)}]", ParagraphStyle('FixH', parent=body_style, fontName='Helvetica-Bold', fontSize=10, textColor=colors.HexColor('#2D3436'))))
        fix_block.append(Paragraph(safe_p(fix.plain_explanation), body_style))
        if fix.jargon_explained:
            fix_block.append(Paragraph(f"<i>Inline Jargon Explained:</i> {safe_p(fix.jargon_explained)}", subtitle_style))
        if fix.copy_paste_fix:
            fix_block.append(Paragraph(f"<b>Ready-to-Paste Code Fix:</b>", body_style))
            fix_block.append(Paragraph(safe_p(fix.copy_paste_fix[:500]), code_style))
        fix_block.append(Spacer(1, 8))
        story.append(KeepTogether(fix_block))

    doc.build(story)
    buffer.seek(0)
    return buffer.getvalue()
