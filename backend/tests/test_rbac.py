def test_hr_analyst_cannot_create_user(client, hr_headers):
    # Only Superadministrador and Administrador IAM can create users
    response = client.post("/api/v1/users/", headers=hr_headers, json={
        "username": "rogue_user",
        "email": "rogue@corp.local",
        "full_name": "Rogue User",
        "password": "Password123!"
    })
    assert response.status_code == 403
    assert "Acceso restringido" in response.json()["detail"]

def test_admin_can_list_users(client, admin_headers):
    response = client.get("/api/v1/users/", headers=admin_headers)
    assert response.status_code == 200
    users = response.json()
    assert len(users) >= 4

