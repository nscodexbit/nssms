import io
from datetime import datetime
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch, mm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image, PageBreak, Flowable
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.colors import HexColor
from reportlab.platypus import BaseDocTemplate
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

def generate_student_pdf(student, base_url="https://studenthub.app"):
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, topMargin=0.5*inch, bottomMargin=0.5*inch)
    
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle('Title', parent=styles['Heading1'], fontSize=24, alignment=TA_CENTER, spaceAfter=20, textColor=HexColor('#2563eb'))
    heading_style = ParagraphStyle('Heading', parent=styles['Heading2'], fontSize=14, spaceBefore=20, spaceAfter=10)
    normal_style = styles['Normal']
    
    story = []
    
    story.append(Paragraph("Student Registration Report", title_style))
    story.append(Spacer(1, 20))
    
    story.append(Paragraph(f"<b>Student ID:</b> {student.id}", normal_style))
    story.append(Paragraph(f"<b>Name:</b> {student.name}", normal_style))
    story.append(Paragraph(f"<b>Mobile:</b> {student.mobile}", normal_style))
    story.append(Paragraph(f"<b>Email:</b> {student.email}", normal_style))
    
    if student.instagram_id:
        story.append(Paragraph(f"<b>Instagram:</b> @{student.instagram_id}", normal_style))
    
    if student.dob:
        story.append(Paragraph(f"<b>Date of Birth:</b> {student.dob.strftime('%B %d, %Y')}", normal_style))
    
    if student.address:
        story.append(Paragraph(f"<b>Address:</b> {student.address}", normal_style))
    
    if student.latitude and student.longitude:
        story.append(Paragraph(f"<b>GPS Location:</b> {student.latitude}, {student.longitude}", normal_style))
        story.append(Paragraph(f"<b>Map URL:</b> <link href='https://www.google.com/maps?q={student.latitude},{student.longitude}'>View on Map</link>", normal_style))
    
    if student.device_info:
        story.append(Paragraph(f"<b>Device Info:</b> {student.device_info}", normal_style))
    
    story.append(Paragraph(f"<b>Registered:</b> {student.created_at.strftime('%B %d, %Y at %H:%M')}", normal_style))
    
    story.append(Spacer(1, 30))
    story.append(Paragraph(f"<i>Report generated on {datetime.now().strftime('%B %d, %Y at %H:%M')}</i>", 
                           ParagraphStyle('Footer', parent=normal_style, fontSize=9, textColor=colors.grey)))
    
    doc.build(story)
    buffer.seek(0)
    return buffer.getvalue()


class LinkButton(Flowable):
    def __init__(self, text, url, width=None, height=20):
        Flowable.__init__(self)
        self.text = text
        self.url = url
        self.width = width or len(text) * 8 + 20
        self.height = height
    
    def draw(self):
        self.canv.setFillColor(HexColor('#2563eb'))
        self.canv.roundRect(0, 0, self.width, self.height, 4, fill=1)
        
        self.canv.setFillColor(colors.white)
        self.canv.setFont("Helvetica", 8)
        self.canv.drawCentredString(self.width/2, 5, self.text)
        
        self.link = self.canv.acroForm.annotWebLink(self.url, 
            Rect=(0, 0, self.width, self.height))


def generate_all_students_pdf(students, base_url="https://studenthub.app"):
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=landscape(A4), topMargin=0.3*inch, bottomMargin=0.3*inch)
    
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle('Title', parent=styles['Heading1'], fontSize=26, alignment=TA_CENTER, spaceAfter=10, textColor=HexColor('#2563eb'))
    subtitle_style = ParagraphStyle('Subtitle', parent=styles['Normal'], fontSize=11, alignment=TA_CENTER, spaceAfter=15, textColor=colors.grey)
    
    story = []
    
    story.append(Paragraph("📋 Complete Student Registration Report", title_style))
    story.append(Paragraph(f"Total Students: <b>{len(students)}</b> | Generated: {datetime.now().strftime('%B %d, %Y at %H:%M')}", subtitle_style))
    story.append(Spacer(1, 10))
    
    table_data = [
        ['#', 'Name', 'Mobile', 'Email', 'Instagram', 'Location', 'Quick Links']
    ]
    
    for idx, s in enumerate(students, 1):
        location = f"📍 {s.latitude:.4f}, {s.longitude:.4f}" if s.latitude and s.longitude else "❌ Not captured"
        
        links_text = ""
        links_text += f"<a href='{base_url}/profile.html?id={s.id}'>🏠 Home</a> "
        
        if s.instagram_id:
            links_text += f"<a href='https://instagram.com/{s.instagram_id}'>📷 IG</a> "
        
        if s.mobile:
            clean_phone = ''.join(c for c in s.mobile if c.isdigit())
            links_text += f"<a href='https://wa.me/{clean_phone}'>💬 WA</a> "
        
        links_text += f"<a href='mailto:{s.email}'>📧 Email</a>"
        
        table_data.append([
            str(idx),
            s.name,
            s.mobile,
            s.email[:25] + ('...' if len(s.email) > 25 else ''),
            f"@{s.instagram_id}" if s.instagram_id else "❌",
            location,
            links_text
        ])
    
    table = Table(table_data, repeatRows=1)
    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), HexColor('#2563eb')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (0, -1), 'CENTER'),
        ('ALIGN', (1, 1), (1, -1), 'LEFT'),
        ('ALIGN', (3, 1), (3, -1), 'LEFT'),
        ('ALIGN', (4, 1), (4, -1), 'CENTER'),
        ('ALIGN', (5, 1), (5, -1), 'LEFT'),
        ('ALIGN', (6, 1), (6, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 9),
        ('FONTSIZE', (0, 1), (-1, -1), 8),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('TOPPADDING', (0, 1), (-1, -1), 8),
        ('BACKGROUND', (0, 1), (-1, -1), colors.white),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, HexColor('#f0f7ff')]),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
    ]))
    
    table._widths = [15, 60, 45, 75, 35, 55, 120]
    
    story.append(table)
    
    story.append(Spacer(1, 20))
    
    story.append(Paragraph("<b>Legend:</b> 🏠 Home = Profile | 📷 IG = Instagram | 💬 WA = WhatsApp | 📧 Email = Contact", 
                           ParagraphStyle('Legend', parent=styles['Normal'], fontSize=9, alignment=TA_CENTER, textColor=colors.grey)))
    
    story.append(Spacer(1, 10))
    story.append(Paragraph(f"<i>📊 This report contains {len(students)} registered student records. | Report ID: {datetime.now().strftime('%Y%m%d%H%M%S')}</i>", 
                           ParagraphStyle('Footer', parent=styles['Normal'], fontSize=9, textColor=colors.grey, alignment=TA_CENTER)))
    
    doc.build(story)
    buffer.seek(0)
    return buffer.getvalue()
