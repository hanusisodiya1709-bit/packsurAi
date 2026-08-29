def calculate_compliance_score(rule_results: list, cross_panel_conflicts: list) -> dict:
    """
    Computes a compliance score out of 100:
    - Base score is 100.
    - Each FAILED rule subtracts its full weight.
    - Each WARNING rule subtracts 50% of its weight.
    - Critical cross-panel conflicts subtract 20 points.
    - Other cross-panel conflicts subtract 10 points.
    - Minimum score is 0.
    """
    score = 100.0
    total_checked_weight = 0
    total_deductions = 0.0

    failed_count = 0
    warning_count = 0
    passed_count = 0
    not_applicable_count = 0

    for r in rule_results:
        status = r["status"]
        weight = r["weight"]
        severity = r["severity"]

        if status == "PASSED":
            passed_count += 1
        elif status == "NOT_APPLICABLE":
            not_applicable_count += 1
        elif status == "FAILED":
            failed_count += 1
            total_deductions += weight
        elif status == "WARNING":
            warning_count += 1
            total_deductions += (weight * 0.5)

    # Cross panel conflict deductions
    for conflict in cross_panel_conflicts:
        severity = conflict["severity"]
        if severity == "CRITICAL":
            total_deductions += 20.0
        elif severity == "MAJOR":
            total_deductions += 10.0
        else:
            total_deductions += 5.0

    score -= total_deductions
    score = max(0.0, min(100.0, score))
    score = round(score, 0)

    # Status classification
    if score >= 90:
        status = "COMPLIANT"
        status_color = "green"
    elif score >= 70:
        status = "COMPLIANT WITH WARNINGS"
        status_color = "orange"
    else:
        status = "NON-COMPLIANT"
        status_color = "red"

    return {
        "score": int(score),
        "status": status,
        "status_color": status_color,
        "summary": {
            "passed": passed_count,
            "failed": failed_count,
            "warnings": warning_count,
            "not_applicable": not_applicable_count,
            "cross_panel_conflicts": len(cross_panel_conflicts)
        }
    }
