import json
from backend.opportunity.universal_decision_engine import universal_decision_engine

def run_decision_audit():
    print("=== AMMOS PHASE 4, 5 & 6: OPPORTUNITY INTELLIGENCE & COMMERCIAL DECISION AUDIT ===")

    # Good Opportunity
    good_opp = {
        "title": "Dental Clinic Website & Local SEO Package",
        "budget_usd": 600.0,
        "description": "Build modern responsive website for dental clinic with WhatsApp lead capture and local Google Business SEO.",
        "category": "PROGRAMMING",
        "required_skills": ["WEB_DEVELOPMENT", "SEO_OPTIMIZATION"]
    }

    # Bad / Unattractive Opportunity
    bad_opp = {
        "title": "Unfunded Complex Legacy COBOL Mainframe Migration",
        "budget_usd": 0.0,
        "description": "Complete rewrite of 50,000 lines of legacy assembly mainframe code without budget.",
        "category": "HARDWARE_EMBEDDED",
        "required_skills": ["ASSEMBLY", "PROPRIETARY_HARDWARE_DRIVER"]
    }


    print("\n--- Evaluating Good Opportunity ---")
    good_res = universal_decision_engine.evaluate_project(
        title=good_opp["title"],
        stated_budget=good_opp["budget_usd"],
        description=good_opp["description"],
        category=good_opp["category"],
        required_skills=good_opp["required_skills"]
    )
    print(f"Title: {good_opp['title']}")
    print(f"Decision: {good_res.decision}")
    print(f"Reason: {good_res.primary_reason}")
    print(f"Net Profit: ${good_res.commercials.net_profit_usd}")

    print("\n--- Evaluating Bad Opportunity ---")
    bad_res = universal_decision_engine.evaluate_project(
        title=bad_opp["title"],
        stated_budget=bad_opp["budget_usd"],
        description=bad_opp["description"],
        category=bad_opp["category"],
        required_skills=bad_opp["required_skills"]
    )
    print(f"Title: {bad_opp['title']}")
    print(f"Decision: {bad_res.decision}")
    print(f"Reason: {bad_res.primary_reason}")
    print(f"Net Profit: ${bad_res.commercials.net_profit_usd}")


    with open("scripts/decision_audit_results.json", "w") as f:
        json.dump({
            "good_opportunity": good_res.model_dump(mode="json"),
            "bad_opportunity": bad_res.model_dump(mode="json")
        }, f, indent=2)

    print("\n=== DECISION ENGINE AUDIT COMPLETED ===")


if __name__ == "__main__":
    run_decision_audit()
