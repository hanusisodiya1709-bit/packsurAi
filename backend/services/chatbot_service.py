import re

def respond_to_chat(query: str, audit_data: dict) -> str:
    """
    Analyzes the user's question relative to the current audit details.
    Generates a contextual, safe response based on extracted label data and compliance reports.
    """
    if not audit_data:
        return "Please scan or select a product package first so I can analyze its context."

    q = query.lower()

    # Extract critical context elements
    prod_name = audit_data.get("product_details", {}).get("product_name", "this product")
    category = audit_data.get("rule_results", {}).get("category_display", "commodity")
    compliance_score = audit_data.get("score_info", {}).get("score", 100)
    compliance_status = audit_data.get("score_info", {}).get("status", "UNKNOWN")
    
    health_score = audit_data.get("health_info", {}).get("score", 70)
    health_status = audit_data.get("health_info", {}).get("rating_status", "MODERATE")
    health_assessment = audit_data.get("health_info", {}).get("assessment", "")
    
    metrics = audit_data.get("health_info", {}).get("metrics", {})
    pros = audit_data.get("health_info", {}).get("pros", [])
    cons = audit_data.get("health_info", {}).get("cons", [])
    
    violations = [r for r in audit_data.get("rule_results", {}).get("rules_checked", []) if r.get("status") == "FAILED"]
    warnings = [r for r in audit_data.get("rule_results", {}).get("rules_checked", []) if r.get("status") == "WARNING"]
    conflicts = audit_data.get("cross_panel_conflicts", [])

    # 1. MEDICAL / DIAGNOSIS SAFETY BLOCK
    medical_keywords = ["disease", "diabetes", "obesity", "cancer", "sick", "cure", "heart attack", "stroke", "cholesterol", "healthy for me", "pregnant", "blood pressure"]
    if any(k in q for k in medical_keywords):
        return (
            f"As an AI regulatory assistant, I interpret declared package labels and legal metrology compliances. "
            f"I cannot provide personalized medical diagnosis, dietary prescription, or evaluate disease risk factors. "
            f"For health conditions relating to dietary requirements, please consult a registered medical practitioner."
        )

    # 2. MATCH PREDEFINED / KEYWORD QUERIES
    
    # Query: Why this compliance score / violations
    if "compliance" in q or "violation" in q or "rule" in q or "law" in q or "failed" in q:
        response_lines = [
            f"**Compliance Score:** {compliance_score}/100 ({compliance_status})",
            f"This score measures whether the packaging meets Legal Metrology (Packaged Commodities) Rules."
        ]
        
        if violations:
            response_lines.append("\n**Detected Violations:**")
            for v in violations:
                response_lines.append(f"- 🔴 **{v['title']}**: {v['finding']}")
        
        if warnings:
            response_lines.append("\n**Active Warnings:**")
            for w in warnings:
                response_lines.append(f"- 🟡 **{w['title']}**: {w['finding']}")

        if conflicts:
            response_lines.append("\n**Cross-Panel Conflicts:**")
            for c in conflicts:
                response_lines.append(f"- ⚠ {c['message']}")
                
        if not violations and not warnings and not conflicts:
            response_lines.append("\n✓ All mandatory legal metrology declarations (MRP, Net Quantity, MFG details, etc.) are present and properly declared on the panels.")
            
        return "\n".join(response_lines)

    # Query: Health Score / Why this health score
    if "health" in q or "score" in q or "nutri" in q or "healthy" in q or "portion" in q:
        response_lines = [
            f"**Health Score:** {health_score}/100 ({health_status})",
            f"**AI Interpretation:** {health_assessment}",
            "\n**Nutritional Parameters Checked:**"
        ]
        
        for name, m in metrics.items():
            level_color = "🔴" if m.get("level") in ["HIGH", "POOR"] else "🟡" if m.get("level") == "MODERATE" else "🟢"
            response_lines.append(f"- {level_color} **{name.replace('_', ' ').title()}**: {m.get('value')}g ({m.get('level')})")
            
        if pros:
            response_lines.append(f"\n👍 **Pros:** {', '.join(pros)}")
        if cons:
            response_lines.append(f"👎 **Things to Watch:** {', '.join(cons)}")
            
        return "\n".join(response_lines)

    # Query: Ingredients Breakdown
    if "ingredient" in q or "additive" in q or "sweetener" in q or "palm" in q:
        ing_analysis = audit_data.get("ingredients_analysis", {})
        if not ing_analysis or not ing_analysis.get("bases"):
            # Check raw string
            raw_ing = audit_data.get("product_details", {}).get("ingredients", "")
            if raw_ing:
                return f"Ingredients extracted from label: *{raw_ing}*."
            return "No ingredient list was detected or extracted from the package panels."
            
        response_lines = [
            f"Here is the ingredient analysis for **{prod_name}**:",
            f"\n- 🌾 **Base Ingredients**: {', '.join(ing_analysis.get('bases', []))}"
        ]
        
        if ing_analysis.get("sweeteners"):
            response_lines.append(f"- 🍬 **Added Sweeteners**: {', '.join(ing_analysis.get('sweeteners', []))}")
        if ing_analysis.get("fats"):
            response_lines.append(f"- 🛢 **Fat Sources**: {', '.join(ing_analysis.get('fats', []))}")
        if ing_analysis.get("additives"):
            response_lines.append(f"- 🧪 **Additives / Preservatives**: {', '.join(ing_analysis.get('additives', []))}")
            
        response_lines.append(f"\n**Summary insight:** {ing_analysis.get('summary', '')}")
        return "\n".join(response_lines)

    # Query: Alternatives / recommendations
    if "alternative" in q or "recommend" in q or "better" in q or "swap" in q:
        alts = audit_data.get("alternatives", [])
        if not alts:
            return (
                f"I don't have any recommended alternative products registered under the category '{category}' "
                f"with a higher health rating than {health_score}/100."
            )
            
        response_lines = [
            f"Here are the recommended healthier alternatives for **{prod_name}** in the '{category}' category:"
        ]
        
        for idx, alt in enumerate(alts):
            response_lines.append(f"\n{idx+1}. **{alt['name']}** (By {alt['brand']}) - Health Score: {alt['health_score']}/100")
            response_lines.append(f"   *Why it is recommended:* {alt['why_better']}")
            if alt.get("purchase_url"):
                response_lines.append(f"   *Buy now:* [Link to Retailer]({alt['purchase_url']})")
            
        return "\n".join(response_lines)

    # Generic contextual fallback responder
    return (
        f"Hello! I am the PackSure Guide. I can explain the compliance checklist and HealthLens analysis "
        f"for **{prod_name}**.\n\n"
        f"Feel free to ask:\n"
        f"- *'Why is the compliance score {compliance_score}%?'*\n"
        f"- *'Is this product healthy?'*\n"
        f"- *'Explain the ingredients.'*\n"
        f"- *'What are the healthier alternatives?'*"
    )
