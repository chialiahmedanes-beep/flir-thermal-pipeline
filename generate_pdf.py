#!/usr/bin/env python3
"""
FLIR PDF Report Generator
Creates professional PDF reports from FLIR thermal inspection data
"""

import os
import json
from datetime import datetime
from reportlab.lib.pagesizes import letter, A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.units import inch

class FLIRPDFReport:
    def __init__(self, config_path="config.json"):
        """Initialize PDF generator with configuration"""
        with open(config_path, 'r') as f:
            self.config = json.load(f)
        self.thresholds = self.config.get('thresholds', {})
        self.styles = getSampleStyleSheet()
        self._setup_custom_styles()
    
    def _setup_custom_styles(self):
        """Setup custom styles for the report"""
        self.styles.add(ParagraphStyle(
            name='CustomTitle',
            parent=self.styles['Heading1'],
            fontSize=16,
            spaceAfter=12,
            textColor=colors.darkblue,
            alignment=1  # Center
        ))
        
        self.styles.add(ParagraphStyle(
            name='CustomHeading2',
            parent=self.styles['Heading2'],
            fontSize=12,
            spaceAfter=6
        ))
        
        self.styles.add(ParagraphStyle(
            name='CustomNormal',
            parent=self.styles['Normal'],
            fontSize=9,
            spaceAfter=6
        ))
    
    def _create_executive_summary(self, data):
        """Create executive summary section"""
        total_images = len(data)
        critical_count = sum(1 for item in data if item.get('threshold_status', {}).get('critical', False))
        warning_count = sum(1 for item in data if item.get('threshold_status', {}).get('warning', False))
        
        summary_data = [
            ['Total Images Processed', str(total_images)],
            ['Critical Temperature Alerts', str(critical_count)],
            ['Warning Temperature Alerts', str(warning_count)],
            ['Normal Range', str(total_images - critical_count - warning_count)],
            ['Report Generated', datetime.now().strftime('%Y-%m-%d %H:%M')]
        ]
        
        summary_table = Table(summary_data, colWidths=[3*inch, 1*inch])
        summary_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, -1), colors.lightgrey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.black),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ]))
        
        return [Paragraph("Executive Summary", self.styles['CustomTitle']), summary_table, Spacer(1, 12)]
    
    def _create_equipment_section(self, data):
        """Create equipment information section"""
        # Get unique equipment IDs
        equipment_ids = set()
        for item in data:
            if 'equipment_id' in item:
                equipment_ids.add(item['equipment_id'])
        
        equipment_data = [['Equipment ID', 'Camera Model', 'Status']]
        for eq_id in sorted(equipment_ids):
            equipment_data.append([eq_id, 'FLIR Thermal Camera', 'Active'])
        
        equipment_table = Table(equipment_data, colWidths=[2*inch, 2*inch, 1*inch])
        equipment_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, -1), colors.lightgrey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.black),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica'),
            ('FONTSIZE', (0, 0), (-1, 0), 9),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
        ]))
        
        return [Paragraph("Equipment Information", self.styles['CustomHeading2']), equipment_table, Spacer(1, 12)]
    
    def _create_detailed_table(self, data):
        """Create detailed results table"""
        table_data = [['Filename', 'Max Temp (°C)', 'Min Temp (°C)', 'Avg Temp (°C)', 'Status', 'Equipment ID']]
        
        for item in data:
            status = self._get_status_display(item.get('threshold_status', {}))
            table_data.append([
                item.get('filename', 'N/A'),
                f"{item.get('max_temp_celsius', 0):.1f}",
                f"{item.get('min_temp_celsius', 0):.1f}",
                f"{item.get('avg_temp_celsius', 0):.1f}",
                status,
                item.get('equipment_id', 'N/A')
            ])
        
        detailed_table = Table(table_data, colWidths=[1.5*inch, 1*inch, 1*inch, 1*inch, 1*inch, 1.2*inch])
        detailed_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, -1), colors.lightgrey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.black),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica'),
            ('FONTSIZE', (0, 0), (-1, 0), 8),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ]))
        
        return [Paragraph("Detailed Thermal Analysis Results", self.styles['CustomHeading2']), detailed_table, Spacer(1, 12)]
    
    def _get_status_display(self, threshold_status):
        """Get display text for threshold status"""
        if threshold_status.get('critical', False):
            return "CRITICAL"
        elif threshold_status.get('warning', False):
            return "WARNING"
        else:
            return "NORMAL"
    
    def _create_per_equipment_summary(self, data):
        """Create per-equipment summary sections"""
        equipment_groups = {}
        for item in data:
            eq_id = item.get('equipment_id', 'UNKNOWN')
            if eq_id not in equipment_groups:
                equipment_groups[eq_id] = []
            equipment_groups[eq_id].append(item)
        
        sections = []
        for eq_id, items in equipment_groups.items():
            sections.append(Paragraph(f"Equipment {eq_id} - Detailed Analysis", self.styles['CustomHeading2']))
            
            # Calculate stats for this equipment
            temps = [item.get('max_temp_celsius', 0) for item in items]
            critical_count = sum(1 for item in items if item.get('threshold_status', {}).get('critical', False))
            
            summary_text = f"""
            Images: {len(items)} | 
            Max Temp: {max(temps):.1f}°C | 
            Critical Alerts: {critical_count} | 
            Camera: {items[0].get('camera_id', 'N/A')}
            """
            
            sections.append(Paragraph(summary_text, self.styles['CustomNormal']))
            sections.append(Spacer(1, 6))
        
        return sections
    
    def generate_report(self, data, output_path):
        """Generate complete PDF report"""
        doc = SimpleDocTemplate(output_path, pagesize=A4)
        
        # Build story (content)
        story = []
        
        # Title page
        story.append(Paragraph("FLIR Thermal Inspection Report", self.styles['CustomTitle']))
        story.append(Paragraph(f"Generated on {datetime.now().strftime('%Y-%m-%d at %H:%M')}", self.styles['Normal']))
        story.append(Spacer(1, 24))
        
        # Executive summary
        story.extend(self._create_executive_summary(data))
        story.append(Spacer(1, 12))
        
        # Equipment section
        story.extend(self._create_equipment_section(data))
        story.append(Spacer(1, 12))
        
        # Detailed table
        story.extend(self._create_detailed_table(data))
        story.append(Spacer(1, 12))
        
        # Per-equipment sections
        story.extend(self._create_per_equipment_summary(data))
        
        # Footer
        story.append(PageBreak())
        story.append(Paragraph("Report Generated by FLIR Thermal Inspection Pipeline", self.styles['Normal']))
        story.append(Paragraph(f"Page 1 of 1 | Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", self.styles['Normal']))
        
        # Build PDF
        doc.build(story)
        return output_path

if __name__ == "__main__":
    # Test PDF generation
    generator = FLIRPDFReport()
    
    # Create sample data
    sample_data = [
        {
            'filename': 'test_image_1.jpg',
            'max_temp_celsius': 42.5,
            'min_temp_celsius': 18.2,
            'avg_temp_celsius': 28.7,
            'threshold_status': {'critical': True, 'warning': False, 'normal': False},
            'equipment_id': 'EQ_1234'
        },
        {
            'filename': 'test_image_2.jpg',
            'max_temp_celsius': 22.1,
            'min_temp_celsius': 15.8,
            'avg_temp_celsius': 19.2,
            'threshold_status': {'critical': False, 'warning': True, 'normal': False},
            'equipment_id': 'EQ_5678'
        }
    ]
    
    generator.generate_report(sample_data, "output/FLIR_Inspection_Report.pdf")
    print("PDF report generated: output/FLIR_Inspection_Report.pdf")
