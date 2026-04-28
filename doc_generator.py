from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_JUSTIFY
from datetime import datetime
import os, uuid

def generate_pdf_document(doc_type: str, details: dict, output_folder: str) -> str:
    filename = f"{doc_type}_{uuid.uuid4().hex[:8]}.pdf"
    filepath = os.path.join(output_folder, filename)

    doc = SimpleDocTemplate(filepath, pagesize=A4,
                            rightMargin=60, leftMargin=60,
                            topMargin=60, bottomMargin=60)
    styles = getSampleStyleSheet()

    # Custom styles
    title_style = ParagraphStyle('LegalTitle', parent=styles['Title'],
                                  fontSize=18, textColor=colors.HexColor('#1a237e'),
                                  spaceAfter=6, alignment=TA_CENTER)
    subtitle_style = ParagraphStyle('Subtitle', parent=styles['Normal'],
                                    fontSize=11, textColor=colors.HexColor('#455a64'),
                                    alignment=TA_CENTER, spaceAfter=20)
    heading_style = ParagraphStyle('LegalHeading', parent=styles['Heading2'],
                                   fontSize=12, textColor=colors.HexColor('#1a237e'),
                                   spaceBefore=16, spaceAfter=6)
    body_style = ParagraphStyle('LegalBody', parent=styles['Normal'],
                                fontSize=10, leading=16, alignment=TA_JUSTIFY,
                                spaceAfter=8)
    bold_style = ParagraphStyle('Bold', parent=body_style, fontName='Helvetica-Bold')

    today = datetime.now().strftime('%d %B %Y')
    story = []

    if doc_type == 'nda':
        story += _build_nda(details, today, title_style, subtitle_style, heading_style, body_style, bold_style)
    elif doc_type == 'contract':
        story += _build_contract(details, today, title_style, subtitle_style, heading_style, body_style, bold_style)
    elif doc_type == 'letter':
        story += _build_legal_letter(details, today, title_style, heading_style, body_style, bold_style)
    elif doc_type == 'rent':
        story += _build_rent_agreement(details, today, title_style, subtitle_style, heading_style, body_style, bold_style)
    else:
        story += _build_generic(doc_type, details, today, title_style, heading_style, body_style)

    doc.build(story)
    return filepath

def _divider():
    return HRFlowable(width="100%", thickness=1, color=colors.HexColor('#1a237e'), spaceAfter=10)

def _build_nda(details, today, title_style, subtitle_style, heading_style, body_style, bold_style):
    party1 = details.get('party1', 'Party A')
    party2 = details.get('party2', 'Party B')
    duration = details.get('duration', '2 years')
    purpose = details.get('purpose', 'business collaboration')
    return [
        Paragraph("NON-DISCLOSURE AGREEMENT", title_style),
        Paragraph(f"Effective Date: {today}", subtitle_style),
        _divider(),
        Paragraph("PARTIES", heading_style),
        Paragraph(f"This Non-Disclosure Agreement (\"Agreement\") is entered into as of <b>{today}</b>, between:", body_style),
        Paragraph(f"<b>Disclosing Party:</b> {party1}", body_style),
        Paragraph(f"<b>Receiving Party:</b> {party2}", body_style),
        Spacer(1, 10),
        Paragraph("1. DEFINITION OF CONFIDENTIAL INFORMATION", heading_style),
        Paragraph(f"For purposes of this Agreement, \"Confidential Information\" means any data or information relating to {purpose}, including but not limited to business plans, financial data, technical specifications, trade secrets, and proprietary information.", body_style),
        Paragraph("2. OBLIGATIONS OF RECEIVING PARTY", heading_style),
        Paragraph(f"The Receiving Party agrees to: (a) hold all Confidential Information in strict confidence; (b) not disclose Confidential Information to third parties without prior written consent; (c) use Confidential Information solely for evaluating {purpose}; (d) protect with at least the same degree of care as its own confidential information.", body_style),
        Paragraph("3. TERM", heading_style),
        Paragraph(f"This Agreement shall remain in effect for a period of <b>{duration}</b> from the Effective Date.", body_style),
        Paragraph("4. EXCLUSIONS", heading_style),
        Paragraph("This Agreement does not apply to information that: (a) is or becomes publicly available through no fault of the Receiving Party; (b) was known to the Receiving Party prior to disclosure; (c) is required to be disclosed by law.", body_style),
        Paragraph("5. REMEDIES", heading_style),
        Paragraph("Both parties acknowledge that breach of this Agreement may cause irreparable harm, entitling the Disclosing Party to seek injunctive relief without posting bond, in addition to other legal remedies.", body_style),
        Spacer(1, 30),
        _divider(),
        Paragraph("SIGNATURES", heading_style),
        _signature_table(party1, party2),
    ]

def _build_contract(details, today, title_style, subtitle_style, heading_style, body_style, bold_style):
    party1 = details.get('party1', 'Client')
    party2 = details.get('party2', 'Service Provider')
    services = details.get('services', 'professional services as mutually agreed')
    amount = details.get('amount', 'as per invoice')
    duration = details.get('duration', '12 months')
    return [
        Paragraph("SERVICE AGREEMENT / CONTRACT", title_style),
        Paragraph(f"Date: {today}", subtitle_style),
        _divider(),
        Paragraph("PARTIES", heading_style),
        Paragraph(f"<b>Client:</b> {party1}", body_style),
        Paragraph(f"<b>Service Provider:</b> {party2}", body_style),
        Paragraph("1. SCOPE OF SERVICES", heading_style),
        Paragraph(f"The Service Provider agrees to provide {services} to the Client during the term of this Agreement.", body_style),
        Paragraph("2. TERM", heading_style),
        Paragraph(f"This Agreement commences on {today} and continues for <b>{duration}</b> unless terminated earlier.", body_style),
        Paragraph("3. COMPENSATION", heading_style),
        Paragraph(f"Client agrees to pay <b>{amount}</b> for services rendered. Payment is due within 30 days of invoice.", body_style),
        Paragraph("4. INTELLECTUAL PROPERTY", heading_style),
        Paragraph("All work product created by the Service Provider for the Client under this Agreement shall be the property of the Client upon full payment.", body_style),
        Paragraph("5. TERMINATION", heading_style),
        Paragraph("Either party may terminate this Agreement with 30 days written notice. Termination does not affect rights and obligations accrued prior to termination.", body_style),
        Paragraph("6. GOVERNING LAW", heading_style),
        Paragraph("This Agreement shall be governed by the laws of India and any disputes shall be resolved in courts of appropriate jurisdiction.", body_style),
        Spacer(1, 30),
        _divider(),
        Paragraph("SIGNATURES", heading_style),
        _signature_table(party1, party2),
    ]

def _build_legal_letter(details, today, title_style, heading_style, body_style, bold_style):
    sender = details.get('sender', 'Your Name')
    recipient = details.get('recipient', 'Recipient Name')
    subject = details.get('subject', 'Legal Notice')
    content = details.get('content', 'Please be advised that this is a formal legal notice.')
    return [
        Paragraph("LEGAL NOTICE", title_style),
        Spacer(1, 20),
        Paragraph(f"<b>Date:</b> {today}", body_style),
        Spacer(1, 10),
        Paragraph(f"<b>From:</b> {sender}", body_style),
        Paragraph(f"<b>To:</b> {recipient}", body_style),
        Spacer(1, 10),
        _divider(),
        Paragraph(f"<b>Subject: {subject}</b>", heading_style),
        _divider(),
        Paragraph("Dear Sir/Madam,", body_style),
        Spacer(1, 10),
        Paragraph(content, body_style),
        Spacer(1, 20),
        Paragraph("Please be advised that failure to comply with this notice within 15 days of receipt shall compel us to initiate appropriate legal proceedings without further notice to you.", body_style),
        Spacer(1, 30),
        Paragraph("Yours faithfully,", body_style),
        Spacer(1, 40),
        Paragraph(f"<b>{sender}</b>", body_style),
    ]

def _build_rent_agreement(details, today, title_style, subtitle_style, heading_style, body_style, bold_style):
    landlord = details.get('party1', 'Landlord')
    tenant = details.get('party2', 'Tenant')
    property_addr = details.get('property', 'the property described herein')
    rent = details.get('amount', 'agreed rent')
    duration = details.get('duration', '11 months')
    return [
        Paragraph("RENTAL / LEASE AGREEMENT", title_style),
        Paragraph(f"Executed on: {today}", subtitle_style),
        _divider(),
        Paragraph(f"<b>Landlord:</b> {landlord}", body_style),
        Paragraph(f"<b>Tenant:</b> {tenant}", body_style),
        Paragraph(f"<b>Property:</b> {property_addr}", body_style),
        Paragraph("1. TERM OF LEASE", heading_style),
        Paragraph(f"This lease shall commence on {today} for a period of <b>{duration}</b>.", body_style),
        Paragraph("2. RENT", heading_style),
        Paragraph(f"Tenant agrees to pay <b>{rent}</b> per month, due on the 1st of each month.", body_style),
        Paragraph("3. SECURITY DEPOSIT", heading_style),
        Paragraph("Tenant shall pay a security deposit equivalent to 2 months' rent, refundable upon vacating the property in good condition.", body_style),
        Paragraph("4. UTILITIES", heading_style),
        Paragraph("Tenant shall be responsible for electricity, water, and internet charges.", body_style),
        Paragraph("5. MAINTENANCE", heading_style),
        Paragraph("Tenant shall maintain the property in good condition. Major repairs shall be the landlord's responsibility.", body_style),
        Paragraph("6. TERMINATION", heading_style),
        Paragraph("Either party may terminate with 1 month written notice before lease end.", body_style),
        Spacer(1, 30),
        _divider(),
        Paragraph("SIGNATURES", heading_style),
        _signature_table(landlord, tenant),
    ]

def _build_generic(doc_type, details, today, title_style, heading_style, body_style):
    return [
        Paragraph(f"{doc_type.upper()} DOCUMENT", title_style),
        Paragraph(f"Generated: {today}", body_style),
        _divider(),
        *[Paragraph(f"<b>{k.title()}:</b> {v}", body_style) for k, v in details.items()],
    ]

def _signature_table(party1, party2):
    data = [
        [f"Signature: _______________", f"Signature: _______________"],
        [f"Name: {party1}", f"Name: {party2}"],
        ["Date: _______________", "Date: _______________"],
    ]
    t = Table(data, colWidths=[220, 220])
    t.setStyle(TableStyle([
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
    ]))
    return t
