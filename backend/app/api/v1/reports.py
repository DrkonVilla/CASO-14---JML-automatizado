import os
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from app.database import get_db
from app.schemas.reports import ReportGenerationRequest, ReportResponse
from app.models.governance import ReportHistory
from app.services.report_generator import ReportGenerator
from app.services.audit_service import AuditService
from app.api.deps import get_current_user
from app.models.auth import User

router = APIRouter()

@router.post("/generate", response_model=ReportResponse)
def generate_report(
    req: ReportGenerationRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    try:
        report = ReportGenerator.generate_report(
            db=db,
            report_type=req.report_type,
            file_format=req.file_format,
            generated_by=current_user.full_name or current_user.username,
            title=req.title,
            parameters=req.parameters
        )
        AuditService.log_action(
            db=db,
            action="GENERATE_REPORT",
            resource="REPORTS",
            user=current_user,
            resource_id=report.id,
            details={"type": req.report_type, "format": req.file_format}
        )
        report_dict = ReportResponse.model_validate(report).model_dump()
        report_dict["download_url"] = f"/api/v1/reports/download/{report.id}"
        return report_dict
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error generando reporte: {str(e)}"
        )

@router.get("/history", response_model=List[ReportResponse])
def get_report_history(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    reports = db.query(ReportHistory).order_by(ReportHistory.created_at.desc()).all()
    results = []
    for r in reports:
        item = ReportResponse.model_validate(r).model_dump()
        item["download_url"] = f"/api/v1/reports/download/{r.id}"
        results.append(item)
    return results

@router.get("/download/{report_id}")
def download_report(
    report_id: str,
    token: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    report = db.query(ReportHistory).filter(ReportHistory.id == report_id).first()
    if not report:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Registro de reporte no encontrado")

    if not os.path.exists(report.file_path):
        # Auto-regenerar dinámicamente si el archivo temporal en disco no existe
        try:
            format_lower = report.file_format.lower()
            data = ReportGenerator._collect_data(db, report.report_type)
            os.makedirs(os.path.dirname(report.file_path), exist_ok=True)
            if format_lower == "pdf":
                ReportGenerator._build_pdf(report.file_path, report.report_title, data, report.generated_by)
            elif format_lower == "docx":
                ReportGenerator._build_docx(report.file_path, report.report_title, data, report.generated_by)
            elif format_lower == "xlsx":
                ReportGenerator._build_xlsx(report.file_path, report.report_title, data, report.generated_by)
        except Exception as e:
            raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"No se pudo regenerar el archivo: {str(e)}")

    media_types = {
        "PDF": "application/pdf",
        "DOCX": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        "XLSX": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    }
    media_type = media_types.get(report.file_format.upper(), "application/octet-stream")
    ext = report.file_format.lower()
    clean_title = "".join(c if c.isalnum() or c in ("-", "_") else "_" for c in report.report_title)
    filename = f"{clean_title}.{ext}"

    return FileResponse(
        path=report.file_path,
        media_type=media_type,
        filename=filename
    )

