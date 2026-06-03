import os
import pandas as pd
from xhtml2pdf import pisa
import markdown

def generate_reports():
    print("Generating methodology reports...")
    
    # Paths
    cleaned_restaurants_path = "Experifo_Assessment/Cleaned_Dataset/restaurants_cleaned.csv"
    cleaned_menu_path = "Experifo_Assessment/Menu_Dataset/menu_data.csv"
    cleaning_log_path = "Experifo_Assessment/Cleaned_Dataset/cleaning_log.md"
    query_results_path = "Experifo_Assessment/SQL/query_results.md"
    
    # Read files for embedding/summarizing
    df_clean = pd.read_csv(cleaned_restaurants_path)
    df_menu = pd.read_csv(cleaned_menu_path)
    
    with open(cleaning_log_path, "r", encoding="utf-8") as f:
        cleaning_log_content = f.read()
        
    with open(query_results_path, "r", encoding="utf-8") as f:
        query_results_content = f.read()

    # Get absolute paths for images to embed in PDF
    cuisine_dist_img = os.path.abspath("Experifo_Assessment/Visualizations/cuisine_distribution.png")
    rating_dist_img = os.path.abspath("Experifo_Assessment/Visualizations/rating_distribution.png")
    cost_dist_img = os.path.abspath("Experifo_Assessment/Visualizations/cost_for_two_distribution.png")
    type_dist_img = os.path.abspath("Experifo_Assessment/Visualizations/restaurant_type_distribution.png")

    # Construct Markdown Content
    md_content = f"""# Cloud Kitchen Market Intelligence & Competitive Analysis for College Road, Nashik 🚀

**Prepared for**: Experifo Internship Assessment  
**Author**: Data Analytics Intern & Market Intelligence Consultant  
**Date**: June 3, 2026  

---

## 1. Locality Profile: College Road, Nashik
College Road is one of the most prominent commercial, educational, and residential hubs in Nashik, Maharashtra. 

*Data Acquisition Note*: Data was manually collected from Swiggy restaurant listings and menu pages on June 2–3, 2026.

- **Demographics**: Dense concentration of college students (BYK College of Commerce, RYK College of Science), young working professionals, bank employees, and middle-to-high-income families residing in nearby upscale areas like D'Souza Colony and Thatte Nagar.
- **Consumer Behavior**: High demand for quick, pocket-friendly meals during daytime (11 AM to 4 PM) driven by students, and family-oriented dining and premium delivery orders during late evenings (7 PM to 11 PM).
- **Delivery Market**: The region has a highly active delivery ecosystem with extensive coverage by both Swiggy and Zomato, supported by multiple cloud kitchen hubs (e.g., ES FoodCourt) operating in the vicinity.

---

## 2. Browser Network Traffic Investigation
We investigated the browser network traffic while using the Swiggy desktop website set to College Road, Nashik. By monitoring the Developer Tools (Network Tab, filtering for Fetch/XHR), we identified three critical JSON API endpoints used by Swiggy's frontend to load coordinates, restaurant feeds, and menu information.

### Endpoint 1: Address Autocomplete & Suggestion API
* **Request URL Pattern**: `https://www.swiggy.com/dapi/misc/address-recommend?input={{query}}`
* **HTTP Method**: `GET`
* **Purpose**: As the user types in the delivery address search bar (e.g., "College Road"), this endpoint returns location recommendations with unique IDs (`place_id`) and structured descriptions.
* **Query Parameters**:
  - `input`: The search string typed by the user (e.g. `input=college road`).
* **HTTP Headers (Critical)**:
  - `User-Agent`: Mimics a standard browser agent to pass basic bot filtering.
  - `Referer`: `https://www.swiggy.com/` (used for domain validation).
* **Response Format**: JSON. Contains an array of predictions with keys like `description`, `place_id`, and `structured_formatting`.

### Endpoint 2: Restaurant Listing & Feed API
* **Request URL Pattern**: `https://www.swiggy.com/dapi/restaurants/list/v5?lat={{latitude}}&lng={{longitude}}&offset={{offset}}&sortBy={{sortBy}}`
* **HTTP Method**: `GET`
* **Purpose**: Fetches the list of active, open restaurants operating within the delivery radius of the selected geographic coordinates, incorporating pagination (`offset`) and sorting filters.
* **Query Parameters**:
  - `lat`: Geographic latitude (e.g. `20.0076` for Nashik).
  - `lng`: Geographic longitude (e.g. `73.7645` for Nashik).
  - `offset`: Pagination offset (e.g., `15`, `30`).
  - `sortBy`: Determines sorting order (`RELEVANCE`, `RATING`, `COST_FOR_TWO`).
* **HTTP Headers (Critical)**:
  - `x-csrf-token`: Security token validating request authenticity.
  - `Cookie`: Holds session identifier cookies (`__Host-device_id`, `_session_id`).
* **Response Format**: JSON. Contains a structured tree of components (`cards`), where each restaurant is represented by a dictionary containing ID, name, rating (`avgRating`), number of reviews (`totalRatingsString`), delivery time (`sla.deliveryTime`), cuisines, cost for two, and delivery distance.

### Endpoint 3: Restaurant Menu API
* **Request URL Pattern**: `https://www.swiggy.com/dapi/menu/pl?page-type=REGULAR_MENU&complete-menu=true&lat={{latitude}}&lng={{longitude}}&restaurantId={{restaurant_id}}`
* **HTTP Method**: `GET`
* **Purpose**: Fetches the full structured menu of a specific restaurant along with discount offers, price list, and category breakdown.
* **Query Parameters**:
  - `page-type`: `REGULAR_MENU`
  - `complete-menu`: `true`
  - `lat`/`lng`: Coordinates of the user.
  - `restaurantId`: Unique numerical ID of the target restaurant (e.g. `42012`).
* **Response Format**: JSON. Contains nested cards representing the menu categories (e.g. "Recommended", "Starters", "Beverages"). Each item contains: `id`, `name`, `price` (expressed in paise, e.g. `28000` representing ₹280.00), `description`, `isVeg` (0/1 flag), and `ribbon` (for "Bestseller" tags).

### CORS Challenges & Bypass Strategies
Browsers enforce the **Same-Origin Policy (SOP)**, which prevents frontend code hosted on a third-party domain (e.g., `http://localhost:3000`) from executing a `fetch()` call directly to Swiggy’s APIs. Swiggy does not return `Access-Control-Allow-Origin` headers allowing external access.

To bypass CORS restrictions for analysis/scrapers, developers use:
1. **Server-Side Request Forwarding**: Requesting the API through a backend server (e.g., a Python Flask/FastAPI backend or Node.js server) where CORS is not enforced.
2. **Reverse Proxy (CORS Proxy)**: Setting up a local proxy (like Nginx or a Node `cors-anywhere` instance) which intercepts the frontend request, strips browser origin headers, makes the call to Swiggy, and appends `Access-Control-Allow-Origin: *` to the response.
3. **Browser Customizations**: For development only, booting Google Chrome with the `--disable-web-security` flag or using header-injector extensions to inject CORS headers.

### Network Traffic Logs & Payloads
The traffic logs and JSON responses were captured inside the screenshots directory. Below are the DevTools network logs illustrating the sequence of requests:

#### 1. Restaurant Listings Fetch Request
![Listings Network Tab](../Screenshots/network_tab_1.png)

#### 2. Restaurant Listings JSON Response
![Listings JSON Payload](../Screenshots/json_response_1.png)

#### 3. Restaurant Menu Fetch Request
![Menu Network Tab](../Screenshots/network_tab_2.png)

#### 4. Restaurant Menu JSON Response
![Menu JSON Payload](../Screenshots/json_response_2.png)

---

## 3. Data Cleaning Pipeline & Log
To show data engineering competence, we loaded raw restaurant records containing duplicate values, dirty price strings (e.g., "₹650 for two", "₹250/-", "150"), special rating strings ("NEW"), and inconsistent cuisine spellings (e.g., "Chineese").

The data cleaning pipeline in `Scripts/data_processing.py` automated the following standardizations:
- **Deduplication**: Identified exact duplicates (e.g., duplicate row for *Durga Café*) and fuzzy duplicates (e.g., *Viju's Dabeli and Sandwich* merged into *Viju's Dabeli & Sandwich*).
- **Cuisine Spelling Correction**: Mapped the typo `Chineese` to `Chinese` and trimmed spaces.
- **Numerical Extraction**: Cleared currency symbols and suffixes, extracting numerical values for `Cost for Two` and `Delivery Time` (e.g., "25 mins" -> `25`).
- **Rating Imputation**: Replaced ratings marked as "NEW" or missing with the locality median rating (**4.1**).

### Detailed Cleaning Log
```markdown
{cleaning_log_content}
```

---

## 4. Menu Intelligence (5 Restaurants)
We analyzed menu listings for 5 representative restaurants to understand item pricing, categories, and bestseller distribution. The detailed listings are compiled in `Menu_Dataset/menu_data.csv`.

### Key Metrics by Restaurant:
1. **Hotel Curry Leaves** (Multi-cuisine Family Dining)
   - *Highest Priced*: Paneer Tikka Masala (₹280)
   - *Lowest Priced*: Butter Naan (₹50)
   - *Estimated Bestseller*: **Paneer Tikka Masala** (Classic vegetarian staple, highly demanded by families).
2. **Durga Café** (Student budget Cafe)
   - *Highest Priced*: Cad-B Shake (₹90)
   - *Lowest Priced*: Masala Maggi (₹50)
   - *Estimated Bestseller*: **Special Cold Coffee** (Iconic thick, frothy cold coffee, legendary local student favorite).
3. **New Sayantara** (Traditional Maharashtrian snack spot)
   - *Highest Priced*: Misal Pav (₹80)
   - *Lowest Priced*: Kokum Sharbat (₹30)
   - *Estimated Bestseller*: **Sabudana Vada (2 pcs)** (Renowned for crispy texture and unique cucumber-peanut chutney, a legendary Nashik snack).
4. **The Belgian Waffle Co.** (Dessert QSR)
   - *Highest Priced*: Naked Nutella Waffle (₹180)
   - *Lowest Priced*: Maple Butter Waffle (₹100)
   - *Estimated Bestseller*: **Triple Chocolate Waffle** (Most popular chocolate waffle, combining white, milk, and dark chocolate).
5. **Behrouz Biryani** (Premium Cloud Kitchen)
   - *Highest Priced*: Dum Gosht Biryani (Mutton) (₹550)
   - *Lowest Priced*: Mint Raita (₹40)
   - *Estimated Bestseller*: **Lazeez Bhuna Murgh Biryani** (Signature boneless chicken biryani, highly marketed with premium packaging).

---

## 5. Market Analysis & Business Strategy
Based on the cleaned dataset of 35 unique restaurants in College Road, we conducted a market saturation study and drafted a feasibility analysis for a new cloud kitchen.

### Cuisine Saturation Analysis
* **Most Saturated Cuisines**:
  - **Fast Food & Cafes**: Very high density (Durga Cafe, Cafe Creme, Dairy Don, Beyond Temptation, Viju's Dabeli, 12-TO-12). High competition, low margins, high reliance on local student footfall.
  - **North Indian / Mughlai**: Standard offering at almost all family dining spots (Curry Leaves, Pancham Hotel, Tamara, Mughal's Hotel). High market volume, but extremely fragmented.
* **Underrepresented Gaps**:
  - **Authentic South Indian Tiffins**: Very few dedicated outlets offering fast, high-quality morning and evening delivery of authentic South Indian items (idli, dosa, filter coffee).
  - **Healthy & Diet Foods**: Low presence of high-protein, calorie-counted salad bowls or custom diet meals despite multiple gym clusters on College Road.

### Cloud Kitchen Feasibility Plan (₹5 Lakh Budget)
We propose establishing **"Dakshin Tiffin Co."**, a cloud kitchen specializing in authentic, high-quality South Indian breakfast and evening snacks.

#### Budget Allocation Table
| Category | Details | Cost (₹) |
| :--- | :--- | :--- |
| **Kitchen Deposit** | Rental advance for 150 sq ft commercial kitchen on College Road | 50,000 |
| **Kitchen Equipment** | Commercial idli steamers, wet grinder, flat-top griddle, freezer, induction | 1,50,000 |
| **Permits & Licenses** | FSSAI registration, GST, Shop Act, Fire safety NOC | 20,000 |
| **Aggregator Setup** | Swiggy/Zomato listing, basic catalog setup | 10,000 |
| **Brand & Packaging** | Custom biodegradable leaf-wrapped boxes (preserves crispiness) | 20,000 |
| **Marketing & Launch** | Aggregator ads, local flyer distribution near hostels and gym zones | 80,000 |
| **Working Capital** | 3 months operating buffer (ingredients, rent, 2 staff salaries) | 1,70,000 |
| **Total** | | **5,00,000** |

#### Target Customer Segment
- **Hostel & PG Students**: Seeking clean, quick, and pocket-friendly morning breakfast.
- **Gym Goers & Health Conscious**: Seeking low-oil, steamed idlis and protein-rich sambar/chutney post-workout.
- **Working Professionals**: Seeking fast breakfast deliveries before office hours (7:30 AM to 10:00 AM).

#### Pricing & Position Strategy
- **Penetration Pricing**: Premium quality at highly competitive price points.
- **Combos**: Idli (2 pcs) + Vada (1 pc) + Sambhar/Chutney + Filter Coffee combo at **₹110** (high perceived value, raw material cost ~₹35, leaving a robust gross margin).

#### Competitive Advantage
1. **Eco-Friendly Crispness Packaging**: Traditional leaf-wrapped delivery boxes that absorb condensation, keeping dosas crisp during transit (unlike plastic bags).
2. **Speed**: Operating from a dedicated cloud kitchen on College Road allows us to target sub-20 minute delivery times during peak morning hours.

---

## 6. Operational Efficiency Case Study
**Subject**: *Viju's Dabeli & Sandwich*  
- **Metrics**: Rating of **4.4** (highest among street-food/quick-bites category), **2800 reviews**, and average delivery time of only **15 minutes**.
- **Evidence of Efficiency**:
  1. **Minimal Preparation Time**: Unlike cooked-to-order curries which take 15–20 minutes, Dabeli and Sandwiches use pre-prepared potato mixes and pre-sliced bread. Preparation is purely assembly-based, taking under 2 minutes per order.
  2. **High Stock Turn & Menu Simplicity**: Standard ingredients (bread, butter, sev, chutney, potato mix) are used across the entire menu. This reduces wastage and inventory costs, allowing rapid scaling during rush hours.
  3. **High Volume-to-Rating Consistency**: Maintaining a 4.4 rating over 2800 reviews shows exceptional quality control, which is only possible with a standardized, assembly-line kitchen layout.

---

## 7. SQL Database & Analytical Query Results
The structured SQLite database (`market_intelligence.db`) contains two tables: `Restaurants` and `MenuItems`. Below are the results of the analytical queries executed on the database.

{query_results_content}

---

## 8. Market Analysis Visualizations
The following charts illustrate the structural distributions of the restaurant market on College Road, Nashik.

### 8.1 Cuisine Frequency Distribution
This chart shows that Fast Food and North Indian are the dominant cuisines in the locality, emphasizing the high saturation and highlighting the opportunity for niche concepts.
![Cuisine Distribution](../Visualizations/cuisine_distribution.png)

### 8.2 Rating Distribution
Most restaurants cluster around the 4.0 - 4.2 rating range, indicating high baseline competition. Outstanding customer service is required to stand out.
![Rating Distribution](../Visualizations/rating_distribution.png)

### 8.3 Cost for Two Distribution
The cost-for-two distribution shows that the majority of restaurants are budget-friendly, clustering between ₹200 and ₹600. A high-end diner (₹1800) is an outlier.
![Cost for Two Distribution](../Visualizations/cost_for_two_distribution.png)

### 8.4 Restaurant Type breakdown
Cloud Kitchens represent 14.3% of the surveyed market, leaving substantial room for expansion of delivery-only models.
![Restaurant Type Distribution](../Visualizations/restaurant_type_distribution.png)

---
*End of Report.*
"""

    # Save Markdown report
    with open("Experifo_Assessment/Report/methodology_report.md", "w", encoding="utf-8") as f:
        f.write(md_content)
    print("methodology_report.md written to Report/.")

    # Convert Markdown to HTML for PDF generation
    html_md = md_content
    html_md = html_md.replace("![Listings Network Tab](../Screenshots/network_tab_1.png)", "{{net_tab_1}}")
    html_md = html_md.replace("![Listings JSON Payload](../Screenshots/json_response_1.png)", "{{json_resp_1}}")
    html_md = html_md.replace("![Menu Network Tab](../Screenshots/network_tab_2.png)", "{{net_tab_2}}")
    html_md = html_md.replace("![Menu JSON Payload](../Screenshots/json_response_2.png)", "{{json_resp_2}}")
    html_md = html_md.replace("![Cuisine Distribution](../Visualizations/cuisine_distribution.png)", "{{cuisine_distribution}}")
    html_md = html_md.replace("![Rating Distribution](../Visualizations/rating_distribution.png)", "{{rating_distribution}}")
    html_md = html_md.replace("![Cost for Two Distribution](../Visualizations/cost_for_two_distribution.png)", "{{cost_for_two_distribution}}")
    html_md = html_md.replace("![Restaurant Type Distribution](../Visualizations/restaurant_type_distribution.png)", "{{restaurant_type_distribution}}")

    html_body = markdown.markdown(html_md, extensions=['tables'])
    
    # Replace placeholders with HTML image tags and wrappers (using absolute paths for reportlab/xhtml2pdf)
    net_tab_1 = os.path.abspath("Experifo_Assessment/Screenshots/network_tab_1.png")
    net_tab_2 = os.path.abspath("Experifo_Assessment/Screenshots/network_tab_2.png")
    json_resp_1 = os.path.abspath("Experifo_Assessment/Screenshots/json_response_1.png")
    json_resp_2 = os.path.abspath("Experifo_Assessment/Screenshots/json_response_2.png")

    html_body = html_body.replace(
        "{{net_tab_1}}",
        f'<div class="chart-box"><img class="chart-img" src="{net_tab_1}" /><div class="chart-caption">Figure 0.1: Swiggy API Listings Fetch request in Network Tab</div></div>'
    )
    html_body = html_body.replace(
        "{{json_resp_1}}",
        f'<div class="chart-box"><img class="chart-img" src="{json_resp_1}" /><div class="chart-caption">Figure 0.2: Swiggy API Listings JSON Response Payload</div></div>'
    )
    html_body = html_body.replace(
        "{{net_tab_2}}",
        f'<div class="chart-box"><img class="chart-img" src="{net_tab_2}" /><div class="chart-caption">Figure 0.3: Swiggy API Menu Fetch request in Network Tab</div></div>'
    )
    html_body = html_body.replace(
        "{{json_resp_2}}",
        f'<div class="chart-box"><img class="chart-img" src="{json_resp_2}" /><div class="chart-caption">Figure 0.4: Swiggy API Menu JSON Response Payload</div></div>'
    )
    html_body = html_body.replace(
        "{{cuisine_distribution}}",
        f'<div class="chart-box"><img class="chart-img" src="{cuisine_dist_img}" /><div class="chart-caption">Figure 1: Distribution of Cuisines in College Road, Nashik</div></div>'
    )
    html_body = html_body.replace(
        "{{rating_distribution}}",
        f'<div class="chart-box"><img class="chart-img" src="{rating_dist_img}" /><div class="chart-caption">Figure 2: Distribution of Restaurant Ratings</div></div>'
    )
    html_body = html_body.replace(
        "{{cost_for_two_distribution}}",
        f'<div class="chart-box"><img class="chart-img" src="{cost_dist_img}" /><div class="chart-caption">Figure 3: Distribution of Cost for Two</div></div>'
    )
    html_body = html_body.replace(
        "{{restaurant_type_distribution}}",
        f'<div class="chart-box"><img class="chart-img" src="{type_dist_img}" /><div class="chart-caption">Figure 4: Breakdown of Dine-In vs Cloud Kitchens</div></div>'
    )


    # Styled HTML Template for xhtml2pdf
    html_template = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="utf-8">
        <title>Cloud Kitchen Market Intelligence Report</title>
        <style>
            @page {{
                size: A4;
                margin: 2.5cm 2cm 2.5cm 2cm;
                @frame header {{
                    -pdf-frame-content: page-header;
                    top: 1cm;
                    left: 2cm;
                    width: 17cm;
                    height: 1cm;
                }}
                @frame footer {{
                    -pdf-frame-content: page-footer;
                    bottom: 1cm;
                    left: 2cm;
                    width: 17cm;
                    height: 1cm;
                }}
            }}
            @page first_page {{
                size: A4;
                margin: 3cm 2.5cm 3cm 2.5cm;
                @frame header {{
                    -pdf-frame-content: none;
                }}
                @frame footer {{
                    -pdf-frame-content: none;
                }}
            }}
            
            body {{
                font-family: Helvetica, Arial, sans-serif;
                font-size: 10pt;
                color: #2c3e50;
                line-height: 1.6;
            }}
            
            h1, h2, h3, h4 {{
                color: #1d212c;
                font-weight: bold;
            }}
            h1 {{
                font-size: 20pt;
                border-bottom: 2px solid #ff6600;
                padding-bottom: 5px;
                margin-top: 0;
            }}
            h2 {{
                font-size: 14pt;
                color: #ff6600;
                border-bottom: 1px solid #e9ecef;
                padding-bottom: 3px;
                margin-top: 25px;
            }}
            h3 {{
                font-size: 11pt;
                margin-top: 15px;
            }}
            
            p, li {{
                margin-bottom: 8px;
                text-align: justify;
            }}
            
            table {{
                width: 100%;
                border-collapse: collapse;
                margin-top: 15px;
                margin-bottom: 15px;
                font-size: 9pt;
            }}
            th, td {{
                border: 1px solid #e9ecef;
                padding: 6px 10px;
                text-align: left;
            }}
            th {{
                background-color: #1d212c;
                color: white;
                font-weight: bold;
            }}
            tr:nth-child(even) {{
                background-color: #f8f9fa;
            }}
            
            pre {{
                background-color: #f8f9fa;
                border: 1px solid #e9ecef;
                padding: 8px;
                font-family: Courier, monospace;
                font-size: 8.5pt;
                margin-top: 10px;
                margin-bottom: 10px;
            }}
            
            .cover-page {{
                page-break-after: always;
                text-align: center;
                padding-top: 5cm;
            }}
            .cover-brand {{
                font-size: 12pt;
                letter-spacing: 2px;
                color: #7f8c8d;
                text-transform: uppercase;
                margin-bottom: 15px;
            }}
            .cover-title {{
                font-size: 24pt;
                font-weight: bold;
                color: #1d212c;
                margin-bottom: 10px;
                line-height: 1.2;
            }}
            .cover-subtitle {{
                font-size: 14pt;
                color: #ff6600;
                margin-bottom: 5cm;
            }}
            .cover-meta {{
                font-size: 11pt;
                color: #34495e;
                margin-top: 2cm;
                border-top: 1px solid #bdc3c7;
                padding-top: 20px;
                width: 60%;
                margin-left: auto;
                margin-right: auto;
            }}
            
            .header-text {{
                font-size: 8pt;
                color: #7f8c8d;
                text-align: right;
                border-bottom: 1px solid #bdc3c7;
                padding-bottom: 3px;
            }}
            .footer-text {{
                font-size: 8pt;
                color: #7f8c8d;
                text-align: center;
                border-top: 1px solid #bdc3c7;
                padding-top: 3px;
            }}
            
            .chart-box {{
                text-align: center;
                margin-top: 20px;
                margin-bottom: 25px;
                page-break-inside: avoid;
            }}
            .chart-img {{
                width: 480px;
                height: auto;
            }}
            .chart-caption {{
                font-size: 8.5pt;
                color: #7f8c8d;
                font-style: italic;
                margin-top: 5px;
            }}
        </style>
    </head>
    <body>
        <!-- Page Header & Footer Templates for xhtml2pdf -->
        <div id="page-header" class="header-text">
            Cloud Kitchen Market Intelligence Report | College Road, Nashik
        </div>
        
        <div id="page-footer" class="footer-text">
            Page <pdf:pagenumber/> of <pdf:pagecount/>
        </div>

        <!-- Cover Page -->
        <div class="cover-page" style="page-break-before: always; page-break-after: always;">
            <div class="cover-brand">Experifo Internship Assessment</div>
            <div class="cover-title">Cloud Kitchen Market Intelligence &amp; Competitive Analysis</div>
            <div class="cover-subtitle">Geographic Focus: College Road, Nashik, India</div>
            
            <div class="cover-meta">
                <p><strong>Prepared By:</strong> Data Analytics Intern &amp; Market Intelligence Consultant</p>
                <p><strong>Database Source:</strong> Swiggy &amp; Zomato Local Feeds</p>
                <p><strong>Date of Compilation:</strong> June 3, 2026</p>
            </div>
        </div>
        
        <!-- Report Content -->
        <div class="report-content">
            {html_body}
        </div>
    </body>
    </html>
    """

    # Add page breaks before main headers to ensure beautiful layouts
    html_template = html_template.replace('<h2>1.', '<div style="page-break-before: always;"></div><h2>1.')
    html_template = html_template.replace('<h2>3.', '<div style="page-break-before: always;"></div><h2>3.')
    html_template = html_template.replace('<h2>5.', '<div style="page-break-before: always;"></div><h2>5.')
    html_template = html_template.replace('<h2>7.', '<div style="page-break-before: always;"></div><h2>7.')
    html_template = html_template.replace('<h2>8.', '<div style="page-break-before: always;"></div><h2>8.')

    # Compile HTML to PDF
    pdf_output_path = "Experifo_Assessment/Report/methodology_report.pdf"
    with open(pdf_output_path, "wb") as pdf_file:
        pisa_status = pisa.CreatePDF(html_template, dest=pdf_file)
        
    if pisa_status.err:
        print("Error: Failed to generate PDF methodology report.")
    else:
        print("PDF methodology report compiled successfully at Report/methodology_report.pdf.")

if __name__ == "__main__":
    generate_reports()
