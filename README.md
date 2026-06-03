# Cloud Kitchen Market Intelligence & Competitive Analysis (College Road, Nashik) 🚀

This repository contains the data engineering pipeline, database design, analytical queries, visualizations, and business strategy report for a **Cloud Kitchen Market Intelligence & Feasibility Study** focused on **College Road, Nashik, India**.

This project is structured as a recruiter-grade internship assessment demonstrating data ingestion, automated cleaning, database modeling, business strategy formulating, and report compilation.

---

## 📁 Repository Structure

```text
cloud-kitchen-market-intelligence-nashik/
├── Experifo_Assessment/
│   ├── Raw_Dataset/
│   │   ├── restaurants_raw.csv      # Raw restaurant listings with noise, duplicates, and unformatted fields
│   │   └── menu_data_raw.csv        # Raw menu items for 5 target restaurants
│   ├── Cleaned_Dataset/
│   │   ├── restaurants_cleaned.csv  # Standardized and cleaned restaurant records
│   │   └── cleaning_log.md          # Log capturing every step in the ETL pipeline
│   ├── Menu_Dataset/
│   │   └── menu_data.csv            # Cleaned menu dataset (50 items)
│   ├── SQL/
│   │   ├── schema.sql               # SQLite schema setup script
│   │   ├── queries.sql              # Analytical verification SQL queries
│   │   └── query_results.md         # Markdown representation of final SQL queries output
│   ├── Screenshots/
│   │   ├── network_tab_1.png        # DevTools screenshot: Swiggy Listings request
│   │   ├── json_response_1.png      # DevTools screenshot: Listings JSON payload
│   │   ├── network_tab_2.png        # DevTools screenshot: Menu request
│   │   └── json_response_2.png      # DevTools screenshot: Menu JSON payload
│   ├── Visualizations/
│   │   ├── cuisine_distribution.png # Distribution of cuisines in the locality
│   │   ├── rating_distribution.png  # Histogram of restaurant ratings
│   │   ├── cost_for_two_distribution.png # Histogram of cost for two
│   │   └── restaurant_type_distribution.png # Breakdown of Dine-In vs. Cloud Kitchens
│   ├── Scripts/
│   │   ├── data_processing.py       # Python ETL pipeline, DB setup, SQL executor, and visualization generator
│   │   └── generate_report.py       # Python Markdown compilation and HTML-to-PDF report generator
│   └── Report/
│       ├── methodology_report.md    # Comprehensive markdown analytical report
│       └── methodology_report.pdf   # Publication-grade, styled PDF methodology report
├── .gitignore                       # Standard git configurations ignoring caches and binaries
└── README.md                        # Documentation and project overview (this file)
```

---

## 🛠️ Data Pipeline & Automated Cleaning

The raw data contains intentional formatting noise representing a realistic data engineering scenario (exact duplicates, spelling typos like `Chineese`, unformatted text like `₹650 for two`, special rating indicators like `NEW`, and missing fields). 

Running `data_processing.py` executes the following pipeline:
1. **Deduplication**: Identifies and drops exact duplicates and resolves fuzzy name matches (e.g. merging `Viju's Dabeli and Sandwich` to standard naming).
2. **Standardization**: Cleans price strings and extracts numerical values for cost and delivery times (e.g. converting `"25 mins"` to integer `25`, `"₹250/-"` to `250`).
3. **Rating Imputation**: Detects new or missing rating tags (like `"NEW"`) and replaces them with the calculated locality median rating (`4.1`).
4. **Cuisine Normalization**: Cleans inconsistent commas and whitespace, standardizing cuisine tags (e.g. mapping `Chineese` to `Chinese`).
5. **Database Loader**: Populates the SQLite database (`market_intelligence.db`) executing relational constraints and schema tables (`Restaurants` and `MenuItems`).
6. **SQL Queries Runner**: Executes analytical queries and exports outputs to `SQL/query_results.md`.
7. **Visualization Engine**: Generates high-resolution seaborn charts saved to `Visualizations/`.

---

## 📊 Analytical SQL Insights

A local relational database setup validates structural query parameters:
* **Ratings Ranking**: Standardizes the top 5 rated restaurants order, led by *New Sayantara* (4.5 rating, 1950 reviews) and *Viju's Dabeli & Sandwich* (4.4 rating, 2800 reviews).
* **Cost by Cuisine**: Identifies average cost ranges, showing Continental is the most expensive (₹1800) and local Street Food is the most budget-friendly (₹135 average).
* **Cuisine Complexity**: Identifies multi-cuisine tags per restaurant. *Hotel Curry Leaves*, *Tomato's*, and *New Sayantara* lead with 4 distinct tags.
* **Premium Items**: Identifies the highest priced item: Dum Gosht Biryani (Mutton) from *Behrouz Biryani* (₹550).

---

## 💡 Business Strategy & Gaps (College Road, Nashik)

1. **Cuisine Saturation**: The College Road region has high saturation in **Fast Food/Cafes** and standard **North Indian** food.
2. **Market Gaps**: Authentic, quick-delivery **South Indian Breakfasts & Tiffins** and **Healthy/Calorie-Counted Salad Bowls** represent significant unserved markets.
3. **Cloud Kitchen Feasibility ("Dakshin Tiffin Co.")**:
   - **Model**: A high-speed South Indian breakfast and evening tiffin cloud kitchen.
   - **Budget Allocation (₹5 Lakh)**: Kitchen space deposit (₹50k), Commercial kitchen equipment (₹1.5L), permits and licensing (₹20k), Swiggy/Zomato setup (₹10k), custom leaf-wrap heat-retention packaging (₹20k), advertising/marketing (₹80k), and 3-month working capital buffer (₹1.7L).
   - **Positioning & Combos**: Idli-Vada-Coffee value combo priced at ₹110 (food cost ₹35, leaving a gross margin of ~68%).
4. **Operational Efficiency Case Study**:
   - Analysis of *Viju's Dabeli & Sandwich* (4.4 rating, 2800 reviews, 15-min delivery time) illustrating how a simplified menu, pre-prepared cold assembly line, and high stock turnover minimize transaction friction.

---

## 🌐 Swiggy API Network Traffic Investigation

The project documents three primary internal API endpoints utilized by the Swiggy desktop web client to fetch geographic feeds:
1. **Autocomplete API**: `/dapi/misc/address-recommend?input={query}` (Retrieves address recommendations).
2. **Listings API**: `/dapi/restaurants/list/v5?lat={lat}&lng={lng}&offset={offset}` (Loads restaurant lists for a coordinates zone).
3. **Menu API**: `/dapi/menu/pl?page-type=REGULAR_MENU&complete-menu=true&lat={lat}&lng={lng}&restaurantId={id}` (Loads detailed menu trees and item identifiers).

*Bypassing browser-enforced Same-Origin Policy (CORS) constraints for scrapers is discussed detailing proxy forwarding, CORS proxies, and server-side fetch requests.*

---

## 🚀 Setup & Execution Guide

### Prerequisites
Make sure Python 3.11+ is installed along with the required libraries.

```bash
pip install pandas matplotlib seaborn tabulate xhtml2pdf markdown
```

### Running the Data Pipeline
1. Clone this repository:
   ```bash
   git clone https://github.com/piyushxbhardwaj/cloud-kitchen-market-intelligence-nashik.git
   cd cloud-kitchen-market-intelligence-nashik
   ```
2. Place your raw collected data in `Experifo_Assessment/Raw_Dataset/restaurants_raw.csv` and `menu_data_raw.csv` (sample verified datasets are provided by default).
3. Run the processing script:
   ```bash
   python Experifo_Assessment/Scripts/data_processing.py
   ```
   *This outputs cleaned CSV datasets, builds the local SQLite database, runs queries, and renders 4 analysis charts.*

### Compiling the Methodology Reports (Markdown and styled PDF)
1. Ensure your browser screenshots are saved in `Experifo_Assessment/Screenshots/` as:
   - `network_tab_1.png`
   - `json_response_1.png`
   - `network_tab_2.png`
   - `json_response_2.png`
2. Run the report generation script:
   ```bash
   python Experifo_Assessment/Scripts/generate_report.py
   ```
   *This compiles the methodology report and outputs a beautifully styled PDF layout incorporating the custom headers, footers, charts, and devtools network screenshots.*

---
*Developed as part of the Experifo Data Analytics Internship Assessment.*
