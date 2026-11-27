from io import BytesIO
from xml.sax.saxutils import escape
from reportlab.lib import colors
from reportlab.lib.enums import TA_RIGHT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable

# Page width inside the margins (A4 = 210mm, margins 18mm + 18mm, frame padding 6pt + 6pt)
CONTENT_WIDTH = 174 * mm - 12

NAME = ParagraphStyle('name', fontName='Helvetica-Bold', fontSize=20, leading=24)
TITLE = ParagraphStyle('title', fontName='Helvetica-Bold', fontSize=11, leading=14)
CONTACT = ParagraphStyle('contact', fontName='Helvetica', fontSize=9.5, leading=13)
HEADING = ParagraphStyle('heading', fontName='Helvetica-Bold', fontSize=11, leading=14, spaceBefore=10)
BOLD = ParagraphStyle('bold', fontName='Helvetica-Bold', fontSize=10, leading=13)
TEXT = ParagraphStyle('text', fontName='Helvetica', fontSize=10, leading=13)
DATE = ParagraphStyle('date', parent=TEXT, alignment=TA_RIGHT)
POINT = ParagraphStyle('point', parent=TEXT, leftIndent=14, bulletIndent=4)


def p(text, style):
    return Paragraph(escape(text), style)


def heading(story, text):
    story.append(Paragraph(text, HEADING))
    story.append(HRFlowable(width='100%', thickness=0.8, color=colors.black, spaceBefore=1, spaceAfter=4))


def point(story, text):
    story.append(Paragraph(escape(text), POINT, bulletText='•'))


def row(story, left, right):
    # left side (bold) and right side (date / result) on the same line
    table = Table(
        [[p(left, BOLD), p(right, DATE)]],
        colWidths=[CONTENT_WIDTH * 0.68, CONTENT_WIDTH * 0.32],
    )
    table.hAlign = 'LEFT'
    table.setStyle(TableStyle([
        ('LEFTPADDING', (0, 0), (-1, -1), 0),
        ('RIGHTPADDING', (0, 0), (-1, -1), 0),
        ('TOPPADDING', (0, 0), (-1, -1), 0),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 0),
    ]))
    story.append(table)


def make_cv_pdf(cv):
    buffer = BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        leftMargin=18 * mm,
        rightMargin=18 * mm,
        topMargin=15 * mm,
        bottomMargin=15 * mm,
        title=f"{cv['name']} - CV",
        author=cv['name'],
    )
    story = []

    # Header
    story.append(p(cv['name'].upper(), NAME))
    story.append(p(cv['designation'], TITLE))
    contact = ' | '.join([x for x in [cv['email'], cv['phone']] if x])
    story.append(p(contact, CONTACT))

    # Professional Summary
    if cv['summary']:
        heading(story, 'PROFESSIONAL SUMMARY')
        for line in cv['summary']:
            story.append(p(line, TEXT))

    # Technical Skills
    if cv['skills']:
        heading(story, 'TECHNICAL SKILLS')
        for skill in cv['skills']:
            story.append(Paragraph(f"<b>{escape(skill['level'])}:</b> {escape(skill['names'])}", POINT, bulletText='•'))

    # Professional Experience
    if cv['experiences']:
        heading(story, 'PROFESSIONAL EXPERIENCE')
        for exp in cv['experiences']:
            row(story, exp['position'], exp['duration'])
            story.append(p(exp['company'], TEXT))
            for line in exp['points']:
                point(story, line)
            story.append(Spacer(1, 4))

    # Education
    if cv['educations']:
        heading(story, 'EDUCATION')
        for edu in cv['educations']:
            row(story, edu['degree'], edu['year'])
            story.append(p(edu['institute'], TEXT))
            if edu['result']:
                story.append(p('Result: ' + edu['result'], TEXT))
            story.append(Spacer(1, 4))

    # Project & Research
    if cv['projects']:
        heading(story, 'PROJECT & RESEARCH')
        for project in cv['projects']:
            story.append(p(project['title'], BOLD))
            for line in project['points']:
                point(story, line)
            if project['technology']:
                point(story, 'Core Technologies: ' + project['technology'])
            if project['link']:
                url = escape(project['link'], {'"': '&quot;'})
                story.append(Paragraph(f'Project Link: <a href="{url}" color="blue">View Project</a>', POINT, bulletText='•'))
            story.append(Spacer(1, 4))

    doc.build(story)
    return buffer.getvalue()
