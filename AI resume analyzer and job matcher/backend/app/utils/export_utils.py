import csv
import io
import json
from datetime import datetime
from typing import Dict, List, Any
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle


def generate_json_report(analysis_data: Dict[str, Any]) -> str:
    """Serialize full analysis dictionary to JSON string."""
    return json.dumps(analysis_data, indent=2, default=str)


def generate_csv_report(
    candidate_name: str,
    email: str,
    phone: str,
    job_title: str,
    company: str,
    match_score: float,
    ats_score: float,
    matching_skills: List[str],
    missing_skills: List[str]
) -> str:
    """Format matching scores and skills lists to tabular CSV string."""
    output = io.StringIO()
    writer = csv.writer(output)
    
    # Headers
    writer.writerow(["Metric", "Value"])
    writer.writerow(["Candidate Name", candidate_name or "N/A"])
    writer.writerow(["Email", email or "N/A"])
    writer.writerow(["Phone", phone or "N/A"])
    writer.writerow(["Target Job Title", job_title])
    writer.writerow(["Target Company", company])
    writer.writerow(["Match Score (%)", match_score])
    writer.writerow(["ATS Score (/100)", ats_score])
    writer.writerow(["Matching Skills Count", len(matching_skills)])
    writer.writerow(["Matching Skills", ", ".join(matching_skills)])
    writer.writerow(["Missing Skills Count", len(missing_skills)])
    writer.writerow(["Missing Skills", ", ".join(missing_skills)])
    
    return output.getvalue()


def generate_pdf_report(
    candidate_name: str,
    email: str,
    phone: str,
    job_title: str,
    company: str,
    match_score: float,
    ats_score: float,
    matching_skills: List[str],
    missing_skills: List[str],
    strengths: List[str],
    weaknesses: List[str],
    suggestions: List[str]
) -> bytes:
    """Build a styled, executive PDF report containing the resume feedback."""
    buffer = io.BytesIO()
    
    # Set page layout margins
    doc = SimpleDocTemplate(
        buffer,
        pagesize=letter,
        rightMargin=54,
        leftMargin=54,
        topMargin=54,
        bottomMargin=54
    )
    story = []
    styles = getSampleStyleSheet()
    
    # Elegant Color Palette
    primary_color = colors.HexColor("#6C5CE7")  # Deep Purple
    success_color = colors.HexColor("#2ECC71")  # Mint Green
    gray_bg = colors.HexColor("#F8F9FA")
    text_color = colors.HexColor("#2D3436")
    
    # Custom Document Styling
    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Heading1'],
        fontSize=20,
        leading=24,
        textColor=primary_color,
        spaceAfter=15
    )
    
    h2_style = ParagraphStyle(
        'DocH2',
        parent=styles['Heading2'],
        fontSize=12,
        leading=16,
        textColor=colors.HexColor("#2C3E50"),
        spaceBefore=14,
        spaceAfter=6,
        keepWithNext=True
    )
    
    body_style = ParagraphStyle(
        'DocBody',
        parent=styles['Normal'],
        fontSize=9,
        leading=13,
        textColor=text_color,
        spaceAfter=6
    )
    
    bullet_style = ParagraphStyle(
        'DocBullet',
        parent=styles['Normal'],
        fontSize=9,
        leading=13,
        textColor=text_color,
        leftIndent=15,
        firstLineIndent=-10,
        spaceAfter=4
    )
    
    # Header block
    story.append(Paragraph("AI Resume Analysis Report", title_style))
    story.append(Paragraph(f"<i>Generated on {datetime.now().strftime('%Y-%m-%d %H:%M')}</i>", body_style))
    story.append(Spacer(1, 12))
    
    # Candidate Metadata
    metadata_data = [
        [
            Paragraph(f"<b>Candidate:</b> {candidate_name or 'Not Parsed'}", body_style),
            Paragraph(f"<b>Job Title:</b> {job_title or 'Not Provided'}", body_style)
        ],
        [
            Paragraph(f"<b>Email:</b> {email or 'N/A'}", body_style),
            Paragraph(f"<b>Company:</b> {company or 'Not Provided'}", body_style)
        ],
        [
            Paragraph(f"<b>Phone:</b> {phone or 'N/A'}", body_style),
            Spacer(1, 1)
        ]
    ]
    meta_table = Table(metadata_data, colWidths=[250, 250])
    meta_table.setStyle(TableStyle([
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('TOPPADDING', (0, 0), (-1, -1), 2),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 2),
    ]))
    story.append(meta_table)
    story.append(Spacer(1, 15))
    
    # Score details
    scores_data = [
        [Paragraph("<b>Job Match Score</b>", body_style), Paragraph("<b>ATS Optimization Score</b>", body_style)],
        [
            Paragraph(f"<font size=16 color='{primary_color.hexval()}'><b>{match_score}%</b></font>", body_style),
            Paragraph(f"<font size=16 color='{success_color.hexval()}'><b>{ats_score}/100</b></font>", body_style)
        ]
    ]
    scores_table = Table(scores_data, colWidths=[250, 250])
    scores_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), gray_bg),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('TOPPADDING', (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 10),
        ('INNERGRID', (0, 0), (-1, -1), 1, colors.white),
        ('BOX', (0, 0), (-1, -1), 1, colors.HexColor("#E2E8F0")),
    ]))
    story.append(scores_table)
    story.append(Spacer(1, 15))
    
    # Skills alignment
    story.append(Paragraph("Skills Alignment Details", h2_style))
    story.append(Paragraph("<b>Matching Skills:</b> " + (", ".join(matching_skills) if matching_skills else "None detected."), body_style))
    story.append(Paragraph("<b>Missing Skills (Required Gaps):</b> " + (", ".join(missing_skills) if missing_skills else "None. Good alignment!"), body_style))
    story.append(Spacer(1, 10))
    
    # Strengths
    story.append(Paragraph("Resume Strengths", h2_style))
    for str_item in strengths:
        story.append(Paragraph(f"&bull; {str_item}", bullet_style))
    if not strengths:
        story.append(Paragraph("No notable strengths identified.", body_style))
    story.append(Spacer(1, 10))
    
    # Weaknesses
    story.append(Paragraph("Areas for Improvement (Weaknesses)", h2_style))
    for wk in weaknesses:
        story.append(Paragraph(f"&bull; {wk}", bullet_style))
    if not weaknesses:
        story.append(Paragraph("No significant resume issues found.", body_style))
    story.append(Spacer(1, 10))
    
    # Actions
    story.append(Paragraph("Actionable Recommendations Checklist", h2_style))
    for sug in suggestions:
        story.append(Paragraph(f"&bull; {sug}", bullet_style))
    if not suggestions:
        story.append(Paragraph("No corrections needed. Your resume is highly optimized for this job description.", body_style))
        
    doc.build(story)
    buffer.seek(0)
    return buffer.getvalue()
