"""Weekly PDF report generator for LifeOps AI using ReportLab."""

import os
from datetime import datetime, date, timedelta
from pathlib import Path
from typing import Dict, Any, Optional

from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable
from reportlab.lib.units import inch

from database.db import get_connection
from database.repositories import TaskRepository, ToolLogRepository

DEFAULT_REPORT_DIR = "reports"


def generate_weekly_report(session_id: Optional[str] = None,
                           output_dir: Optional[str] = None,
                           db_path: Optional[str] = None) -> Dict[str, Any]:
    """
    Generates a professional downloadable PDF report summarizing:
    - Executive summary & metrics
    - Pending and in-progress tasks
    - Overdue tasks requiring immediate attention
    - Completed tasks
    - Upcoming deadlines within the next 7 days
    """
    reports_folder = Path(output_dir or DEFAULT_REPORT_DIR)
    reports_folder.mkdir(parents=True, exist_ok=True)

    timestamp_str = datetime.now().strftime("%Y%m%d_%H%M%S")
    pdf_filename = f"LifeOps_Weekly_Report_{timestamp_str}.pdf"
    pdf_path = str((reports_folder / pdf_filename).resolve())

    conn = get_connection(db_path)
    try:
        task_repo = TaskRepository(conn)
        log_repo = ToolLogRepository(conn)

        metrics = task_repo.get_dashboard_metrics()
        all_tasks = task_repo.list_tasks()

        pending_tasks = [t for t in all_tasks if t.status == "Pending"]
        in_progress_tasks = [t for t in all_tasks if t.status == "In Progress"]
        completed_tasks = [t for t in all_tasks if t.status == "Completed"]
        overdue_tasks = [t for t in all_tasks if t.due_date < date.today().isoformat() and t.status != "Completed"]
        upcoming_tasks = [t for t in all_tasks if date.today().isoformat() <= t.due_date <= (date.today() + timedelta(days=7)).isoformat() and t.status != "Completed"]

        # Build ReportLab Document
        doc = SimpleDocTemplate(
            pdf_path,
            pagesize=letter,
            rightMargin=36,
            leftMargin=36,
            topMargin=36,
            bottomMargin=36
        )

        styles = getSampleStyleSheet()
        title_style = ParagraphStyle(
            "ReportTitle",
            parent=styles["Heading1"],
            fontSize=22,
            leading=26,
            textColor=colors.HexColor("#1E3A8A"),
            spaceAfter=6
        )
        subtitle_style = ParagraphStyle(
            "ReportSubtitle",
            parent=styles["Normal"],
            fontSize=10,
            textColor=colors.HexColor("#4B5563"),
            spaceAfter=12
        )
        section_style = ParagraphStyle(
            "SectionHeader",
            parent=styles["Heading2"],
            fontSize=14,
            leading=18,
            textColor=colors.HexColor("#1E40AF"),
            spaceBefore=12,
            spaceAfter=6
        )
        body_style = ParagraphStyle(
            "Body",
            parent=styles["Normal"],
            fontSize=9,
            leading=12,
            textColor=colors.HexColor("#1F2937")
        )
        table_header_style = ParagraphStyle(
            "TableHeader",
            parent=styles["Normal"],
            fontSize=9,
            leading=11,
            fontName="Helvetica-Bold",
            textColor=colors.white
        )

        story = []

        # Header Title
        story.append(Paragraph("LifeOps AI – Personal Administration Report", title_style))
        story.append(Paragraph(f"Generated on {datetime.now().strftime('%B %d, %Y at %I:%M %p')} | Status: Live Database Snapshot", subtitle_style))
        story.append(HRFlowable(width="100%", thickness=1.5, color=colors.HexColor("#3B82F6"), spaceAfter=14))

        # Metrics Summary Cards Table
        metric_data = [
            [
                Paragraph("<b>Total Tasks</b>", body_style),
                Paragraph("<b>Pending</b>", body_style),
                Paragraph("<b>Overdue</b>", body_style),
                Paragraph("<b>Completed</b>", body_style),
                Paragraph("<b>Indexed Docs</b>", body_style)
            ],
            [
                Paragraph(f"<font size=14 color='#1E3A8A'><b>{metrics['total_tasks']}</b></font>", body_style),
                Paragraph(f"<font size=14 color='#D97706'><b>{metrics['pending_tasks']}</b></font>", body_style),
                Paragraph(f"<font size=14 color='#DC2626'><b>{metrics['overdue_tasks']}</b></font>", body_style),
                Paragraph(f"<font size=14 color='#059669'><b>{metrics['completed_tasks']}</b></font>", body_style),
                Paragraph(f"<font size=14 color='#4F46E5'><b>{metrics['indexed_documents']}</b></font>", body_style)
            ]
        ]
        metric_table = Table(metric_data, colWidths=[105, 105, 105, 105, 115])
        metric_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor("#F3F4F6")),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#D1D5DB")),
            ('TOPPADDING', (0, 0), (-1, -1), 6),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
        ]))
        story.append(metric_table)
        story.append(Spacer(1, 14))

        # Overdue Tasks Section (if any)
        if overdue_tasks:
            story.append(Paragraph("⚠️ Overdue Tasks (Action Required)", section_style))
            overdue_data = [
                [Paragraph("ID", table_header_style), Paragraph("Title", table_header_style), Paragraph("Due Date", table_header_style), Paragraph("Priority", table_header_style)]
            ]
            for t in overdue_tasks:
                overdue_data.append([
                    Paragraph(f"#{t.id}", body_style),
                    Paragraph(t.title, body_style),
                    Paragraph(t.due_date, body_style),
                    Paragraph(f"<font color='red'><b>{t.priority}</b></font>", body_style)
                ])
            ot_table = Table(overdue_data, colWidths=[40, 310, 100, 90])
            ot_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#DC2626")),
                ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#FCA5A5")),
                ('TOPPADDING', (0, 0), (-1, -1), 4),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
            ]))
            story.append(ot_table)
            story.append(Spacer(1, 10))

        # Active Pending & In-Progress Tasks
        story.append(Paragraph("📋 Active Pending & In-Progress Tasks", section_style))
        active_list = pending_tasks + in_progress_tasks
        if active_list:
            active_data = [
                [Paragraph("ID", table_header_style), Paragraph("Task Title", table_header_style), Paragraph("Due Date", table_header_style), Paragraph("Priority", table_header_style), Paragraph("Status", table_header_style)]
            ]
            for t in active_list:
                active_data.append([
                    Paragraph(f"#{t.id}", body_style),
                    Paragraph(t.title, body_style),
                    Paragraph(t.due_date, body_style),
                    Paragraph(t.priority, body_style),
                    Paragraph(t.status, body_style)
                ])
            act_table = Table(active_data, colWidths=[35, 275, 85, 75, 70])
            act_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#2563EB")),
                ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor("#F9FAFB")]),
                ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#E5E7EB")),
                ('TOPPADDING', (0, 0), (-1, -1), 4),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
            ]))
            story.append(act_table)
        else:
            story.append(Paragraph("No pending tasks. You are all caught up!", body_style))

        story.append(Spacer(1, 10))

        # Completed Tasks Section
        story.append(Paragraph("✅ Completed Tasks", section_style))
        if completed_tasks:
            comp_data = [
                [Paragraph("ID", table_header_style), Paragraph("Task Title", table_header_style), Paragraph("Due Date", table_header_style), Paragraph("Completed", table_header_style)]
            ]
            for t in completed_tasks:
                comp_data.append([
                    Paragraph(f"#{t.id}", body_style),
                    Paragraph(t.title, body_style),
                    Paragraph(t.due_date, body_style),
                    Paragraph("Done", body_style)
                ])
            comp_table = Table(comp_data, colWidths=[35, 345, 90, 70])
            comp_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#059669")),
                ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor("#F0FDF4")]),
                ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#D1FAE5")),
                ('TOPPADDING', (0, 0), (-1, -1), 4),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
            ]))
            story.append(comp_table)
        else:
            story.append(Paragraph("No completed tasks logged yet.", body_style))

        # Build PDF file
        doc.build(story)

        log_repo.log(
            tool_name="generate_weekly_report",
            input_summary="Generating PDF report",
            output_summary=f"Created {pdf_filename}",
            status="Success",
            session_id=session_id
        )

        return {
            "success": True,
            "filename": pdf_filename,
            "file_path": pdf_path,
            "total_tasks": metrics["total_tasks"],
            "pending_count": len(active_list),
            "completed_count": len(completed_tasks),
            "overdue_count": len(overdue_tasks),
            "message": f"Weekly report PDF generated successfully: {pdf_filename}"
        }
    except Exception as e:
        return {"success": False, "error": f"Failed to generate PDF report: {str(e)}"}
    finally:
        conn.close()
