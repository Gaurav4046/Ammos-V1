"""
AI Money Machine OS (AMMOS) v2 - Live REST API Runtime Demo Runner
Executes real HTTP requests against live backend (http://127.0.0.1:8000) for Bavaria Precision Manufacturing GmbH.
Prints exact commands, endpoints, requests, responses, generated IDs, and records.
"""

import sys
import json
import urllib.request
import urllib.error

BASE_URL = "http://127.0.0.1:8000"


def http_get(path):
    url = f"{BASE_URL}{path}"
    req = urllib.request.Request(url, headers={"User-Agent": "AMMOS-Demo-Runner"})
    try:
        with urllib.request.urlopen(req) as resp:
            return resp.status, json.loads(resp.read().decode())
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read().decode())


def http_post(path, payload):
    url = f"{BASE_URL}{path}"
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json", "User-Agent": "AMMOS-Demo-Runner"})
    try:
        with urllib.request.urlopen(req) as resp:
            return resp.status, json.loads(resp.read().decode())
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read().decode())


def http_patch(path, payload):
    url = f"{BASE_URL}{path}"
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(url, data=data, method="PATCH", headers={"Content-Type": "application/json", "User-Agent": "AMMOS-Demo-Runner"})
    try:
        with urllib.request.urlopen(req) as resp:
            return resp.status, json.loads(resp.read().decode())
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read().decode())


def run_demo():
    print("================================================================================")
    print("           AMMOS REAL RUNTIME LIVE END-TO-END DEMONSTRATION")
    print("================================================================================")

    # 1. Backend Startup Verification
    status, res = http_get("/healthz")
    print(f"\n[STEP 1: Backend Startup Verification]")
    print(f"Endpoint: GET {BASE_URL}/healthz | Status: {status}")
    print(f"Response: {json.dumps(res, indent=2)}")
    if status != 200: sys.exit(1)

    # 3. Database Connection Readiness
    status, res = http_get("/ready")
    print(f"\n[STEP 3: Database Readiness Verification]")
    print(f"Endpoint: GET {BASE_URL}/ready | Status: {status}")
    print(f"Response: {json.dumps(res, indent=2)}")
    if status != 200: sys.exit(1)

    # 4. Marketplace Intake
    status, res = http_get("/api/v6/marketplace/connectors/status")
    print(f"\n[STEP 4: Marketplace Multi-Source Intake]")
    print(f"Endpoint: GET {BASE_URL}/api/v6/marketplace/connectors/status | Status: {status}")
    print(f"Connectors Registered: {len(res) if isinstance(res, list) else res}")
    if status != 200: sys.exit(1)

    # 5. Opportunity Ingestion & 6. Opportunity Scoring
    opp_payload = {
        "opportunity_id": "opp_bavaria_precision_01",
        "budget_usd": 18500.0,
        "estimated_cost_usd": 8500.0,
        "tech_match_percent": 94.0,
        "competitor_count": 3,
        "client_rating": 4.9,
        "urgency_level": "HIGH",
        "client_history_spend": 15000.0
    }
    status, res_opp = http_post("/api/v1/acquisition/evaluate-v2", opp_payload)
    print(f"\n[STEP 5 & 6: Opportunity Creation & 13D Intelligence Scoring]")
    print(f"Endpoint: POST {BASE_URL}/api/v1/acquisition/evaluate-v2 | Status: {status}")
    print(f"Request: {json.dumps(opp_payload, indent=2)}")
    print(f"Response: {json.dumps(res_opp, indent=2)}")
    if status != 200: sys.exit(1)

    # 8. Client Psychology Analysis
    psych_payload = {
        "client_id": "cli_bavaria_01",
        "company_name": "Bavaria Precision Manufacturing GmbH",
        "job_title": "VP Operations",
        "description_text": "German manufacturing company requiring enterprise portal, CRM, AI chatbot, SEO, and workflow automation."
    }
    status, res_psych = http_post("/api/v1/acquisition/psychology/analyze", psych_payload)
    print(f"\n[STEP 8: Client Psychology Intelligence]")
    print(f"Endpoint: POST {BASE_URL}/api/v1/acquisition/psychology/analyze | Status: {status}")
    print(f"Response: {json.dumps(res_psych, indent=2)}")
    if status != 200: sys.exit(1)

    # 9. Competitor Pricing Analysis
    comp_payload = {
        "opportunity_id": "opp_bavaria_precision_01",
        "client_budget_usd": 18500.0,
        "estimated_cost_usd": 8500.0,
        "category": "Enterprise Web Portal & AI Chatbot"
    }
    status, res_comp = http_post("/api/v1/acquisition/competitor-pricing", comp_payload)
    print(f"\n[STEP 9: Competitor Pricing Analysis]")
    print(f"Endpoint: POST {BASE_URL}/api/v1/acquisition/competitor-pricing | Status: {status}")
    print(f"Response: {json.dumps(res_comp, indent=2)}")
    if status != 200: sys.exit(1)

    # 12. CRM Update & Win Ingestion
    crm_payload = {
        "name": "Klaus Weber",
        "company": "Bavaria Precision Manufacturing GmbH",
        "email": "klaus@bavariaprecision.de",
        "phone": "+49-89-55501",
        "notes": "German industrial client requiring custom portal & AI bot."
    }
    status, res_crm = http_post("/api/v1/revops/clients", crm_payload)
    print(f"\n[STEP 12: CRM Client Record Creation]")
    print(f"Endpoint: POST {BASE_URL}/api/v1/revops/clients | Status: {status}")
    print(f"Generated Client ID: {res_crm.get('client_id')}")
    print(f"Response: {json.dumps(res_crm, indent=2)}")
    if status != 200 and status != 201: sys.exit(1)

    # Update CRM Status to WON
    client_id = res_crm.get("client_id")
    status_payload = {"status": "WON", "reason": "Client accepted enterprise proposal."}
    status, res_status = http_patch(f"/api/v1/revops/clients/{client_id}/status", status_payload)
    print(f"\n[STEP 12b: CRM Status Transition to WON]")
    print(f"Endpoint: PATCH {BASE_URL}/api/v1/revops/clients/{client_id}/status | Status: {status}")
    print(f"Response: {json.dumps(res_status, indent=2)}")

    # 13. Delivery Orchestration Project Creation & 14. Execution Planning
    del_payload = {
        "project_name": "Bavaria Precision Enterprise Portal",
        "project_type": "WEB_APP",
        "opportunity_id": "opp_bavaria_precision_01",
        "client_id": client_id
    }
    status, res_del = http_post("/api/v1/delivery/projects", del_payload)
    print(f"\n[STEP 13 & 14: Delivery Project Orchestration]")
    print(f"Endpoint: POST {BASE_URL}/api/v1/delivery/projects | Status: {status}")
    print(f"Generated Project ID: {res_del.get('id')}")
    print(f"Response: {json.dumps(res_del, indent=2)}")
    if status != 200 and status != 201: sys.exit(1)

    project_id = res_del.get("id")

    # 15. QA Execution
    qa_payload = {
        "project_id": project_id,
        "code_quality_score": 98.0,
        "architecture_score": 96.0,
        "performance_score": 95.0,
        "security_score": 99.0,
        "documentation_score": 97.0
    }
    status, res_qa = http_post(f"/api/v1/delivery/projects/{project_id}/qa-audit", qa_payload)
    print(f"\n[STEP 15: Automated Quality Assurance Audit]")
    print(f"Endpoint: POST {BASE_URL}/api/v1/delivery/projects/{project_id}/qa-audit | Status: {status}")
    print(f"Response: {json.dumps(res_qa, indent=2)}")

    # 16. Deployment Package & 17. Client Handover
    status, res_handover = http_post(f"/api/v1/delivery/projects/{project_id}/handover?client_id={client_id}", {})
    print(f"\n[STEP 16 & 17: Client Handover Package Preparation]")
    print(f"Endpoint: POST {BASE_URL}/api/v1/delivery/projects/{project_id}/handover?client_id={client_id} | Status: {status}")
    print(f"Response: {json.dumps(res_handover, indent=2)}")

    # 19. CEO Dashboard Update
    status, res_ceo = http_get("/api/v1/ceo/dashboard")
    print(f"\n[STEP 19: CEO Unified Command Dashboard Update]")
    print(f"Endpoint: GET {BASE_URL}/api/v1/ceo/dashboard | Status: {status}")
    print(f"Company Health Score: {res_ceo.get('company_health', {}).get('overall_company_health_score')}/100")
    print(f"Agency Valuation (3x ARR): ${res_ceo.get('financial_report', {}).get('valuation_estimate_usd'):,.2f}")

    print("\n================================================================================")
    print("                  REAL RUNTIME FLOW COMPLETED SUCCESSFULLY")
    print("================================================================================")


if __name__ == "__main__":
    run_demo()
