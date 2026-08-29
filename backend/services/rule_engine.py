import json
import os
import re

# Base directory path to resolve rules.json location
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RULES_PATH = os.path.join(BASE_DIR, "rules.json")

def load_rules_config() -> dict:
    """Loads rule definitions from rules.json."""
    if os.path.exists(RULES_PATH):
        with open(RULES_PATH, "r") as f:
            return json.load(f)
    return {"categories": {}, "rules": {}}

def classify_product_category(structured_data: dict, raw_text: str) -> str:
    """
    Heuristically classifies product category:
    - Food: FSSAI presence, nutrition, veg/non-veg keywords, ingredients list
    - Cosmetics: SPF, ml, lotion, cream, face, batch code, cosmetic ingredients
    - Electronics: voltage, watt, V, W, Hz, bulb, battery, serial
    - General: default
    """
    text = (raw_text + " " + " ".join([str(v) for v in structured_data.values() if v])).lower()

    if structured_data.get("fssai_license") or any(kw in text for kw in ["fssai", "lic no", "nutrition", "energy", "kcal", "veg", "ingredients", "carbohydrates"]):
        # Special check to avoid false positives on cosmetic ingredients
        if any(kw in text for kw in ["voltage", "watt", "led", "bulb"]):
            return "electronics"
        if any(kw in text for kw in ["cream", "lotion", "serum", "spf"]):
            return "cosmetics"
        return "food"
    
    if any(kw in text for kw in ["voltage", "watt", "led", "bulb", "frequency", "hz", "power consumption", "serial no"]):
        return "electronics"
        
    if any(kw in text for kw in ["cream", "lotion", "serum", "spf", "cosmetics", "shampoo", "perfume", "lipstick", "nail polish"]):
        return "cosmetics"

    return "general"

def evaluate_compliance_rules(structured_data: dict, category: str) -> dict:
    """
    Validates structured data against rule definitions.
    Returns checklist of items indicating PASSED, FAILED, WARNING, or NOT_APPLICABLE.
    """
    config = load_rules_config()
    category_config = config.get("categories", {}).get(category, {})
    mandatory_fields = category_config.get("mandatory_fields", [])

    rule_results = []
    
    # Loop through each rule defined in config
    for rule_id, rule in config.get("rules", {}).items():
        field_name = rule["field"]
        is_mandatory = field_name in mandatory_fields
        val = structured_data.get(field_name)

        status = "PASSED"
        finding = ""

        if not is_mandatory:
            status = "NOT_APPLICABLE"
            finding = "Rule is not mandatory for this commodity category."
        else:
            # Check presence
            if val is None or str(val).strip() == "" or str(val).lower() == "none":
                status = "FAILED"
                finding = f"Mandatory declaration '{rule['title']}' was not detected."
            else:
                # Check validation regex pattern if available
                pattern = rule.get("validation", {}).get("pattern")
                if pattern:
                    # Search pattern in field value
                    if not re.search(pattern, str(val)):
                        # If presence was checked but formatting differs, flag it as a Warning rather than hard Fail
                        status = "WARNING"
                        finding = f"Declaration found but format is abnormal. Expected format: {rule['validation']['format']}."
                    else:
                        status = "PASSED"
                        finding = f"Declaration verified successfully: '{val}'."
                else:
                    status = "PASSED"
                    finding = f"Declaration verified successfully: '{val}'."

        rule_results.append({
            "rule_id": rule_id,
            "title": rule["title"],
            "description": rule["description"],
            "severity": rule["severity"],
            "weight": rule["weight"],
            "field": field_name,
            "status": status,
            "finding": finding,
            "value": val
        })

    return {
        "category": category,
        "category_display": category_config.get("display_name", "General Commodity"),
        "rules_checked": rule_results
    }
