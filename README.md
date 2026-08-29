# PackSure AI ◈ Compliance & Consumer Intelligence Platform

**PackSure AI** is an AI-powered packaged commodity compliance intelligence platform built to automate packaging audits. By capturing or uploading package images (front, back, sides), the system automatically validates declarations against legal metrology rules, identifies FSSAI requirements, highlights cross-panel conflicts, and generates inspection-ready compliance scores, printable reports, and nutritional intelligence diagnostics.

---

## 🚀 Key Feature Highlights

1. **⚖️ Layer 1 — Legal Metrology Compliance:**
   - **Multi-Panel Consistency Checks:** Automatically detects conflicting declarations across panels (e.g., net quantity listed as "1 kg" on the front but "900 g" on the back).
   - **Interactive Package Digital Twin:** Renders the scanned panels with interactive bounding boxes showing OCR text and mapped metrology rules on hover.
   - **Weighted Scoring Engine:** Calculates a transparent score (0-100) based on severity weights of missing declarations or formatting issues.
   - **Pre-Market Sandbox:** Allows manufacturers to input and test text configurations of labels before printing to ensure conformity.
   - **Configurable rules.json Matrix:** Policy checks are parsed dynamically via regular expressions in a central rule database.

2. **🥗 Layer 2 — Consumer Intelligence: HealthLens:**
   - **Health Score Dial:** Deducts scores based on threshold values of risk nutrients (added sugars, sodium, saturated fat) per 100g/ml based on FSSAI guidelines.
   - **Ingredient Classifier:** Categorizes ingredient list texts into Base Ingredients, Added Sweeteners, Saturated Fats/Oils (such as palm oil), and Additives/Preservatives.
   - **🍽️ Portion Size Calculator Widget:** Dynamic widget that allows users to adjust portion sizes (e.g., ½ serving, 1 serving, custom grams) and recalculates nutritional metrics instantly.

3. **🤖 Layer 3 — PackSure Guide Chatbot:**
   - **Context-Aware AI Assistant:** Sliding chat drawer that uses the scanned product's compliance, ingredients, and nutritional results as a safe prompt context to answer specific user queries.
   - **Quick-Chips:** Suggestion buttons for instant explanations (*"Why this score?"*, *"Is this product healthy?"*, *"Explain ingredients"*, *"Why alternative?"*).
   - **Safety Blocks:** Enforces safety guidelines preventing personalized medical diagnostic advice.

4. **🔄 Layer 4 — Smart Alternatives & Purchase Links:**
   - **Healthier Matches:** Compares nutritional scores of the scanned item against other products in the same category.
   - **Retailer buy links 🛒:** Renders direct redirection links to retailer portals (*BigBasket*, *Nykaa*, *Amazon*) to choose a healthier option immediately.

5. **⚡ Zero-Dependency Offline Standalone Mode:**
   - Includes **`packsure_standalone.html`** in the root directory. Double-clicking this file runs the entire application fully offline in any browser (powered by client-side React and Babel), requiring no Python or Node.js setup!

---

## 🛠️ Project Structure

```text
packsure-ai/
├── README.md                       # Comprehensive guide
├── packsure_standalone.html        # Zero-dependency offline build
├── backend/
│   ├── main.py                     # FastAPI backend server with /api/chat route
│   ├── rules.json                  # Legal metrology compliance rules database
│   ├── requirements.txt            # Python dependencies
│   ├── index.html                  # In-browser Babel React UI wrapper
│   └── services/
│       ├── ocr_engine.py           # OCR preset processor
│       ├── extractor.py            # Regex text structuring
│       ├── rule_engine.py          # Category classifier
│       ├── cross_panel.py          # Multi-panel consistency checks
│       ├── score_engine.py         # Metrology scoring
│       ├── nutrition_engine.py     # Layer 2 FSSAI HealthScore
│       ├── ingredient_analyzer.py  # Ingredients parser
│       ├── recommendation_engine.py# Alternatives database & retail link engine
│       └── chatbot_service.py      # PackSure Guide Context QA logic
└── frontend/
    ├── index.html                  # Production index
    ├── package.json                # Node modules and packages config
    ├── vite.config.js              # Vite server config
    ├── tailwind.config.js          # Tailwind theme configurations
    ├── postcss.config.js           # PostCSS compiler config
    ├── .env.example                # Frontend environment example
    ├── public/
    │   ├── manifest.json           # PWA launcher details
    │   ├── sw.js                   # Caching service worker
    │   ├── icon-192.jpg            # Launcher icon (192px)
    │   └── icon-512.jpg            # Launcher icon (512px)
    └── src/
        ├── main.jsx                # React app mount
        ├── index.css               # Scanner animations and global style imports
        └── App.jsx                 # Modular Vite React client dashboard code
```

---

## 💻 Running the Platform Locally

### Option A: Zero Setup (Offline Client)
Simply double-click the **[`packsure_standalone.html`](./packsure_standalone.html)** file inside the project folder. It loads React in-browser via CDN and is fully functional.

---

### Option B: Running the Python Backend Server (FastAPI)

1. Open your terminal and navigate to the backend directory:
   ```bash
   cd backend
   ```
2. Set up a virtual environment and install packages:
   ```bash
   python -m venv venv
   # Activate on Windows:
   venv\Scripts\activate
   # Activate on macOS/Linux:
   source venv/bin/activate

   # Install requirements:
   pip install -r requirements.txt
   ```
3. Run the FastAPI development server:
   ```bash
   python main.py
   ```
   *The backend will boot on **`http://localhost:8000`**. Visiting this URL directly opens the developer client.*

---

### Option C: Running the Vite + React Frontend Development Client

1. Open a new terminal and navigate to the frontend directory:
   ```bash
   cd frontend
   ```
2. Copy the environment template:
   ```bash
   cp .env.example .env
   ```
3. Install dependencies:
   ```bash
   npm install
   ```
4. Start the Vite server:
   ```bash
   npm run dev
   ```
   *The modular UI dashboard will run on **`http://localhost:5173`**.*
