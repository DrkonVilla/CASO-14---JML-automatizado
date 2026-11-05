import json
import psycopg2

def sync():
    conn = psycopg2.connect("postgresql://jml_admin:generate_a_secure_password_here_16chars_min@localhost:5433/jmldb")
    cur = conn.cursor()

    workflows = [
        ("n8n/workflows/01_joiner_workflow.json", "7yfVots9MKe7mR7l", "jml-joiner"),
        ("n8n/workflows/02_mover_workflow.json", "cQqcQALQlUABioLu", "jml-mover"),
        ("n8n/workflows/03_leaver_workflow.json", "HQbTkqSFAZrJT0vk", "jml-leaver")
    ]

    for file_path, wf_id, webhook_path in workflows:
        with open(file_path, "r", encoding="utf-8") as f:
            data = json.load(f)

        nodes_json = json.dumps(data["nodes"])
        connections_json = json.dumps(data["connections"])
        name = data.get("name", wf_id)

        # Update workflow_entity
        cur.execute("""
            UPDATE n8n.workflow_entity
            SET nodes = %s::json, connections = %s::json, name = %s, active = true
            WHERE id = %s
        """, (nodes_json, connections_json, name, wf_id))

        # Update workflow_history so published versions also get updated nodes & connections
        cur.execute("""
            UPDATE n8n.workflow_history
            SET nodes = %s::json, connections = %s::json
            WHERE "workflowId" = %s
        """, (nodes_json, connections_json, wf_id))

        # Update webhook_entity
        cur.execute("""
            UPDATE n8n.webhook_entity
            SET "webhookPath" = %s
            WHERE "workflowId" = %s
        """, (webhook_path, wf_id))
        print(f"Synced {wf_id} ({webhook_path})")

    conn.commit()
    cur.close()
    conn.close()
    print("All workflows successfully synchronized in PostgreSQL n8n schema.")

if __name__ == "__main__":
    sync()
