import os

def test_generate_and_download_pdf_report(client, admin_headers):
    # 1. Generate PDF
    gen_resp = client.post("/api/v1/reports/generate", headers=admin_headers, json={
        "report_type": "JML_EXECUTIVE",
        "file_format": "PDF",
        "title": "Informe Ejecutivo de Auditoría JML"
    })
    assert gen_resp.status_code == 200
    report_data = gen_resp.json()
    assert report_data["file_format"] == "PDF"
    assert report_data["file_size_bytes"] > 0
    report_id = report_data["id"]

    # 2. Download PDF
    down_resp = client.get(f"/api/v1/reports/download/{report_id}", headers=admin_headers)
    assert down_resp.status_code == 200
    assert down_resp.headers["content-type"] == "application/pdf"
    assert len(down_resp.content) > 100

def test_generate_docx_and_xlsx_reports(client, admin_headers):
    # DOCX
    docx_resp = client.post("/api/v1/reports/generate", headers=admin_headers, json={
        "report_type": "ORPHAN_ACCOUNTS",
        "file_format": "DOCX",
        "title": "Reporte de Cuentas Huérfanas y Accesos Residuales"
    })
    assert docx_resp.status_code == 200
    assert docx_resp.json()["file_format"] == "DOCX"

    # XLSX
    xlsx_resp = client.post("/api/v1/reports/generate", headers=admin_headers, json={
        "report_type": "SLA_METRICS",
        "file_format": "XLSX",
        "title": "Métricas Operacionales y Ahorro Estimado"
    })
    assert xlsx_resp.status_code == 200
    assert xlsx_resp.json()["file_format"] == "XLSX"

