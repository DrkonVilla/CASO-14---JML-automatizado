import os
import uuid
from datetime import datetime
from typing import Dict, Any, List
from sqlalchemy.orm import Session

from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle

from docx import Document
from docx.shared import Inches, Pt, RGBColor
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side

from app.models.hr import Employee, HREvent
from app.models.provisioning import Account, ConnectedSystem, WorkflowExecution
from app.models.governance import ReportHistory
from app.models.incidents import SecurityIncident
from app.services.reconciliation_service import ReconciliationService

REPORTS_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "generated_reports"))
os.makedirs(REPORTS_DIR, exist_ok=True)

class ReportGenerator:
    @staticmethod
    def generate_report(
        db: Session,
        report_type: str,
        file_format: str,
        generated_by: str = "Admin",
        title: str = None,
        parameters: Dict[str, Any] = None
    ) -> ReportHistory:
        format_lower = file_format.lower()
        if not title:
            title = f"Reporte {report_type} - {datetime.utcnow().strftime('%Y-%m-%d %H:%M')}"

        filename = f"{report_type.lower()}_{uuid.uuid4().hex[:8]}.{format_lower}"
        file_path = os.path.join(REPORTS_DIR, filename)

        # Collect data
        data = ReportGenerator._collect_data(db, report_type)

        if format_lower == "pdf":
            ReportGenerator._build_pdf(file_path, title, data, generated_by)
        elif format_lower == "docx":
            ReportGenerator._build_docx(file_path, title, data, generated_by)
        elif format_lower == "xlsx":
            ReportGenerator._build_xlsx(file_path, title, data, generated_by)
        else:
            raise ValueError(f"Formato no soportado: {file_format}")

        file_size = os.path.getsize(file_path) if os.path.exists(file_path) else 0

        report_record = ReportHistory(
            report_title=title,
            report_type=report_type,
            file_format=file_format.upper(),
            file_path=file_path,
            file_size_bytes=file_size,
            generated_by=generated_by,
            parameters=parameters,
            created_at=datetime.utcnow()
        )
        db.add(report_record)
        db.commit()
        db.refresh(report_record)
        return report_record

    @staticmethod
    def _collect_data(db: Session, report_type: str) -> Dict[str, Any]:
        total_employees = db.query(Employee).count()
        active_employees = db.query(Employee).filter(Employee.status == "ACTIVE").count()
        terminated_employees = db.query(Employee).filter(Employee.status == "TERMINATED").count()
        
        total_accounts = db.query(Account).count()
        active_accounts = db.query(Account).filter(Account.status == "ACTIVE").count()
        suspended_accounts = db.query(Account).filter(Account.status == "SUSPENDED").count()

        total_joiners = db.query(HREvent).filter(HREvent.event_type == "JOINER").count()
        total_movers = db.query(HREvent).filter(HREvent.event_type == "MOVER").count()
        total_leavers = db.query(HREvent).filter(HREvent.event_type == "LEAVER").count()

        reconciliation = ReconciliationService.run_reconciliation(db)
        recent_incidents = db.query(SecurityIncident).order_by(SecurityIncident.created_at.desc()).limit(5).all()

        return {
            "metrics": {
                "Total Colaboradores": total_employees,
                "Colaboradores Activos": active_employees,
                "Colaboradores Desvinculados": terminated_employees,
                "Total Cuentas Gestionadas": total_accounts,
                "Cuentas Activas": active_accounts,
                "Cuentas Deshabilitadas": suspended_accounts,
                "Altas (Joiners) Procesadas": total_joiners,
                "Cambios (Movers) Procesados": total_movers,
                "Bajas (Leavers) Procesadas": total_leavers,
                "Cuentas Huérfanas": reconciliation["orphan_accounts_count"],
                "Cuentas Zombi Detectadas": reconciliation["zombie_accounts_count"],
                "Accesos Residuales Detectados": reconciliation["residual_access_count"],
                "Ahorro Operativo Estimado (horas)": total_joiners + total_movers + total_leavers
            },
            "reconciliation": reconciliation,
            "incidents": [
                {"number": inc.incident_number, "title": inc.title, "severity": inc.severity, "status": inc.status}
                for inc in recent_incidents
            ]
        }

    @staticmethod
    def _build_pdf(file_path: str, title: str, data: Dict[str, Any], generated_by: str):
        doc = SimpleDocTemplate(file_path, pagesize=letter, rightMargin=36, leftMargin=36, topMargin=36, bottomMargin=36)
        styles = getSampleStyleSheet()
        elements = []

        title_style = ParagraphStyle(
            'TitleStyle',
            parent=styles['Heading1'],
            fontSize=18,
            textColor=colors.HexColor('#0f172a'),
            spaceAfter=12
        )
        subtitle_style = ParagraphStyle(
            'SubTitleStyle',
            parent=styles['Normal'],
            fontSize=10,
            textColor=colors.HexColor('#475569'),
            spaceAfter=20
        )

        elements.append(Paragraph(f"<b>JML Security Automation Platform</b>", title_style))
        elements.append(Paragraph(f"{title} | Generado por: {generated_by} | Fecha: {datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S UTC')}", subtitle_style))
        elements.append(Spacer(1, 10))

        # Metrics Table
        elements.append(Paragraph("<b>1. Resumen Ejecutivo de Métricas JML</b>", styles['Heading2']))
        elements.append(Spacer(1, 6))

        table_data = [["Indicador / Métrica", "Valor"]]
        for k, v in data["metrics"].items():
            table_data.append([k, str(v)])

        t = Table(table_data, colWidths=[350, 150])
        t.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1e293b')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('ALIGN', (1, 0), (1, -1), 'RIGHT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 6),
            ('BACKGROUND', (0, 1), (-1, -1), colors.HexColor('#f8fafc')),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#cbd5e1')),
        ]))
        elements.append(t)
        elements.append(Spacer(1, 20))

        # Incidents Table
        elements.append(Paragraph("<b>2. Incidencias de Ciberseguridad Recientes</b>", styles['Heading2']))
        elements.append(Spacer(1, 6))
        if data["incidents"]:
            inc_data = [["Código", "Título", "Severidad", "Estado"]]
            for inc in data["incidents"]:
                inc_data.append([inc["number"], inc["title"][:40], inc["severity"], inc["status"]])
            t_inc = Table(inc_data, colWidths=[90, 260, 80, 70])
            t_inc.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#334155')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#cbd5e1')),
            ]))
            elements.append(t_inc)
        else:
            elements.append(Paragraph("Sin incidencias activas registradas.", styles['Normal']))

        doc.build(elements)

    @staticmethod
    def _build_docx(file_path: str, title: str, data: Dict[str, Any], generated_by: str):
        doc = Document()
        doc.add_heading('JML Security Automation Platform', level=0)
        p = doc.add_paragraph()
        p.add_run(f'{title}\nGenerado por: {generated_by} | Fecha: {datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S UTC")}\n').italic = True

        doc.add_heading('1. Resumen Ejecutivo de Métricas JML', level=1)
        table = doc.add_table(rows=1, cols=2)
        table.style = 'Light Shading Accent 1'
        hdr_cells = table.rows[0].cells
        hdr_cells[0].text = 'Indicador / Métrica'
        hdr_cells[1].text = 'Valor'

        for k, v in data["metrics"].items():
            row_cells = table.add_row().cells
            row_cells[0].text = k
            row_cells[1].text = str(v)

        doc.add_heading('2. Incidencias de Ciberseguridad Recientes', level=1)
        inc_table = doc.add_table(rows=1, cols=4)
        inc_table.style = 'Light Shading Accent 1'
        i_hdr = inc_table.rows[0].cells
        i_hdr[0].text = 'Código'
        i_hdr[1].text = 'Título'
        i_hdr[2].text = 'Severidad'
        i_hdr[3].text = 'Estado'

        for inc in data["incidents"]:
            r = inc_table.add_row().cells
            r[0].text = inc["number"]
            r[1].text = inc["title"]
            r[2].text = inc["severity"]
            r[3].text = inc["status"]

        doc.save(file_path)

    @staticmethod
    def _build_xlsx(file_path: str, title: str, data: Dict[str, Any], generated_by: str):
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Métricas JML"

        header_font = Font(name="Calibri", size=14, bold=True, color="1E293B")
        ws.append([f"JML Security Platform - {title}"])
        ws["A1"].font = header_font
        ws.append([f"Generado por: {generated_by}", f"Fecha: {datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S')}"])
        ws.append([])

        col_header_fill = PatternFill(start_color="1E293B", end_color="1E293B", fill_type="solid")
        col_header_font = Font(name="Calibri", size=11, bold=True, color="FFFFFF")

        ws.append(["Métrica / Indicador", "Valor Registrado"])
        for col_idx in [1, 2]:
            cell = ws.cell(row=4, column=col_idx)
            cell.fill = col_header_fill
            cell.font = col_header_font

        row_idx = 5
        for k, v in data["metrics"].items():
            ws.append([k, v])
            row_idx += 1

        # Second Sheet: Incidencias
        ws_inc = wb.create_sheet(title="Incidencias")
        ws_inc.append(["Código", "Título", "Severidad", "Estado"])
        for col_idx in range(1, 5):
            cell = ws_inc.cell(row=1, column=col_idx)
            cell.fill = col_header_fill
            cell.font = col_header_font

        for inc in data["incidents"]:
            ws_inc.append([inc["number"], inc["title"], inc["severity"], inc["status"]])

        # Adjust column widths
        for sheet in [ws, ws_inc]:
            for col in sheet.columns:
                max_len = max(len(str(cell.value or '')) for cell in col)
                sheet.column_dimensions[col[0].column_letter].width = max(max_len + 3, 15)

        wb.save(file_path)

