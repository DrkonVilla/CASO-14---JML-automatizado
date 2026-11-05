def test_reconciliation_detects_orphans_and_zombies(client, admin_headers):
    resp = client.post("/api/v1/provisioning/reconcile", headers=admin_headers)
    assert resp.status_code == 200
    data = resp.json()
    assert "orphan_accounts_count" in data
    assert "zombie_accounts_count" in data
    assert data["orphan_accounts_count"] >= 1
    # Check that the orphan account seeded is found
    orphan_identifiers = [o["account_identifier"] for o in data["orphans"]]
    assert "consultor.externo.antiguo@corp.local" in orphan_identifiers

