import uuid
import datetime
from typing import List, Optional
from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, JSONResponse
from pydantic import BaseModel

from services.image_quality import analyze_image_quality
from services.ocr_engine import extract_panel_text
from services.extractor import extract_structured_fields
from services.rule_engine import classify_product_category, evaluate_compliance_rules, load_rules_config, RULES_PATH
from services.cross_panel import perform_cross_panel_checks
from services.score_engine import calculate_compliance_score
from services.report_generator import generate_html_report

# Layer 2: Consumer Intelligence Imports
from services.nutrition_engine import analyze_nutrition
from services.ingredient_analyzer import analyze_ingredients
from services.recommendation_engine import get_better_alternatives
from services.chatbot_service import respond_to_chat

app = FastAPI(title="PackSure AI - Legal Metrology Compliance Platform")

# CORS middleware config to allow frontend communication
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# In-memory inspection database seeded with sample audit logs
inspection_history = [
    {
        "id": "audit-93fa-11ed",
        "timestamp": "2026-08-27 08:30:12",
        "product_name": "Premium Salted Butter Biscuits",
        "category_display": "Food / Packaged Commodity",
        "score": 92,
        "status": "COMPLIANT",
        "status_color": "green",
        "health_score": 64,
        "health_status": "MODERATE",
        "health_color": "orange",
        "alerts_count": 0,
        "violations_count": 0,
        "warnings_count": 1
    },
    {
        "id": "audit-81cb-23fe",
        "timestamp": "2026-08-26 16:45:22",
        "product_name": "DermaGlow Moisturizer Lotion",
        "category_display": "Cosmetics & Personal Care",
        "score": 68,
        "status": "NON-COMPLIANT",
        "status_color": "red",
        "health_score": 58,
        "health_status": "MODERATE",
        "health_color": "orange",
        "alerts_count": 2,
        "violations_count": 1,
        "warnings_count": 2
    },
    {
        "id": "audit-02ee-901c",
        "timestamp": "2026-08-25 11:15:00",
        "product_name": "Ultra Charge 10W Adapter",
        "category_display": "Electrical & Electronic Goods",
        "score": 41,
        "status": "NON-COMPLIANT",
        "status_color": "red",
        "health_score": 85,
        "health_status": "EXCELLENT",
        "health_color": "green",
        "alerts_count": 4,
        "violations_count": 3,
        "warnings_count": 1
    }
]

# Detailed inspection storage
inspection_details = {}

@app.get("/", response_class=HTMLResponse)
def read_root():
    import os
    index_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "index.html")
    if os.path.exists(index_path):
        with open(index_path, "r", encoding="utf-8") as f:
            return f.read()
    return "<h1>PackSure AI API Active</h1><p>index.html not found</p>"

@app.get("/api/rules")
def get_rules():
    """Retrieve compliance rules rules.json config."""
    try:
        return load_rules_config()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/history")
def get_history():
    """Get history of inspections."""
    return inspection_history

@app.post("/api/inspect")
async def inspect_package(
    front: Optional[UploadFile] = File(None),
    back: Optional[UploadFile] = File(None),
    left: Optional[UploadFile] = File(None),
    right: Optional[UploadFile] = File(None),
    demo_product_id: Optional[str] = Form(None)
):
    """
    Core inspection pipeline:
    1. Analyzes image quality.
    2. Runs OCR (mocked/simulated or real extraction).
    3. Structured Field Extraction.
    4. Categorizes the product.
    5. Validates legal metrology rules.
    6. Performs cross-panel contradiction tests.
    7. Computes compliance metrics.
    """
    # Check if we have files uploaded or if it is a demo run
    if not demo_product_id and not front:
        raise HTTPException(status_code=400, detail="Must upload at least a Front image or specify a demo product ID.")

    try:
        # Load and verify image quality
        quality_reports = {}
        panels_text = {}
        panels_boxes = {}

        # Dictionary of uploads to check
        uploads = {"front": front, "back": back, "left": left, "right": right}
        
        # If we are doing a demo run, we simulate file upload bytes and quality checks
        for panel, file_obj in uploads.items():
            if file_obj:
                content = await file_obj.read()
                # Run CV image quality analysis
                quality_reports[panel] = analyze_image_quality(content)
                
                # Run OCR text extraction
                ocr_result = extract_panel_text(content, panel, demo_product_id)
                panels_text[panel] = ocr_result["text"]
                panels_boxes[panel] = ocr_result["boxes"]
            elif demo_product_id:
                # Mock quality reports for demo items
                quality_reports[panel] = {
                    "success": True,
                    "blur_score": 142.5,
                    "is_blurry": False,
                    "brightness": 128.0,
                    "is_poor_lighting": False,
                    "contrast": 64.2,
                    "is_low_contrast": False,
                    "resolution": "1920x1080",
                    "status": "PASS",
                    "issues": []
                }
                ocr_result = extract_panel_text(b"", panel, demo_product_id)
                panels_text[panel] = ocr_result["text"]
                panels_boxes[panel] = ocr_result["boxes"]

        # If back image or other sides are missing, insert defaults
        for panel in ["front", "back", "left", "right"]:
            if panel not in panels_text:
                panels_text[panel] = ""
                panels_boxes[panel] = []
                quality_reports[panel] = {"status": "MISSING", "issues": ["Panel image was not provided."]}

        # 3. Extract Structured Fields
        structured_data = extract_structured_fields(panels_text, demo_product_id)

        # 4. Classify Category
        combined_ocr_text = "\n".join(panels_text.values())
        category = classify_product_category(structured_data, combined_ocr_text)

        # 5. Rule Evaluation
        rule_eval = evaluate_compliance_rules(structured_data, category)

        # 6. Cross Panel Intelligence Check
        cross_conflicts = perform_cross_panel_checks(panels_text, structured_data, demo_product_id)

        # 7. Compute compliance score and rates
        score_report = calculate_compliance_score(rule_eval["rules_checked"], cross_conflicts)

        # 8. Compute Layer 2 (HealthLens) metrics
        health_report = analyze_nutrition(structured_data, category)
        ingredients_report = analyze_ingredients(structured_data.get("ingredients", ""))
        better_alts = get_better_alternatives(category, health_report["score"])

        # Overall summary of issues
        failed_count = score_report["summary"]["failed"]
        warning_count = score_report["summary"]["warnings"]
        critical_count = len([r for r in rule_eval["rules_checked"] if r["status"] == "FAILED" and r["severity"] == "CRITICAL"])
        major_count = len([r for r in rule_eval["rules_checked"] if r["status"] == "FAILED" and r["severity"] == "MAJOR"])

        # Construct full report
        audit_id = f"audit-{str(uuid.uuid4())[:8]}"
        timestamp_str = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        full_audit = {
            "id": audit_id,
            "timestamp": timestamp_str,
            "demo_product_id": demo_product_id,
            "product_details": structured_data,
            "image_quality": {
                "status": "PASS" if not any(q.get("status") == "WARNING" for q in quality_reports.values()) else "WARNING",
                "reports": quality_reports
            },
            "panels_ocr": {
                "texts": panels_text,
                "boxes": panels_boxes
            },
            "rule_results": rule_eval,
            "cross_panel_conflicts": cross_conflicts,
            "score_info": score_report,
            "health_info": health_report,
            "ingredients_analysis": ingredients_report,
            "alternatives": better_alts,
            "counts": {
                "critical": critical_count,
                "major": major_count,
                "warning": warning_count,
                "passed": score_report["summary"]["passed"]
            }
        }

        # Store full audit detail
        inspection_details[audit_id] = full_audit

        # Prepend summary to history log
        inspection_history.insert(0, {
            "id": audit_id,
            "timestamp": timestamp_str,
            "product_name": structured_data.get("product_name") or "Unknown Product",
            "category_display": rule_eval["category_display"],
            "score": score_report["score"],
            "status": score_report["status"],
            "status_color": score_report["status_color"],
            "health_score": health_report["score"],
            "health_status": health_report["rating_status"],
            "health_color": health_report["rating_color"],
            "alerts_count": failed_count + warning_count + len(cross_conflicts),
            "violations_count": failed_count,
            "warnings_count": warning_count + len(cross_conflicts)
        })

        return full_audit

    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Inspection execution failed: {str(e)}")

@app.get("/api/inspect/{audit_id}")
def get_audit_detail(audit_id: str):
    """Retrieve full audit detail by ID."""
    if audit_id in inspection_details:
        return inspection_details[audit_id]
    
    # Fallback search in history to mock basic detail if not found (e.g. for seeded reports)
    for h in inspection_history:
        if h["id"] == audit_id:
            # Generate generic structures for display
            is_food = "food" in h["category_display"].lower()
            return {
                "id": audit_id,
                "timestamp": h["timestamp"],
                "product_details": {
                    "product_name": h["product_name"],
                    "mrp": "Rs. 120.00",
                    "net_quantity": "250 g" if is_food else "150 ml",
                    "manufacture_date": "06/2026",
                    "manufacturer_details": "Seeded Brand Pvt Ltd, Industrial Zone, India",
                    "consumer_care": "1800-222-3333, info@seededbrand.com",
                    "fssai_license": "10023011000123" if is_food else None
                },
                "image_quality": {
                    "status": "PASS",
                    "reports": {}
                },
                "panels_ocr": {"texts": {}, "boxes": {}},
                "rule_results": {
                    "category_display": h["category_display"],
                    "rules_checked": [
                        {"title": "Retail Sale Price (MRP)", "status": "PASSED", "severity": "CRITICAL", "weight": 15, "value": "Rs. 120.00", "description": "Maximum Retail Price (MRP) declaration check."},
                        {"title": "Net Quantity", "status": "PASSED", "severity": "CRITICAL", "weight": 15, "value": "250 g", "description": "Net quantity weight check."},
                        {"title": "Consumer Helpline & Contact", "status": "PASSED" if h["score"] > 50 else "FAILED", "severity": "CRITICAL", "weight": 10, "value": "1800-222-3333", "description": "Consumer helpline number declaration check."},
                    ]
                },
                "cross_panel_conflicts": [],
                "score_info": {
                    "score": h["score"],
                    "status": h["status"],
                    "status_color": h["status_color"],
                    "summary": {"passed": 3, "failed": 0, "warnings": 0, "not_applicable": 0}
                },
                "health_info": {
                    "score": h.get("health_score", 70),
                    "rating_status": h.get("health_status", "MODERATE"),
                    "rating_color": h.get("health_color", "orange"),
                    "assessment": "Suitable for occasional consumption.",
                    "metrics": {
                        "sugar": {"value": 12.0, "level": "MODERATE"},
                        "sodium": {"value": 280.0, "level": "LOW"},
                        "sat_fat": {"value": 6.0, "level": "MODERATE"},
                        "protein": {"value": 5.0, "level": "MODERATE"},
                        "fibre": {"value": 3.0, "level": "MODERATE"}
                    },
                    "pros": ["Provides Dietary Fibre", "Good Source of Protein"],
                    "cons": ["Moderate Saturated Fat"]
                },
                "ingredients_analysis": {
                    "bases": ["Wheat flour"],
                    "sweeteners": ["Sugar"],
                    "fats": ["Palm oil"],
                    "additives": ["Flavoring"],
                    "unclassified": [],
                    "summary": "Contains added sweeteners and fat sources."
                },
                "alternatives": [],
                "counts": {
                    "critical": 0 if h["score"] > 50 else 1,
                    "major": 0,
                    "warning": 0,
                    "passed": 3
                }
            }
            
    raise HTTPException(status_code=404, detail="Inspection report not found.")

@app.get("/api/report/{audit_id}", response_class=HTMLResponse)
def get_printable_report(audit_id: str):
    """Generates print-ready HTML compliance report by audit ID."""
    if audit_id in inspection_details:
        return generate_html_report(inspection_details[audit_id])
    
    # Check seeded history and generate a mock detail
    for h in inspection_history:
        if h["id"] == audit_id:
            mock_detail = get_audit_detail(audit_id)
            return generate_html_report(mock_detail)
            
    raise HTTPException(status_code=404, detail="Inspection report not found.")

class ChatRequest(BaseModel):
    message: str
    audit_id: str

@app.post("/api/chat")
def post_chat_query(req: ChatRequest):
    audit_data = inspection_details.get(req.audit_id)
    if not audit_data:
        # Fallback to check seeded history items
        for h in inspection_history:
            if h["id"] == req.audit_id:
                audit_data = get_audit_detail(req.audit_id)
                break
    
    if not audit_data:
        raise HTTPException(status_code=404, detail="Audit context not found.")
        
    response_msg = respond_to_chat(req.message, audit_data)
    return {"response": response_msg}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)


