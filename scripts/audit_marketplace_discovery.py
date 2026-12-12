import asyncio
import json
import httpx
from backend.marketplace.registry import connector_registry

async def run_marketplace_audit():
    print("=== AMMOS PHASE 2 & 3: MARKETPLACE DISCOVERY AUDIT & LIVE TEST ===")
    
    connectors = connector_registry.get_all_connectors()
    print(f"Total Connectors Registered in System: {len(connectors)}")
    
    audit_results = {}
    live_opportunities = []

    for conn in connectors:
        c_id = conn.connector_id
        c_name = conn.config.name if hasattr(conn, "config") else conn.__class__.__name__
        c_type = conn.__class__.__name__
        is_stub = getattr(conn, "is_stub", False)
        has_fallback = hasattr(conn, "http_fallback") or hasattr(conn, "_fetch_fallback") or hasattr(conn, "_generate_synthetic_fallbacks")

        
        print(f"\n--- Auditing Connector [{c_id}]: {c_name} ({c_type}) ---")
        
        # Test Live Retrieval
        try:
            opps = await conn.fetch_opportunities()
            fetch_success = True
            opp_count = len(opps)

            
            # Check if returned opportunities are real live data vs synthetic test data
            is_live_data = False
            for opp in opps:
                opp_dict = opp.to_dict() if hasattr(opp, "to_dict") else dict(opp)
                # Check for live URLs / real IDs
                source_url = opp_dict.get("source_url", "")
                if source_url and ("http" in source_url) and ("test.local" not in source_url) and ("example.com" not in source_url):
                    is_live_data = True
                    live_opportunities.append(opp_dict)
            
            status_msg = f"Fetched {opp_count} items (Live Data: {is_live_data})"
        except Exception as e:
            fetch_success = False
            opp_count = 0
            is_live_data = False
            status_msg = f"Fetch Exception: {str(e)}"
            
        print(f"Result: {status_msg}")

        audit_results[c_id] = {
            "name": c_name,
            "type": c_type,
            "is_stub": is_stub,
            "has_fallback": has_fallback,
            "fetch_success": fetch_success,
            "opp_count": opp_count,
            "is_live_data": is_live_data,
            "status_msg": status_msg
        }

    # Save Audit Log
    with open("scripts/marketplace_audit_results.json", "w") as f:
        json.dump({
            "connectors": audit_results,
            "live_opportunities": live_opportunities[:10]
        }, f, indent=2)

    print("\n=== MARKETPLACE AUDIT COMPLETED ===")

if __name__ == "__main__":
    asyncio.run(run_marketplace_audit())
