import re

# Dictionary of standard ingredient classification keywords
LEXICON = {
    "sweeteners": [
        "sugar", "sucrose", "glucose", "fructose", "maltose", "dextrose", "syrup", 
        "honey", "sweetener", "aspartame", "sucralose", "stevia", "jaggery"
    ],
    "fats": [
        "oil", "butter", "fat", "margarine", "lard", "shortening", "glycerin", "stearic acid"
    ],
    "additives": [
        "raising agent", "emulsifier", "preservative", "stabilizer", "acidity regulator", 
        "flavoring", "flavouring", "color", "colour", "additive", "sodium benzoate", 
        "lecithin", "pectin", "e211", "e202", "msg", "monosodium"
    ],
    "bases": [
        "wheat flour", "flour", "water", "oats", "milk", "cocoa", "salt", "potato", "rice"
    ]
}

def analyze_ingredients(ingredients_str: str) -> dict:
    """
    Parses a comma-separated ingredient declaration string.
    Categorizes each ingredient into Bases, Sweeteners, Fats, or Additives.
    Returns categorized lists and overall insights.
    """
    if not ingredients_str:
        return {
            "bases": [],
            "sweeteners": [],
            "fats": [],
            "additives": [],
            "unclassified": [],
            "summary": "No ingredient declarations extracted."
        }

    # Split ingredients by comma, cleaning up whitespace and punctuation
    raw_list = [i.strip(" .()[]") for i in re.split(r",|\n", ingredients_str) if i.strip()]
    
    categorized = {
        "bases": [],
        "sweeteners": [],
        "fats": [],
        "additives": [],
        "unclassified": []
    }

    for item in raw_list:
        lower_item = item.lower()
        matched = False
        
        # Check against sweeteners
        for kw in LEXICON["sweeteners"]:
            if kw in lower_item:
                categorized["sweeteners"].append(item)
                matched = True
                break
        if matched: continue

        # Check against fats
        for kw in LEXICON["fats"]:
            if kw in lower_item:
                categorized["fats"].append(item)
                matched = True
                break
        if matched: continue

        # Check against additives
        for kw in LEXICON["additives"]:
            if kw in lower_item:
                categorized["additives"].append(item)
                matched = True
                break
        if matched: continue

        # Check against bases
        for kw in LEXICON["bases"]:
            if kw in lower_item:
                categorized["bases"].append(item)
                matched = True
                break
        if matched: continue

        # Fallback category
        categorized["unclassified"].append(item)

    # Compile brief summary
    summary_parts = []
    if categorized["sweeteners"]:
        summary_parts.append("Contains added sweeteners / sugar sources.")
    if categorized["fats"]:
        summary_parts.append("Contains added fats / oils.")
    if categorized["additives"]:
        summary_parts.append(f"Contains {len(categorized['additives'])} food additives/preservatives.")

    summary = " ".join(summary_parts) if summary_parts else "Mainly base ingredients detected."

    return {
        "bases": categorized["bases"],
        "sweeteners": categorized["sweeteners"],
        "fats": categorized["fats"],
        "additives": categorized["additives"],
        "unclassified": categorized["unclassified"],
        "summary": summary
    }
