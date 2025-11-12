"""
PDF report generation for beam analysis results.
"""

from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from datetime import datetime
import io


def generate_pdf_report(results, params, risk_assessment=None):
    """
    Generate PDF report for beam analysis.
    
    Parameters
    ----------
    results : dict
        Results from compute_modal_analysis()
    params : dict
        Input parameters used for analysis
    risk_assessment : dict, optional
        Resonance risk assessment results
    
    Returns
    -------
    bytes
        PDF file content as bytes
    """
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter)
    story = []
    styles = getSampleStyleSheet()
    
    # Custom styles
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=24,
        textColor=colors.HexColor('#1f77b4'),
        spaceAfter=30,
        alignment=TA_CENTER
    )
    
    heading_style = ParagraphStyle(
        'CustomHeading',
        parent=styles['Heading2'],
        fontSize=14,
        textColor=colors.HexColor('#333333'),
        spaceAfter=12,
        spaceBefore=12
    )
    
    # Header
    story.append(Paragraph("BeamLab Modal Analysis Report", title_style))
    story.append(Paragraph(
        f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        styles['Normal']
    ))
    story.append(Spacer(1, 0.3*inch))
    
    # Input Parameters Section
    story.append(Paragraph("Input Parameters", heading_style))
    
    # Build parameters table
    param_data = [
        ['Parameter', 'Value'],
        ['Boundary Condition', params['bc'].replace('_', ' ').title()],
        ['Length (m)', f"{params['L']:.4f}"],
        ['Young\'s Modulus (GPa)', f"{params['E']/1e9:.2f}"],
        ['Density (kg/m³)', f"{params['rho']:.1f}"],
    ]
    
    # Add geometry info
    geometry = params['geometry']
    if geometry['type'] == 'rectangular':
        param_data.append(['Cross-Section', 'Rectangular'])
        param_data.append(['Width (mm)', f"{geometry['b']*1000:.2f}"])
        param_data.append(['Height (mm)', f"{geometry['h']*1000:.2f}"])
    else:
        param_data.append(['Cross-Section', 'Circular'])
        param_data.append(['Diameter (mm)', f"{geometry['D']*1000:.2f}"])
    
    # Add computed properties
    param_data.append(['Area (mm²)', f"{results['A']*1e6:.2f}"])
    param_data.append(['Second Moment (mm⁴)', f"{results['I']*1e12:.2f}"])
    param_data.append(['Total Mass (g)', f"{results['mass']*1000:.2f}"])
    
    param_table = Table(param_data, colWidths=[3*inch, 3*inch])
    param_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 12),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
        ('GRID', (0, 0), (-1, -1), 1, colors.black)
    ]))
    
    story.append(param_table)
    story.append(Spacer(1, 0.3*inch))
    
    # Theory Section
    story.append(Paragraph("Euler-Bernoulli Beam Theory", heading_style))
    theory_text = """
    The Euler-Bernoulli beam theory describes the relationship between applied loads 
    and beam deflection for slender beams. Natural frequencies are computed from the 
    characteristic equation for the given boundary conditions.
    <br/><br/>
    <b>Governing Equation:</b> EI ∂⁴w/∂x⁴ + ρA ∂²w/∂t² = 0
    <br/><br/>
    <b>Natural Frequency:</b> ω = β² √(EI/ρA), f = ω / (2π)
    """
    story.append(Paragraph(theory_text, styles['Normal']))
    story.append(Spacer(1, 0.3*inch))
    
    # Frequency Results Section
    story.append(Paragraph("Natural Frequencies", heading_style))
    
    freq_data = [['Mode', 'βL', 'β (rad/m)', 'ω (rad/s)', 'f (Hz)']]
    for freq in results['frequencies']:
        freq_data.append([
            str(freq['mode']),
            f"{freq['bL']:.6f}",
            f"{freq['beta']:.4f}",
            f"{freq['omega']:.2f}",
            f"{freq['f']:.2f}"
        ])
    
    freq_table = Table(freq_data, colWidths=[0.8*inch, 1.2*inch, 1.2*inch, 1.2*inch, 1.2*inch])
    freq_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 10),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.lightblue),
        ('GRID', (0, 0), (-1, -1), 1, colors.black)
    ]))
    
    story.append(freq_table)
    story.append(Spacer(1, 0.3*inch))
    
    # Resonance Risk Section (if provided)
    if risk_assessment:
        story.append(Paragraph("Resonance Risk Assessment", heading_style))
        
        risk_color = colors.green
        if risk_assessment['risk_level'] == 'caution':
            risk_color = colors.yellow
        elif risk_assessment['risk_level'] == 'critical':
            risk_color = colors.red
        
        risk_text = f"<b>Risk Level:</b> {risk_assessment['risk_level'].upper()}<br/><br/>"
        for rec in risk_assessment['recommendations']:
            risk_text += f"• {rec}<br/>"
        
        story.append(Paragraph(risk_text, styles['Normal']))
        story.append(Spacer(1, 0.3*inch))
    
    # Mode Shape Description
    story.append(Paragraph("Mode Shapes", heading_style))
    mode_text = f"""
    The analysis computed {len(results['frequencies'])} mode shapes. Each mode represents 
    a natural vibration pattern of the beam. The fundamental mode (Mode 1) has the lowest 
    frequency at {results['frequencies'][0]['f']:.2f} Hz.
    """
    story.append(Paragraph(mode_text, styles['Normal']))
    
    # Build PDF
    doc.build(story)
    
    pdf_bytes = buffer.getvalue()
    buffer.close()
    
    return pdf_bytes
