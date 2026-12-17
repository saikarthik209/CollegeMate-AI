
import os
import re
from xml.sax.saxutils import escape

from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer
)


def add_page_number(canvas, doc):
    canvas.saveState()
    canvas.setFont("Helvetica", 9)
    canvas.drawRightString(
        550,
        25,
        f"Page {doc.page}"
    )
    canvas.restoreState()


def create_study_pdf(title, content, output_path):

    os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "CustomTitle",
        parent=styles["Title"],
        alignment=TA_CENTER,
        fontSize=18,
        spaceAfter=20
    )

    heading_style = ParagraphStyle(
        "CustomHeading",
        parent=styles["Heading2"],
        fontSize=13,
        spaceBefore=12,
        spaceAfter=8
    )

    body_style = ParagraphStyle(
        "CustomBody",
        parent=styles["BodyText"],
        fontSize=10,
        leading=15,
        spaceAfter=8
    )

    story = []

    safe_title = escape(str(title or "CollegeMate AI Study Notes"))
    story.append(Paragraph(safe_title, title_style))
    story.append(Spacer(1, 0.2 * inch))

    for line in str(content).split("\n"):

        line = line.strip()

        if not line:
            story.append(Spacer(1, 6))
            continue

        safe_line = escape(line)

        if line.startswith("#"):
            heading = line.lstrip("#").strip()
            story.append(
                Paragraph(escape(heading), heading_style)
            )

        elif re.match(r"^\d+[\.\)]\s", line):
            story.append(
                Paragraph(safe_line, body_style)
            )

        elif line.startswith(("- ", "* ", "• ")):
            bullet = safe_line[2:] if line[:2] != "• " else safe_line[2:]
            story.append(
                Paragraph("&#8226; " + bullet, body_style)
            )

        else:
            story.append(
                Paragraph(safe_line, body_style)
            )

    pdf = SimpleDocTemplate(
        output_path,
        pagesize=A4,
        rightMargin=50,
        leftMargin=50,
        topMargin=50,
        bottomMargin=50
    )

    pdf.build(
        story,
        onFirstPage=add_page_number,
        onLaterPages=add_page_number
    )

    return output_path
