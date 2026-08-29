import datetime

def generate_html_report(inspection_data: dict) -> str:
    """
    Generates a clean, downloadable print-ready HTML compliance report.
    """
    p = inspection_data.get("product_details", {})
    score_info = inspection_data.get("score_info", {})
    rules = inspection_data.get("rule_results", {}).get("rules_checked", [])
    conflicts = inspection_data.get("cross_panel_conflicts", [])
    quality = inspection_data.get("image_quality", {})
    
    mfg_details = p.get("manufacturer_details") or "N/A"
    consumer_details = p.get("consumer_care") or "N/A"
    
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    # Generate rows for rules table
    rule_rows_html = ""
    for r in rules:
        status_badge = ""
        if r["status"] == "PASSED":
            status_badge = '<span style="background-color: #d1fae5; color: #065f46; padding: 2px 8px; border-radius: 4px; font-weight: bold; font-size: 11px;">PASSED</span>'
        elif r["status"] == "FAILED":
            status_badge = '<span style="background-color: #fee2e2; color: #991b1b; padding: 2px 8px; border-radius: 4px; font-weight: bold; font-size: 11px;">FAILED</span>'
        elif r["status"] == "WARNING":
            status_badge = '<span style="background-color: #fef3c7; color: #92400e; padding: 2px 8px; border-radius: 4px; font-weight: bold; font-size: 11px;">WARNING</span>'
        else:
            status_badge = '<span style="background-color: #f3f4f6; color: #374151; padding: 2px 8px; border-radius: 4px; font-weight: bold; font-size: 11px;">N/A</span>'

        rule_rows_html += f"""
        <tr>
            <td style="padding: 10px; border-bottom: 1px solid #e5e7eb;"><strong>{r['title']}</strong><br/><small style="color: #6b7280;">{r['description']}</small></td>
            <td style="padding: 10px; border-bottom: 1px solid #e5e7eb; font-size: 12px;">{r['severity']}</td>
            <td style="padding: 10px; border-bottom: 1px solid #e5e7eb; font-size: 12px;">{r['value'] or 'Not Found'}</td>
            <td style="padding: 10px; border-bottom: 1px solid #e5e7eb;">{status_badge}</td>
        </tr>
        """

    # Generate conflicts section
    conflicts_html = ""
    if conflicts:
        conflicts_html += """
        <div style="background-color: #fffbeb; border-left: 4px solid #d97706; padding: 15px; margin-bottom: 20px; border-radius: 4px;">
            <h3 style="color: #b45309; margin-top: 0;">⚠️ Cross-Panel Discrepancies & Contradictions</h3>
            <ul>
        """
        for c in conflicts:
            conflicts_html += f"""
                <li style="margin-bottom: 8px; font-size: 14px;">
                    <strong>[{c['type']}] ({c['severity']}):</strong> {c['message']}
                </li>
            """
        conflicts_html += """
            </ul>
        </div>
        """

    # Choose color based on status
    status_bg = "#10b981"  # green
    if score_info.get("status_color") == "orange":
        status_bg = "#f59e0b"
    elif score_info.get("status_color") == "red":
        status_bg = "#ef4444"

    html = f"""
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <title>Compliance Inspection Report - {p.get('product_name', 'Product')}</title>
        <style>
            body {{ font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; margin: 0; padding: 25px; color: #1f2937; background-color: #f9fafb; }}
            .container {{ max-width: 800px; margin: 0 auto; background-color: #ffffff; padding: 35px; border-radius: 8px; box-shadow: 0 4px 6px -1px rgba(0,0,0,0.1); border: 1px solid #e5e7eb; }}
            .header {{ display: flex; justify-content: space-between; align-items: center; border-bottom: 2px solid #f3f4f6; padding-bottom: 20px; margin-bottom: 25px; }}
            .badge {{ background-color: {status_bg}; color: white; padding: 6px 14px; border-radius: 20px; font-weight: bold; font-size: 14px; }}
            .score-circle {{ width: 80px; height: 80px; border-radius: 50%; background-color: #f3f4f6; border: 4px solid {status_bg}; display: flex; flex-direction: column; align-items: center; justify-content: center; font-weight: bold; }}
            .meta-grid {{ display: grid; grid-template-columns: 1fr 1fr; gap: 15px; margin-bottom: 25px; background-color: #f9fafb; padding: 15px; border-radius: 6px; }}
            table {{ width: 100%; border-collapse: collapse; margin-top: 15px; }}
            th {{ text-align: left; padding: 10px; background-color: #f3f4f6; font-weight: 600; font-size: 13px; }}
            .footer {{ text-align: center; font-size: 12px; color: #9ca3af; margin-top: 35px; border-top: 1px solid #e5e7eb; padding-top: 15px; }}
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <div>
                    <h1 style="margin: 0; color: #111827; font-size: 24px;">PackSure AI Compliance Audit</h1>
                    <p style="margin: 5px 0 0 0; color: #6b7280; font-size: 13px;">Report Generated: {timestamp}</p>
                </div>
                <div style="display: flex; align-items: center; gap: 15px;">
                    <div class="score-circle">
                        <span style="font-size: 22px; color: #111827;">{score_info.get('score', 0)}</span>
                        <span style="font-size: 10px; color: #6b7280; margin-top: -3px;">/ 100</span>
                    </div>
                    <div class="badge">{score_info.get('status')}</div>
                </div>
            </div>

            {conflicts_html}

            <h3 style="border-bottom: 1px solid #f3f4f6; padding-bottom: 8px;">📦 Product Specifications</h3>
            <div class="meta-grid">
                <div>
                    <p><strong>Product Name:</strong> {p.get('product_name') or 'Unknown'}</p>
                    <p><strong>Category:</strong> {inspection_data.get('rule_results', {}).get('category_display', 'General')}</p>
                    <p><strong>MRP Checked:</strong> {p.get('mrp') or 'Not Found'}</p>
                    <p><strong>Net Quantity:</strong> {p.get('net_quantity') or 'Not Found'}</p>
                </div>
                <div>
                    <p><strong>Manufacturer:</strong> {mfg_details}</p>
                    <p><strong>Consumer Care:</strong> {consumer_details}</p>
                    <p><strong>FSSAI License:</strong> {p.get('fssai_license') or 'N/A'}</p>
                    <p><strong>Mfg Date:</strong> {p.get('manufacture_date') or 'Not Found'}</p>
                </div>
            </div>

            <h3 style="border-bottom: 1px solid #f3f4f6; padding-bottom: 8px; margin-top: 25px;">🛠️ Detailed Declarations Checklist</h3>
            <table>
                <thead>
                    <tr>
                        <th style="width: 35%;">Compliance Rule</th>
                        <th style="width: 15%;">Severity</th>
                        <th style="width: 35%;">Extracted Text Evidence</th>
                        <th style="width: 15%;">Status</th>
                    </tr>
                </thead>
                <tbody>
                    {rule_rows_html}
                </tbody>
            </table>

            <h3 style="border-bottom: 1px solid #f3f4f6; padding-bottom: 8px; margin-top: 30px;">🔍 Quality & System Parameters</h3>
            <div style="font-size: 13px; color: #4b5563;">
                <p><strong>Image Quality Status:</strong> {quality.get('status', 'Unknown')} (Blur Score: {quality.get('blur_score', 0)}, Brightness: {quality.get('brightness', 0)})</p>
                <p><strong>Image Resolutions:</strong> {quality.get('resolution', 'Unknown')}</p>
            </div>

            <div class="footer">
                <p>This is an automated Legal Metrology inspection report generated by PackSure AI Compliance Platform.</p>
                <p>© 2026 PackSure AI Technologies. All rights reserved.</p>
            </div>
        </div>
    </body>
    </html>
    """
    return html
