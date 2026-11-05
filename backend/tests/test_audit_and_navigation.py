def test_module_navigation_tracking(client, admin_headers):
    # Test ENTER module
    resp_enter = client.post("/api/v1/audit/navigation", headers=admin_headers, json={
        "module_name": "dashboard",
        "action": "ENTER",
        "duration_seconds": 0
    })
    assert resp_enter.status_code == 200
    assert resp_enter.json()["module_name"] == "dashboard"
    assert resp_enter.json()["action"] == "ENTER"

    # Test EXIT module
    resp_exit = client.post("/api/v1/audit/navigation", headers=admin_headers, json={
        "module_name": "dashboard",
        "action": "EXIT",
        "duration_seconds": 45
    })
    assert resp_exit.status_code == 200
    assert resp_exit.json()["duration_seconds"] == 45

    # Check audit logs list
    logs_resp = client.get("/api/v1/audit/logs", headers=admin_headers)
    assert logs_resp.status_code == 200
    assert len(logs_resp.json()) >= 1

