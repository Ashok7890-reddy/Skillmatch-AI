"""
Export Service for generating PDF and CSV reports
"""
import csv
import io
from datetime import datetime
from typing import List, Dict, Any, Optional
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate, Table, TableStyle, Paragraph, 
    Spacer, PageBreak, Image
)
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT

from .report_formatter import ReportFormatter, ReportFormatterError


class ExportServiceError(Exception):
    """Custom exception for export service errors."""
    def __init__(self, message: str, details: dict = None):
        self.message = message
        self.details = details or {}
        super().__init__(self.message)


class ExportService:
    """
    Service for exporting match results and analytics data to various formats.
    
    Supports:
    - PDF reports for match results
    - CSV exports for match results
    - PDF reports for analytics data
    """
    
    def __init__(self):
        """Initialize the export service."""
        self.styles = getSampleStyleSheet()
        self._setup_custom_styles()
        self.formatter = ReportFormatter()
    
    def _setup_custom_styles(self):
        """Set up custom paragraph styles for PDF generation."""
        # Title style
        self.styles.add(ParagraphStyle(
            name='CustomTitle',
            parent=self.styles['Heading1'],
            fontSize=24,
            textColor=colors.HexColor('#1a1a1a'),
            spaceAfter=30,
            alignment=TA_CENTER
        ))
        
        # Subtitle style
        self.styles.add(ParagraphStyle(
            name='CustomSubtitle',
            parent=self.styles['Heading2'],
            fontSize=16,
            textColor=colors.HexColor('#333333'),
            spaceAfter=12,
            spaceBefore=12
        ))
        
        # Section header style
        self.styles.add(ParagraphStyle(
            name='SectionHeader',
            parent=self.styles['Heading3'],
            fontSize=14,
            textColor=colors.HexColor('#0066cc'),
            spaceAfter=10,
            spaceBefore=15
        ))
    
    def generate_matches_pdf(
        self,
        match_results: List[Dict[str, Any]],
        job_info: Optional[Dict[str, Any]] = None,
        metadata: Optional[Dict[str, Any]] = None
    ) -> bytes:
        """
        Generate a PDF report for match results.
        
        Args:
            match_results: List of match result dictionaries
            job_info: Optional job description information
            metadata: Optional metadata (title, company, etc.)
            
        Returns:
            PDF file content as bytes
            
        Raises:
            ExportServiceError: If PDF generation fails
        """
        try:
            # Create a buffer to hold the PDF
            buffer = io.BytesIO()
            
            # Create the PDF document
            doc = SimpleDocTemplate(
                buffer,
                pagesize=letter,
                rightMargin=72,
                leftMargin=72,
                topMargin=72,
                bottomMargin=18
            )
            
            # Container for the 'Flowable' objects
            elements = []
            
            # Add title
            title = metadata.get('title', 'Candidate Match Results Report') if metadata else 'Candidate Match Results Report'
            elements.append(Paragraph(title, self.styles['CustomTitle']))
            elements.append(Spacer(1, 12))
            
            # Add generation date
            date_text = f"Generated on: {datetime.utcnow().strftime('%B %d, %Y at %H:%M UTC')}"
            elements.append(Paragraph(date_text, self.styles['Normal']))
            elements.append(Spacer(1, 20))
            
            # Add job information if provided
            if job_info:
                elements.append(Paragraph('Job Description', self.styles['SectionHeader']))
                
                job_data = [
                    ['Job Title:', job_info.get('title', 'N/A')],
                    ['Company:', job_info.get('company', 'N/A')],
                    ['Job ID:', job_info.get('id', 'N/A')]
                ]
                
                job_table = Table(job_data, colWidths=[2*inch, 4*inch])
                job_table.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#f0f0f0')),
                    ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
                    ('ALIGN', (0, 0), (0, -1), 'RIGHT'),
                    ('ALIGN', (1, 0), (1, -1), 'LEFT'),
                    ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
                    ('FONTNAME', (1, 0), (1, -1), 'Helvetica'),
                    ('FONTSIZE', (0, 0), (-1, -1), 10),
                    ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
                    ('TOPPADDING', (0, 0), (-1, -1), 8),
                    ('GRID', (0, 0), (-1, -1), 0.5, colors.grey)
                ]))
                
                elements.append(job_table)
                elements.append(Spacer(1, 20))
            
            # Add summary statistics
            if match_results:
                elements.append(Paragraph('Summary Statistics', self.styles['SectionHeader']))
                
                total_candidates = len(match_results)
                avg_score = sum(m.get('match_score', 0) for m in match_results) / total_candidates
                strong_matches = sum(1 for m in match_results if m.get('match_score', 0) >= 80)
                good_matches = sum(1 for m in match_results if 60 <= m.get('match_score', 0) < 80)
                
                summary_data = [
                    ['Total Candidates:', str(total_candidates)],
                    ['Average Match Score:', f"{avg_score:.1f}%"],
                    ['Strong Matches (≥80%):', str(strong_matches)],
                    ['Good Matches (60-79%):', str(good_matches)]
                ]
                
                summary_table = Table(summary_data, colWidths=[2.5*inch, 1.5*inch])
                summary_table.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#e6f2ff')),
                    ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
                    ('ALIGN', (0, 0), (0, -1), 'RIGHT'),
                    ('ALIGN', (1, 0), (1, -1), 'LEFT'),
                    ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
                    ('FONTNAME', (1, 0), (1, -1), 'Helvetica'),
                    ('FONTSIZE', (0, 0), (-1, -1), 10),
                    ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
                    ('TOPPADDING', (0, 0), (-1, -1), 8),
                    ('GRID', (0, 0), (-1, -1), 0.5, colors.grey)
                ]))
                
                elements.append(summary_table)
                elements.append(Spacer(1, 20))
            
            # Add match results table
            elements.append(Paragraph('Candidate Rankings', self.styles['SectionHeader']))
            
            if not match_results:
                elements.append(Paragraph('No match results available.', self.styles['Normal']))
            else:
                # Create table data
                table_data = [['Rank', 'Candidate Name', 'Match Score', 'Qualification Level']]
                
                for idx, match in enumerate(match_results, 1):
                    candidate_name = match.get('candidate_name', 'Unknown')
                    match_score = f"{match.get('match_score', 0):.1f}%"
                    qual_level = match.get('qualification_level', 'N/A')
                    
                    table_data.append([str(idx), candidate_name, match_score, qual_level])
                
                # Create table
                results_table = Table(table_data, colWidths=[0.6*inch, 2.5*inch, 1.2*inch, 1.7*inch])
                
                # Style the table
                table_style = [
                    ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#0066cc')),
                    ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                    ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                    ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                    ('FONTSIZE', (0, 0), (-1, 0), 11),
                    ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                    ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                    ('GRID', (0, 0), (-1, -1), 1, colors.black),
                    ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
                    ('FONTSIZE', (0, 1), (-1, -1), 9),
                    ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f9f9f9')])
                ]
                
                results_table.setStyle(TableStyle(table_style))
                elements.append(results_table)
            
            # Build PDF
            doc.build(elements)
            
            # Get the value of the BytesIO buffer
            pdf_content = buffer.getvalue()
            buffer.close()
            
            return pdf_content
            
        except Exception as e:
            raise ExportServiceError(
                f"Failed to generate PDF report: {str(e)}",
                details={'error_type': type(e).__name__}
            )
    
    def generate_matches_csv(
        self,
        match_results: List[Dict[str, Any]],
        include_skills: bool = True
    ) -> str:
        """
        Generate a CSV export for match results.
        
        Args:
            match_results: List of match result dictionaries
            include_skills: Whether to include matched skills in export
            
        Returns:
            CSV content as string
            
        Raises:
            ExportServiceError: If CSV generation fails
        """
        try:
            # Create a string buffer
            output = io.StringIO()
            
            # Define CSV headers
            headers = [
                'Rank',
                'Candidate Name',
                'Resume ID',
                'Match Score (%)',
                'Skill Overlap (%)',
                'Qualification Level',
                'Created At'
            ]
            
            if include_skills:
                headers.extend(['Matched Skills', 'Missing Skills'])
            
            # Create CSV writer
            writer = csv.writer(output)
            writer.writerow(headers)
            
            # Write data rows
            for idx, match in enumerate(match_results, 1):
                row = [
                    idx,
                    match.get('candidate_name', 'Unknown'),
                    match.get('resume_id', ''),
                    f"{match.get('match_score', 0):.2f}",
                    f"{match.get('skill_overlap_percentage', 0):.2f}",
                    match.get('qualification_level', 'N/A'),
                    match.get('created_at', '')
                ]
                
                if include_skills:
                    # Format skills as comma-separated lists
                    matched_skills = match.get('matched_skills', [])
                    missing_skills = match.get('missing_skills', [])
                    
                    if isinstance(matched_skills, list):
                        matched_str = ', '.join([
                            s.get('name', s) if isinstance(s, dict) else str(s)
                            for s in matched_skills
                        ])
                    else:
                        matched_str = ''
                    
                    if isinstance(missing_skills, list):
                        missing_str = ', '.join([
                            s.get('name', s) if isinstance(s, dict) else str(s)
                            for s in missing_skills
                        ])
                    else:
                        missing_str = ''
                    
                    row.extend([matched_str, missing_str])
                
                writer.writerow(row)
            
            # Get CSV content
            csv_content = output.getvalue()
            output.close()
            
            return csv_content
            
        except Exception as e:
            raise ExportServiceError(
                f"Failed to generate CSV export: {str(e)}",
                details={'error_type': type(e).__name__}
            )
    
    def generate_analytics_pdf(
        self,
        analytics_data: Dict[str, Any],
        metadata: Optional[Dict[str, Any]] = None
    ) -> bytes:
        """
        Generate a PDF report for analytics data.
        
        Args:
            analytics_data: Dictionary containing analytics information
            metadata: Optional metadata (title, date range, etc.)
            
        Returns:
            PDF file content as bytes
            
        Raises:
            ExportServiceError: If PDF generation fails
        """
        try:
            # Create a buffer to hold the PDF
            buffer = io.BytesIO()
            
            # Create the PDF document
            doc = SimpleDocTemplate(
                buffer,
                pagesize=letter,
                rightMargin=72,
                leftMargin=72,
                topMargin=72,
                bottomMargin=18
            )
            
            # Container for the 'Flowable' objects
            elements = []
            
            # Add title
            title = metadata.get('title', 'Analytics Report') if metadata else 'Analytics Report'
            elements.append(Paragraph(title, self.styles['CustomTitle']))
            elements.append(Spacer(1, 12))
            
            # Add generation date
            date_text = f"Generated on: {datetime.utcnow().strftime('%B %d, %Y at %H:%M UTC')}"
            elements.append(Paragraph(date_text, self.styles['Normal']))
            elements.append(Spacer(1, 20))
            
            # Add date range if provided
            if metadata and ('start_date' in metadata or 'end_date' in metadata):
                date_range = f"Date Range: {metadata.get('start_date', 'N/A')} to {metadata.get('end_date', 'N/A')}"
                elements.append(Paragraph(date_range, self.styles['Normal']))
                elements.append(Spacer(1, 20))
            
            # Add top skills section
            if 'top_skills' in analytics_data:
                elements.append(Paragraph('Top Skills', self.styles['SectionHeader']))
                
                skills = analytics_data['top_skills']
                if skills:
                    skill_data = [['Rank', 'Skill Name', 'Frequency', 'Percentage']]
                    
                    for idx, skill in enumerate(skills[:20], 1):  # Limit to top 20
                        skill_data.append([
                            str(idx),
                            skill.get('skill_name', 'Unknown'),
                            str(skill.get('count', 0)),
                            f"{skill.get('percentage', 0):.1f}%"
                        ])
                    
                    skill_table = Table(skill_data, colWidths=[0.6*inch, 2.5*inch, 1.2*inch, 1.2*inch])
                    skill_table.setStyle(TableStyle([
                        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#0066cc')),
                        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                        ('FONTSIZE', (0, 0), (-1, 0), 11),
                        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                        ('GRID', (0, 0), (-1, -1), 1, colors.black),
                        ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
                        ('FONTSIZE', (0, 1), (-1, -1), 9),
                        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f9f9f9')])
                    ]))
                    
                    elements.append(skill_table)
                else:
                    elements.append(Paragraph('No skill data available.', self.styles['Normal']))
                
                elements.append(Spacer(1, 20))
            
            # Add candidate statistics section
            if 'candidate_stats' in analytics_data:
                elements.append(Paragraph('Candidate Statistics', self.styles['SectionHeader']))
                
                stats = analytics_data['candidate_stats']
                stats_data = [
                    ['Total Resumes Processed:', str(stats.get('total_resumes', 0))],
                    ['Total Match Results:', str(stats.get('total_matches', 0))],
                    ['Average Match Score:', f"{stats.get('average_match_score', 0):.1f}%"],
                    ['Unique Skills Identified:', str(stats.get('unique_skills', 0))],
                    ['Average Skills per Resume:', f"{stats.get('avg_skills_per_resume', 0):.1f}"]
                ]
                
                stats_table = Table(stats_data, colWidths=[2.5*inch, 2*inch])
                stats_table.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#e6f2ff')),
                    ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
                    ('ALIGN', (0, 0), (0, -1), 'RIGHT'),
                    ('ALIGN', (1, 0), (1, -1), 'LEFT'),
                    ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
                    ('FONTNAME', (1, 0), (1, -1), 'Helvetica'),
                    ('FONTSIZE', (0, 0), (-1, -1), 10),
                    ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
                    ('TOPPADDING', (0, 0), (-1, -1), 8),
                    ('GRID', (0, 0), (-1, -1), 0.5, colors.grey)
                ]))
                
                elements.append(stats_table)
                elements.append(Spacer(1, 20))
            
            # Add match score distribution section
            if 'match_distribution' in analytics_data:
                elements.append(Paragraph('Match Score Distribution', self.styles['SectionHeader']))
                
                distribution = analytics_data['match_distribution']
                if distribution:
                    dist_data = [['Score Range', 'Count', 'Percentage']]
                    
                    for bucket in distribution:
                        dist_data.append([
                            bucket.get('range', 'N/A'),
                            str(bucket.get('count', 0)),
                            f"{bucket.get('percentage', 0):.1f}%"
                        ])
                    
                    dist_table = Table(dist_data, colWidths=[2*inch, 1.5*inch, 1.5*inch])
                    dist_table.setStyle(TableStyle([
                        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#0066cc')),
                        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                        ('FONTSIZE', (0, 0), (-1, 0), 11),
                        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                        ('GRID', (0, 0), (-1, -1), 1, colors.black),
                        ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
                        ('FONTSIZE', (0, 1), (-1, -1), 9),
                        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f9f9f9')])
                    ]))
                    
                    elements.append(dist_table)
                else:
                    elements.append(Paragraph('No distribution data available.', self.styles['Normal']))
            
            # Build PDF
            doc.build(elements)
            
            # Get the value of the BytesIO buffer
            pdf_content = buffer.getvalue()
            buffer.close()
            
            return pdf_content
            
        except Exception as e:
            raise ExportServiceError(
                f"Failed to generate analytics PDF report: {str(e)}",
                details={'error_type': type(e).__name__}
            )
