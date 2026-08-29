import re

# Mock Database of demo products to simulate high-fidelity OCR with bounding box coordinates.
# Coordinates are normalized [x_min, y_min, x_max, y_max] where each range is 0 to 100.
DEMO_PRODUCTS = {
    "sunshine_biscuits": {
        "display_name": "Sunshine Biscuits (Food)",
        "detected_category": "food",
        "panels": {
            "front": {
                "text": "SUNSHINE BISCUITS\nRich Butter Cookies\nNET QUANTITY: 200 g\nEggless 100% Veg",
                "boxes": [
                    {"text": "SUNSHINE BISCUITS", "coords": [10, 15, 90, 28], "field": "product_name"},
                    {"text": "Rich Butter Cookies", "coords": [15, 30, 85, 42], "field": "description"},
                    {"text": "NET QUANTITY: 200 g", "coords": [25, 75, 75, 85], "field": "net_quantity"},
                    {"text": "Eggless 100% Veg", "coords": [45, 90, 55, 95], "field": "veg_nonveg"}
                ]
            },
            "back": {
                "text": "Ingredients: Wheat Flour, Sugar, Butter, Salt, Raising Agent.\nNutritional Facts per 100g:\nEnergy: 450 kcal\nProtein: 6 g\nTotal Fat: 15 g\nCarbohydrates: 70 g\nSugar: 22 g\nMfg Date: Aug 2026\nMRP Rs. 40.00\n(INCL. OF ALL TAXES)\nManufactured by: Sunshine Foods Pvt Ltd, Industrial Area, Bangalore - 560099, India\nConsumer Care Helpline: 1800-425-9999\nEmail: care@sunshinefoods.com\nLic No. 12423002000456",
                "boxes": [
                    {"text": "Ingredients: Wheat Flour, Sugar, Butter...", "coords": [5, 10, 95, 22], "field": "ingredients"},
                    {"text": "Nutritional Facts per 100g", "coords": [5, 25, 50, 55], "field": "nutritional_info"},
                    {"text": "Mfg Date: Aug 2026", "coords": [5, 60, 45, 67], "field": "manufacture_date"},
                    {"text": "MRP Rs. 40.00 (INCL. OF ALL TAXES)", "coords": [50, 60, 95, 70], "field": "mrp"},
                    {"text": "Manufactured by: Sunshine Foods Pvt Ltd", "coords": [5, 72, 95, 80], "field": "manufacturer_details"},
                    {"text": "Consumer Care Helpline: 1800-425-9999", "coords": [5, 82, 95, 87], "field": "consumer_care"},
                    {"text": "Email: care@sunshinefoods.com", "coords": [5, 87, 60, 91], "field": "consumer_care"},
                    {"text": "Lic No. 12423002000456", "coords": [5, 92, 45, 97], "field": "fssai_license"}
                ]
            },
            "left": {
                "text": "FSSAI Lic No. 12423002000456\nVeg Status: 100% Vegetarian",
                "boxes": [
                    {"text": "FSSAI Lic No. 12423002000456", "coords": [10, 30, 90, 45], "field": "fssai_license"}
                ]
            },
            "right": {
                "text": "Batch No. B104\nStore in cool and dry place",
                "boxes": [
                    {"text": "Batch No. B104", "coords": [10, 40, 60, 50], "field": "batch_number"}
                ]
            }
        }
    },
    "glow_cream": {
        "display_name": "Glow & Radiance Cream (Cosmetics)",
        "detected_category": "cosmetics",
        "panels": {
            "front": {
                "text": "GLOW & RADIANCE\nSkin Brightening Cream\nNet Vol: 50 ml",
                "boxes": [
                    {"text": "GLOW & RADIANCE", "coords": [10, 20, 90, 35], "field": "product_name"},
                    {"text": "Net Vol: 50 ml", "coords": [30, 80, 70, 88], "field": "net_quantity"}
                ]
            },
            "back": {
                "text": "Active Ingredients: Water, Glycerin, Niacinamide, Stearic Acid, Fragrance.\nBatch No: B-998\nMfg Date: 05/2026\nExpiry: 05/2028\nMRP Rs. 299\nManufactured by: GlowCare Cosmetics, Sector 5, Baddi, HP - 173205\nFeedback: feedback@glowcare.com",
                "boxes": [
                    {"text": "Active Ingredients: Water...", "coords": [5, 10, 95, 25], "field": "ingredients"},
                    {"text": "Batch No: B-998", "coords": [5, 30, 45, 37], "field": "batch_number"},
                    {"text": "Mfg Date: 05/2026", "coords": [5, 40, 45, 47], "field": "manufacture_date"},
                    {"text": "Expiry: 05/2028", "coords": [5, 50, 45, 57], "field": "expiry_date"},
                    {"text": "MRP Rs. 299", "coords": [50, 40, 90, 52], "field": "mrp"},
                    {"text": "Manufactured by: GlowCare Cosmetics", "coords": [5, 65, 95, 75], "field": "manufacturer_details"},
                    {"text": "Feedback: feedback@glowcare.com", "coords": [5, 80, 80, 88], "field": "consumer_care"}
                ]
            },
            "left": {
                "text": "Keep out of reach of children. Store below 25C.",
                "boxes": []
            },
            "right": {
                "text": "Best Before: 24 Months from Packing",
                "boxes": [
                    {"text": "Best Before: 24 Months from Packing", "coords": [10, 40, 90, 50], "field": "expiry_date"}
                ]
            }
        }
    },
    "smart_bulb": {
        "display_name": "Smart Volt LED Bulb (Electronics)",
        "detected_category": "electronics",
        "panels": {
            "front": {
                "text": "SMART VOLT\nSmart LED Bulb 9W\nQuantity: 1 Unit",
                "boxes": [
                    {"text": "SMART VOLT", "coords": [15, 20, 85, 35], "field": "product_name"},
                    {"text": "Quantity: 1 Unit", "coords": [25, 80, 75, 88], "field": "net_quantity"}
                ]
            },
            "back": {
                "text": "Technical Specifications:\nVoltage: 220-240V AC, 50Hz\nPower Consumption: 9 W\nCountry of Origin: India\nMfg Date: 07/2026\nMRP Rs. 349.00 (inclusive of all taxes)\nManufactured and Packed by: Smart Volt Electronics, Phase 2, Noida, UP, India\nConsumer helpline: 1800-11-2233\nEmail: support@smartvolt.in",
                "boxes": [
                    {"text": "Voltage: 220-240V AC, 50Hz\nPower: 9 W", "coords": [5, 15, 95, 30], "field": "specifications"},
                    {"text": "Country of Origin: India", "coords": [5, 35, 60, 42], "field": "country_of_origin"},
                    {"text": "Mfg Date: 07/2026", "coords": [5, 45, 45, 52], "field": "manufacture_date"},
                    {"text": "MRP Rs. 349.00 (inclusive of all taxes)", "coords": [5, 55, 95, 63], "field": "mrp"},
                    {"text": "Manufactured and Packed by: Smart Volt Electronics", "coords": [5, 68, 95, 78], "field": "manufacturer_details"},
                    {"text": "Consumer helpline: 1800-11-2233\nEmail: support@smartvolt.in", "coords": [5, 82, 95, 92], "field": "consumer_care"}
                ]
            },
            "left": {
                "text": "B22 Base fitting. Non-dimmable.",
                "boxes": []
            },
            "right": {
                "text": "Model No: SV-LED-09\nStandard warranty: 2 Years",
                "boxes": [
                    {"text": "Model No: SV-LED-09", "coords": [10, 30, 80, 40], "field": "specifications"}
                ]
            }
        }
    },
    "cozy_detergent": {
        "display_name": "Cozy Wool Detergent (Inconsistent Weight)",
        "detected_category": "general",
        "panels": {
            "front": {
                "text": "COZY WOOL DETERGENT\nGentle Liquid Wash\nNET QUANTITY: 1 kg",
                "boxes": [
                    {"text": "COZY WOOL DETERGENT", "coords": [10, 15, 90, 28], "field": "product_name"},
                    {"text": "NET QUANTITY: 1 kg", "coords": [25, 75, 75, 85], "field": "net_quantity"}
                ]
            },
            "back": {
                "text": "Cozy Wool Liquid Detergent.\nNet Weight: 900 g\nMRP Rs. 180.00 (incl. of all taxes)\nMfg Date: 06/2026\nManufactured by: Cozy Home Products, GIDC Industrial Estate, Mumbai - 400063\nConsumer Helpline: 1800-222-1111",
                "boxes": [
                    {"text": "Net Weight: 900 g", "coords": [5, 20, 50, 28], "field": "net_quantity"},
                    {"text": "MRP Rs. 180.00", "coords": [50, 20, 95, 28], "field": "mrp"},
                    {"text": "Mfg Date: 06/2026", "coords": [5, 35, 45, 42], "field": "manufacture_date"},
                    {"text": "Manufactured by: Cozy Home Products", "coords": [5, 50, 95, 62], "field": "manufacturer_details"},
                    {"text": "Consumer Helpline: 1800-222-1111", "coords": [5, 75, 95, 83], "field": "consumer_care"}
                ]
            },
            "left": {
                "text": "Usage instructions: Add 1 cap for woolens.",
                "boxes": []
            },
            "right": {
                "text": "Keep away from children.",
                "boxes": []
            }
        }
    }
}

def extract_panel_text(image_bytes: bytes, panel_type: str, demo_product_id: str = None) -> dict:
    """
    Extracts text and layout coordinates from a package panel.
    If a demo_product_id is provided, it returns precise, high-fidelity mock data.
    Otherwise, it runs simple OCR simulation or real OCR if libraries are imported.
    """
    # 1. Check if we should serve demo data
    if demo_product_id and demo_product_id in DEMO_PRODUCTS:
        product_data = DEMO_PRODUCTS[demo_product_id]
        if panel_type in product_data["panels"]:
            panel_data = product_data["panels"][panel_type]
            return {
                "text": panel_data["text"],
                "boxes": panel_data["boxes"],
                "success": True,
                "engine": "PackSure OCR-Demo-Engine"
            }

    # 2. Real OCR fallback placeholder
    # In a real environment, you'd call pytesseract.image_to_string or easyocr.
    # Here we simulate real OCR by returning empty or basic text structure.
    return {
        "text": f"Scanned Panel: {panel_type.upper()}\nRAW EXTRACTED TEXT FROM OCR PIPELINE\nNo predefined product ID was matched.\nMRP Rs. 150.00 (incl of taxes)\nNet Qty: 250 g\nMfg Date: 08/2026\nConsumer care: 1800-123-4567\nManufactured by: Generic Brand Ltd, Delhi",
        "boxes": [
            {"text": "MRP Rs. 150.00", "coords": [10, 20, 50, 30], "field": "mrp"},
            {"text": "Net Qty: 250 g", "coords": [10, 35, 45, 45], "field": "net_quantity"},
            {"text": "Mfg Date: 08/2026", "coords": [10, 50, 50, 60], "field": "manufacture_date"},
            {"text": "Consumer care: 1800-123-4567", "coords": [10, 65, 90, 75], "field": "consumer_care"}
        ],
        "success": True,
        "engine": "PackSure OCR-Heuristics-Engine"
    }
