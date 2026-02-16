"""
Modern PDF Report Generator - ENHANCED
Professional design with detailed failure information
"""
from typing import Dict, Any, List
from langchain.tools import tool
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_JUSTIFY
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Image, PageBreak, 
    Table, TableStyle, KeepTogether, Frame, PageTemplate
)
from reportlab.pdfgen import canvas
from datetime import datetime
import os
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN


class ModernPDFCanvas(canvas.Canvas):
    """Custom canvas with modern header/footer"""
    
    def __init__(self, *args, **kwargs):
        canvas.Canvas.__init__(self, *args, **kwargs)
        self.pages = []
        
    def showPage(self):
        self.pages.append(dict(self.__dict__))
        self._startPage()
        
    def save(self):
        page_count = len(self.pages)
        for page_num, page in enumerate(self.pages, 1):
            self.__dict__.update(page)
            self.draw_page_decorations(page_num, page_count)
            canvas.Canvas.showPage(self)
        canvas.Canvas.save(self)
        
    def draw_page_decorations(self, page_num, page_count):
        """Draw header and footer"""
        # Header line
        self.setStrokeColor(colors.HexColor('#3498db'))
        self.setLineWidth(2)
        self.line(0.5*inch, 10.5*inch, 8*inch, 10.5*inch)
        
        # Footer
        self.setFont('Helvetica', 9)
        self.setFillColor(colors.HexColor('#7f8c8d'))
        self.drawString(0.5*inch, 0.5*inch, 
                       f"Report Analysis - {datetime.now().strftime('%B %d, %Y')}")
        self.drawRightString(8*inch, 0.5*inch, f"Page {page_num} of {page_count}")


@tool
def generate_pdf_report(
    comparison_data: Dict[str, Any],
    report1_data: Dict[str, Any],
    report2_data: Dict[str, Any],
    chart_paths: List[str] = None
) -> str:
    """
    Generate a modern, professional PDF report with detailed failure information.
    
    Args:
        comparison_data: Comparison analysis results
        report1_data: First report data  
        report2_data: Second report data
        chart_paths: List of chart image paths
        
    Returns:
        Path to generated PDF
    """
    try:
        output_dir = os.path.join(os.getcwd(), 'outputs')
        os.makedirs(output_dir, exist_ok=True)
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        pdf_path = os.path.join(output_dir, f'report_analysis_{timestamp}.pdf')
        
        # Create PDF with custom canvas
        doc = SimpleDocTemplate(
            pdf_path, 
            pagesize=letter,
            topMargin=1.2*inch,
            bottomMargin=0.8*inch
        )
        story = []
        styles = getSampleStyleSheet()
        
        # Modern Styles
        title_style = ParagraphStyle(
            'ModernTitle',
            parent=styles['Heading1'],
            fontSize=28,
            textColor=colors.HexColor('#2c3e50'),
            spaceAfter=12,
            alignment=TA_CENTER,
            fontName='Helvetica-Bold'
        )
        
        subtitle_style = ParagraphStyle(
            'ModernSubtitle',
            parent=styles['Normal'],
            fontSize=14,
            textColor=colors.HexColor('#7f8c8d'),
            spaceAfter=30,
            alignment=TA_CENTER,
            fontName='Helvetica'
        )
        
        heading_style = ParagraphStyle(
            'ModernHeading',
            parent=styles['Heading2'],
            fontSize=18,
            textColor=colors.HexColor('#2c3e50'),
            spaceBefore=20,
            spaceAfter=12,
            fontName='Helvetica-Bold',
            borderWidth=0,
            borderPadding=0,
            leftIndent=0
        )
        
        subheading_style = ParagraphStyle(
            'ModernSubheading',
            parent=styles['Heading3'],
            fontSize=14,
            textColor=colors.HexColor('#34495e'),
            spaceBefore=12,
            spaceAfter=8,
            fontName='Helvetica-Bold'
        )
        
        body_style = ParagraphStyle(
            'ModernBody',
            parent=styles['Normal'],
            fontSize=11,
            textColor=colors.HexColor('#2c3e50'),
            spaceAfter=6,
            alignment=TA_JUSTIFY,
            fontName='Helvetica'
        )
        
        # Title Page
        story.append(Spacer(1, 0.5*inch))
        story.append(Paragraph("📊", title_style))
        story.append(Paragraph("Build Report Analysis", title_style))
        story.append(Paragraph(
            f"Comparison Analysis: {comparison_data.get('comparison_date', 'N/A')}", 
            subtitle_style
        ))
        
        # Trend Badge
        trend = comparison_data.get('trend', '→ STABLE')
        sentiment = comparison_data.get('sentiment', 'neutral')
        
        if sentiment == 'positive':
            trend_color = colors.HexColor('#27ae60')
        elif sentiment == 'negative':
            trend_color = colors.HexColor('#e74c3c')
        else:
            trend_color = colors.HexColor('#f39c12')
        
        trend_table = Table([[Paragraph(f"<b>{trend}</b>", body_style)]], colWidths=[3*inch])
        trend_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, -1), trend_color),
            ('TEXTCOLOR', (0, 0), (-1, -1), colors.white),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 16),
            ('PADDING', (0, 0), (-1, -1), 12),
            ('ROUNDEDCORNERS', [10, 10, 10, 10])
        ]))
        story.append(trend_table)
        story.append(Spacer(1, 0.3*inch))
        
        # Executive Summary
        story.append(Paragraph("Executive Summary", heading_style))
        
        stats1 = report1_data['statistics']
        stats2 = report2_data['statistics']
        deltas = comparison_data['statistics']['deltas']
        
        summary_data = [
            ['Metric', 'Previous', 'Current', 'Change'],
            ['Pass Rate', f"{stats1['pass_rate']}%", f"{stats2['pass_rate']}%", 
             f"{deltas['pass_rate']:+.1f}%"],
            ['Passed Tests', str(stats1['passed']), str(stats2['passed']), 
             f"{deltas['passed']:+d}"],
            ['Failed Tests', str(stats1['failed']), str(stats2['failed']), 
             f"{deltas['failed']:+d}"],
            ['COK Tests', str(stats1['conditionally_passed']), str(stats2['conditionally_passed']), 
             f"{deltas['conditionally_passed']:+d}"],
        ]
        
        summary_table = Table(summary_data, colWidths=[2*inch, 1.5*inch, 1.5*inch, 1.3*inch])
        summary_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#3498db')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 1), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.HexColor('#ecf0f1')),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f8f9fa')]),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#bdc3c7')),
        ]))
        story.append(summary_table)
        story.append(Spacer(1, 0.3*inch))
        
        # Critical Changes
        if comparison_data.get('critical_changes'):
            story.append(Paragraph("⚠️ Critical Changes", heading_style))
            for change in comparison_data['critical_changes']:
                p = Paragraph(f"• {change}", body_style)
                story.append(p)
            story.append(Spacer(1, 0.2*inch))
        
        # NEW: Detailed Failure Analysis
        story.append(PageBreak())
        story.append(Paragraph("Failed Tests - Detailed Analysis", heading_style))
        
        failed_tests_r1 = report1_data.get('failed_tests', [])
        failed_tests_r2 = report2_data.get('failed_tests', [])
        
        # Report 2 Failures (Current)
        if failed_tests_r2:
            story.append(Paragraph(f"Current Report Failures ({len(failed_tests_r2)} total)", subheading_style))
            
            # Group by functional area
            failures_by_area = {}
            for test in failed_tests_r2:
                area = test['functional_area']
                if area not in failures_by_area:
                    failures_by_area[area] = []
                failures_by_area[area].append(test)
            
            for area, tests in failures_by_area.items():
                story.append(Paragraph(f"<b>{area}</b> ({len(tests)} failures)", body_style))
                
                for test in tests[:3]:  # Show up to 3 per area
                    failure_data = [
                        ['Test ID:', test['test_id']],
                        ['Description:', test['description']],
                        ['Observations:', test['observations']],
                    ]
                    if test['bug_id'] != 'N/A' and test['bug_id'] != 'nan':
                        failure_data.append(['Bug ID:', test['bug_id']])
                    
                    failure_table = Table(failure_data, colWidths=[1.2*inch, 5*inch])
                    failure_table.setStyle(TableStyle([
                        ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#f8d7da')),
                        ('TEXTCOLOR', (0, 0), (0, -1), colors.HexColor('#721c24')),
                        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
                        ('FONTSIZE', (0, 0), (-1, -1), 9),
                        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
                        ('PADDING', (0, 0), (-1, -1), 6),
                        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#f5c6cb')),
                    ]))
                    story.append(failure_table)
                    story.append(Spacer(1, 0.1*inch))
                
                if len(tests) > 3:
                    story.append(Paragraph(f"<i>... and {len(tests) - 3} more failures in {area}</i>", body_style))
                
                story.append(Spacer(1, 0.15*inch))
        else:
            story.append(Paragraph("✅ No failures in current report!", body_style))
        
        # Charts
        if chart_paths:
            story.append(PageBreak())
            story.append(Paragraph("Visual Analysis", heading_style))
            
            for chart_path in chart_paths:
                if os.path.exists(chart_path):
                    img = Image(chart_path, width=6.5*inch, height=3.8*inch)
                    story.append(img)
                    story.append(Spacer(1, 0.2*inch))
        
        # Functional Area Breakdown
        story.append(PageBreak())
        story.append(Paragraph("Functional Area Breakdown", heading_style))
        
        func_areas_r2 = report2_data.get('functional_areas', {})
        if func_areas_r2:
            area_data = [['Functional Area', 'Total', 'Passed', 'COK', 'Failed', 'Not Tested']]
            
            for area, data in sorted(func_areas_r2.items()):
                area_data.append([
                    area,
                    str(data['total_tests']),
                    str(data.get('passed', 0)),
                    str(data.get('cok', 0)),
                    str(data.get('failed', 0)),
                    str(data.get('not_tested', 0))
                ])
            
            area_table = Table(area_data, colWidths=[2.2*inch, 0.8*inch, 0.8*inch, 0.8*inch, 0.8*inch, 1*inch])
            area_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#3498db')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 10),
                ('FONTSIZE', (0, 1), (-1, -1), 9),
                ('ALIGN', (1, 0), (-1, -1), 'CENTER'),
                ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f8f9fa')]),
                ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#bdc3c7')),
            ]))
            story.append(area_table)
        
        # Recommendations
        story.append(PageBreak())
        story.append(Paragraph("Recommendations & Next Steps", heading_style))
        
        recommendations = [
            "Review all failed test cases in detail with the development team",
            "Investigate root causes of new regressions",
            "Update test documentation for conditionally passed (COK) tests",
            "Monitor trends over the next test cycles",
            "Consider expanding test coverage in critical functional areas"
        ]
        
        if deltas['failed'] > 5:
            recommendations.insert(0, "🚨 URGENT: Significant increase in failures - immediate triage required")
        
        for rec in recommendations:
            p = Paragraph(f"• {rec}", body_style)
            story.append(p)
        
        # Build PDF
        doc.build(story, canvasmaker=ModernPDFCanvas)
        
        print(f"✅ PDF generated: {pdf_path}")
        return pdf_path
        
    except Exception as e:
        import traceback
        error_msg = f"Error generating PDF: {str(e)}"
        print(f"❌ {error_msg}")
        print(traceback.format_exc())
        return error_msg

@tool
def generate_pptx_report(
    comparison_data: Dict[str, Any],
    report1_data: Dict[str, Any],
    report2_data: Dict[str, Any],
    chart_paths: List[str] = None
) -> str:
    """
    Generate PowerPoint presentation report
    """

    try:
        output_dir = os.path.join(os.getcwd(), 'outputs')
        os.makedirs(output_dir, exist_ok=True)

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        pptx_path = os.path.join(output_dir, f"report_analysis_{timestamp}.pptx")

        prs = Presentation()

        # Title slide
        slide_layout = prs.slide_layouts[0]
        slide = prs.slides.add_slide(slide_layout)

        slide.shapes.title.text = "Build Report Analysis"
        slide.placeholders[1].text = f"Generated on {datetime.now().strftime('%B %d, %Y')}"

        # Summary slide
        slide_layout = prs.slide_layouts[1]
        slide = prs.slides.add_slide(slide_layout)

        slide.shapes.title.text = "Summary"

        body = slide.placeholders[1].text_frame

        stats1 = report1_data['statistics']
        stats2 = report2_data['statistics']

        body.text = f"""
Previous Pass Rate: {stats1['pass_rate']}%
Current Pass Rate: {stats2['pass_rate']}%

Previous Failed: {stats1['failed']}
Current Failed: {stats2['failed']}
"""

        # Charts slide
        if chart_paths:
            slide_layout = prs.slide_layouts[5]
            slide = prs.slides.add_slide(slide_layout)

            slide.shapes.title.text = "Charts"

            top = Inches(1)

            for chart in chart_paths:
                if os.path.exists(chart):
                    slide.shapes.add_picture(chart, Inches(1), top, width=Inches(6))
                    top += Inches(3)

        prs.save(pptx_path)

        print(f"✅ PPTX generated: {pptx_path}")

        return pptx_path

    except Exception as e:
        return f"Error generating PPTX: {str(e)}"
# Export
REPORT_GENERATOR_TOOLS = [
    generate_pdf_report,
    generate_pptx_report
]
