def test_approval_request_lifecycle(client, hr_headers, admin_headers):
    # 1. Create approval request by HR
    create_resp = client.post("/api/v1/approvals/", headers=hr_headers, json={
        "request_type": "PRIVILEGED_ACCESS",
        "title": "Solicitud de Acceso Administrador Global para Auditoría",
        "justification": "Auditoría de cumplimiento anual requiere rol temporal de lectura en Entra ID"
    })
    assert create_resp.status_code == 200
    app_data = create_resp.json()
    app_id = app_data["id"]
    assert app_data["status"] == "PENDING"

    # 2. Prevent self-approval (if requester tries to approve)
    self_app_resp = client.post(f"/api/v1/approvals/{app_id}/decision", headers=hr_headers, json={
        "decision": "APPROVED",
        "reason": "Me autoapruebo"
    })
    assert self_app_resp.status_code == 403
    assert "Segregación de Funciones" in self_app_resp.json()["detail"]

    # 3. Authorized approver decides
    dec_resp = client.post(f"/api/v1/approvals/{app_id}/decision", headers=admin_headers, json={
        "decision": "APPROVED",
        "reason": "Aprobado conforme al ticket de cambio CHG-4012"
    })
    assert dec_resp.status_code == 200
    assert dec_resp.json()["status"] == "APPROVED"

