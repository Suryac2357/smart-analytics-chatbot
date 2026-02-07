from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.pagesizes import A4

def generate_pdf_report(filename, insights_text, kpis: dict):
    doc = SimpleDocTemplate(filename, pagesize=A4)
    styles = getSampleStyleSheet()
    elements = []

    elements.append(Paragraph("<b>Smart Analytics Business Report</b>", styles["Title"]))
    elements.append(Spacer(1, 20))

    elements.append(Paragraph("<b>Key KPIs</b>", styles["Heading2"]))
    for k, v in kpis.items():
        elements.append(Paragraph(f"{k}: {v}", styles["Normal"]))

    elements.append(Spacer(1, 20))
    elements.append(Paragraph("<b>AI Business Insights</b>", styles["Heading2"]))
    elements.append(Paragraph(insights_text.replace("\n", "<br/>"), styles["Normal"]))

    doc.build(elements)
