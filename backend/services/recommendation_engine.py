# Standalone database of alternative products for recommendations
CATALOG = [
    {
        "id": "alt-cookies-1",
        "name": "Oatmeal Fibre Cookies",
        "brand": "HealthyLife",
        "category": "food",
        "health_score": 82,
        "nutrition": {
            "sugar": "6 g",
            "sodium": "120 mg",
            "sat_fat": "3 g",
            "protein": "8 g",
            "fibre": "7 g",
            "energy": "380 kcal"
        },
        "why_better": "Provides 70% less added sugar and over 3x the dietary fibre compared to your scanned biscuits.",
        "purchase_url": "https://www.bigbasket.com/"
    },
    {
        "id": "alt-cookies-2",
        "name": "Whole Grain Butter Thins",
        "brand": "GrainPantry",
        "category": "food",
        "health_score": 75,
        "nutrition": {
            "sugar": "9 g",
            "sodium": "150 mg",
            "sat_fat": "4.5 g",
            "protein": "7 g",
            "fibre": "5 g",
            "energy": "410 kcal"
        },
        "why_better": "Contains half the sugar content and higher dietary fibre.",
        "purchase_url": "https://www.jiomart.com/"
    },
    {
        "id": "alt-cosm-1",
        "name": "HydraPure Organic Cream",
        "brand": "HydraPure",
        "category": "cosmetics",
        "health_score": 85,
        "nutrition": {
            "sugar": "0 g",
            "sodium": "0 mg",
            "sat_fat": "1 g",
            "protein": "0 g",
            "fibre": "0 g",
            "energy": "0 kcal"
        },
        "why_better": "Formulated with zero palm oil derivatives or synthetic chemical fillers.",
        "purchase_url": "https://www.nykaa.com/"
    },
    {
        "id": "alt-cosm-2",
        "name": "Natural Aloe Soothing Gel",
        "brand": "Organics Ltd",
        "category": "cosmetics",
        "health_score": 80,
        "nutrition": {
            "sugar": "0 g",
            "sodium": "0 mg",
            "sat_fat": "0.5 g",
            "protein": "0 g",
            "fibre": "0 g",
            "energy": "0 kcal"
        },
        "why_better": "Uses organic plant-based stabilizers instead of chemical emulsifiers.",
        "purchase_url": "https://www.amazon.in/"
    },
    {
        "id": "alt-deterg-1",
        "name": "Eco-Green Liquid Wash",
        "brand": "EcoClean",
        "category": "general",
        "health_score": 88,
        "why_better": "Biodegradable, plant-based surfactants that are hypoallergenic.",
        "purchase_url": "https://www.blinkit.com/"
    }
]

def get_better_alternatives(category: str, current_score: int) -> list:
    """
    Filters the catalog for products in the same category that have a
    strictly higher health score than the scanned item.
    """
    alternatives = []
    for item in CATALOG:
        if item["category"] == category and item["health_score"] > current_score:
            alternatives.append(item)
    
    # Sort alternatives by health score descending
    alternatives.sort(key=lambda x: x["health_score"], reverse=True)
    return alternatives[:2]
