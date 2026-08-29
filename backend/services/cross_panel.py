import re

def perform_cross_panel_checks(panels_text: dict, structured_data: dict, demo_product_id: str = None) -> list:
    """
    Scans panel texts to identify conflicting details:
    - Conflicting Net Quantity between panels
    - Conflicting MRP declarations (e.g. MRP on front sticker vs back package)
    - Sticker placement heuristics / suspicious text overrides
    """
    conflicts = []

    # If demo product, return specific known conflicts
    if demo_product_id == "cozy_detergent":
        conflicts.append({
            "type": "QUANTITY_MISMATCH",
            "severity": "CRITICAL",
            "message": "Net Quantity discrepancy detected: Front panel lists '1 kg' while back panel lists '900 g'.",
            "evidence": {
                "front": "NET QUANTITY: 1 kg",
                "back": "Net Weight: 900 g"
            }
        })
        return conflicts

    # 1. Net Quantity discrepancy check
    front_text = panels_text.get("front", "")
    back_text = panels_text.get("back", "")

    qty_pattern = r"\b(\d+(?:\.\d+)?)\s*(g|kg|ml|l|pcs|units|u|n)\b"
    front_qtys = re.findall(qty_pattern, front_text.lower())
    back_qtys = re.findall(qty_pattern, back_text.lower())

    if front_qtys and back_qtys:
        # Check if the primary weight quantities differ
        # Convert to a standard base (e.g. grams/ml) to check equivalency
        def normalize_qty(val, unit):
            try:
                v = float(val)
                if unit in ["kg", "l"]:
                    return v * 1000
                return v
            except:
                return 0

        fq_norm = normalize_qty(front_qtys[0][0], front_qtys[0][1])
        bq_norm = normalize_qty(back_qtys[0][0], back_qtys[0][1])

        if fq_norm > 0 and bq_norm > 0 and abs(fq_norm - bq_norm) > 0.01:
            conflicts.append({
                "type": "QUANTITY_MISMATCH",
                "severity": "CRITICAL",
                "message": f"Net Quantity mismatch. Front: '{front_qtys[0][0]} {front_qtys[0][1]}', Back: '{back_qtys[0][0]} {back_qtys[0][1]}'.",
                "evidence": {
                    "front": f"{front_qtys[0][0]} {front_qtys[0][1]}",
                    "back": f"{back_qtys[0][0]} {back_qtys[0][1]}"
                }
            })

    # 2. Duplicate or Overlaid Price Check (e.g., sticker check)
    mrp_occurrences = re.findall(r"(?i)(?:mrp|price|rs\.?|₹)\s*(\d+(?:\.\d{2})?)", combined_text := "\n".join(panels_text.values()))
    unique_prices = list(set(mrp_occurrences))
    if len(unique_prices) > 1:
        conflicts.append({
            "type": "PRICE_CONFLICT",
            "severity": "MAJOR",
            "message": f"Multiple differing retail prices detected on package: {', '.join(['Rs. ' + p for p in unique_prices])}. Possible double labeling/sticker cover.",
            "evidence": {
                "detected_prices": unique_prices
            }
        })

    # 3. Sticker placement / Visual tampering warnings (text heuristic)
    tamper_keywords = ["sticker", "overlay", "overwritten", "re-packed", "revised mrp"]
    for kw in tamper_keywords:
        if kw in combined_text.lower():
            conflicts.append({
                "type": "TAMPER_SUSPICION",
                "severity": "WARNING",
                "message": f"Suspicious labeling terms detected: '{kw}' was found. Packaged goods must not have overlaid or revised price tags unless approved by metrology authorities.",
                "evidence": {
                    "text_segment": [line for line in combined_text.split("\n") if kw in line.lower()][0]
                }
            })

    return conflicts
