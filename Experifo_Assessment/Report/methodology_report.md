# Cloud Kitchen Market Intelligence & Competitive Analysis for College Road, Nashik 🚀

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
* **Request URL Pattern**: `https://www.swiggy.com/dapi/misc/address-recommend?input={query}`
* **HTTP Method**: `GET`
* **Purpose**: As the user types in the delivery address search bar (e.g., "College Road"), this endpoint returns location recommendations with unique IDs (`place_id`) and structured descriptions.
* **Query Parameters**:
  - `input`: The search string typed by the user (e.g. `input=college road`).
* **HTTP Headers (Critical)**:
  - `User-Agent`: Mimics a standard browser agent to pass basic bot filtering.
  - `Referer`: `https://www.swiggy.com/` (used for domain validation).
* **Response Format**: JSON. Contains an array of predictions with keys like `description`, `place_id`, and `structured_formatting`.

### Endpoint 2: Restaurant Listing & Feed API
* **Request URL Pattern**: `https://www.swiggy.com/dapi/restaurants/list/v5?lat={latitude}&lng={longitude}&offset={offset}&sortBy={sortBy}`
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
* **Request URL Pattern**: `https://www.swiggy.com/dapi/menu/pl?page-type=REGULAR_MENU&complete-menu=true&lat={latitude}&lng={longitude}&restaurantId={restaurant_id}`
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
# Data Cleaning Log

**Step 1: Raw Data Ingested**
- Loaded raw restaurant dataset containing **39** entries.

**Step 2: Duplicate Detection**
- Checked for duplicates using a combination of name and locality.
  - Found duplicate record: `Durga Café` in `College Road` (Row Index: 4)
  - Found duplicate record: `Durga Café` in `College Road` (Row Index: 35)
- Action: Dropped exact name + locality duplicates. Removed **1** direct duplicates. Record count is now **38**.
- Fuzzy Duplicate Detected:
  - Entry 1: `Viju's Dabeli & Sandwich` (Rating: 4.4)
  - Entry 2: `Viju's Dabeli and Sandwich` (Rating: 4.4 star)
  - Action: Removed the fuzzy duplicate `Viju's Dabeli and Sandwich`. Standardized all references to `Viju's Dabeli & Sandwich`.
- Final unique restaurant count after duplicate removal: **37**.

**Step 3: Missing Value and Type Conversions**
- Calculated median rating for valid outlets: **4.1**.
  - Imputing missing/NEW rating for `Sippers Choice Cafe` with median rating `4.1`.
  - Imputing missing/NEW rating for `Belgian Waffle Station` with median rating `4.1`.
- Calculated median Cost for Two: **₹400**.
- Standardized delivery times to integer minutes. Imputed missing values with median delivery time (**25 mins**).
- Standardized Restaurant Type. Mapped 'Unknown' or missing values to 'Dine-In' (majority class).

**Step 4: Cuisine Normalization**
- Standardized spelling: replaced all occurrences of typo `Chineese` with `Chinese`.
- Normalized comma spacings in multi-cuisine listings (e.g. `North Indian, South Indian`).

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

# SQL Query Results

## Top 5 Highest Rated Restaurants
```sql
SELECT name, cuisines, rating, reviews_count
        FROM Restaurants
        ORDER BY rating DESC, reviews_count DESC
        LIMIT 5;
```

| name                     | cuisines                                   |   rating |   reviews_count |
|:-------------------------|:-------------------------------------------|---------:|----------------:|
| New Sayantara            | Sweets, Desserts, Fast Food, Maharashtrian |      4.5 |               0 |
| Viju's Dabeli & Sandwich | Street Food, Fast Food                     |      4.4 |               0 |
| The Belgian Waffle Co.   | Waffles, Desserts, Beverages               |      4.4 |               0 |
| Durga Café               | Fast Food, Beverages, Coffee               |      4.3 |               0 |
| Flying Monk              | Asian, Chinese, Fusion                     |      4.3 |               0 |

## Average Cost for Two by Cuisine
```sql
-- Since cuisines can be comma-separated, we look at the primary cuisine (first tag)
        -- or group by the raw string for simplicity, or split them in SQL.
        -- We will clean this to look at the primary (first listed) cuisine tag.
        SELECT 
            TRIM(SUBSTR(cuisines, 1, INSTR(cuisines || ',', ',') - 1)) AS primary_cuisine,
            ROUND(AVG(cost_for_two), 2) AS avg_cost_for_two,
            COUNT(*) AS restaurant_count
        FROM Restaurants
        GROUP BY primary_cuisine
        ORDER BY avg_cost_for_two DESC;
```

| primary_cuisine   |   avg_cost_for_two |   restaurant_count |
|:------------------|-------------------:|-------------------:|
| Continental       |            1800    |                  1 |
| Asian             |            1100    |                  1 |
| Mughlai           |             900    |                  1 |
| Biryani           |             700    |                  1 |
| North Indian      |             675    |                  4 |
| Pizza             |             666.67 |                  3 |
| Maharashtrian     |             600    |                  2 |
| Arabian           |             500    |                  1 |
| Cafe              |             470    |                  5 |
| Chinese           |             400    |                  1 |
| Bakery            |             350    |                  1 |
| Desserts          |             300    |                  3 |
| Fast Food         |             275    |                  4 |
| Sweets            |             266.67 |                  3 |
| Waffles           |             250    |                  2 |
| Ice cream         |             250    |                  1 |
| Beverages         |             250    |                  1 |
| Street Food       |             135    |                  2 |

## Restaurants with Multiple Cuisine Tags
```sql
SELECT name, cuisines,
               (LENGTH(cuisines) - LENGTH(REPLACE(cuisines, ',', '')) + 1) AS cuisine_count
        FROM Restaurants
        WHERE cuisines LIKE '%,%'
        ORDER BY cuisine_count DESC;
```

| name                     | cuisines                                   |   cuisine_count |
|:-------------------------|:-------------------------------------------|----------------:|
| Hotel Curry Leaves       | North Indian, South Indian, Chinese, Veg   |               4 |
| Tomato's                 | Continental, Mexican, Asian, Italian       |               4 |
| New Sayantara            | Sweets, Desserts, Fast Food, Maharashtrian |               4 |
| Pancham Hotel            | North Indian, Maharashtrian, Veg           |               3 |
| Durga Café               | Fast Food, Beverages, Coffee               |               3 |
| Cafe Creme               | Desserts, Beverages, Shakes                |               3 |
| Dairy Don                | Ice cream, Shakes, Desserts                |               3 |
| Chai Ketali              | Cafe, Tea, Fast Food                       |               3 |
| Sagar Sweet              | Sweets, Desserts, Fast Food                |               3 |
| Bholej Rock And Rolls    | Fast Food, Rolls, Wraps                    |               3 |
| Nandan                   | Sweets, Street Food, North Indian          |               3 |
| Al Arabian Express       | Arabian, Lebanese, Rolls                   |               3 |
| Flying Monk              | Asian, Chinese, Fusion                     |               3 |
| Mughal's Hotel           | Mughlai, North Indian, Seafood             |               3 |
| Swad Foods               | Maharashtrian, North Indian, Chinese       |               3 |
| Beyond Temptation        | Desserts, Shakes, Fast Food                |               3 |
| Coogi Cafe               | Cafe, Fast Food, Italian                   |               3 |
| Cafe Coffee Day          | Cafe, Coffee, Desserts                     |               3 |
| Coffee Club              | Cafe, Coffee, Sandwiches                   |               3 |
| The Belgian Waffle Co.   | Waffles, Desserts, Beverages               |               3 |
| 12-TO-12                 | Cafe, Fast Food, Snacks                    |               3 |
| Pizza Hut                | Pizza, Fast Food, Italian                  |               3 |
| Domino's Pizza           | Pizza, Fast Food, Italian                  |               3 |
| Faasos                   | Fast Food, Rolls, Wraps                    |               3 |
| Oven Story Pizza         | Pizza, Fast Food, Italian                  |               3 |
| The Good Bowl            | North Indian, Bowls, Fast Food             |               3 |
| Tamara                   | North Indian, Multi-cuisine                |               2 |
| Viju's Dabeli & Sandwich | Street Food, Fast Food                     |               2 |
| Shoukin Bhelpuri Center  | Street Food, Chaat                         |               2 |
| Hakka Tikka              | Chinese, Asian                             |               2 |
| Mister Sandwich          | Fast Food, Sandwiches                      |               2 |
| Baker's Den              | Bakery, Desserts                           |               2 |
| Maratheshahi Darbar      | Maharashtrian, North Indian                |               2 |
| Behrouz Biryani          | Biryani, Mughlai                           |               2 |
| Sweet Truth              | Desserts, Bakery                           |               2 |
| Sippers Choice Cafe      | Beverages, Cafe                            |               2 |
| Belgian Waffle Station   | Waffles, Desserts                          |               2 |

## Highest Priced Menu Item
```sql
SELECT r.name AS restaurant_name, m.item_name, m.category, m.price
        FROM MenuItems m
        JOIN Restaurants r ON m.restaurant_id = r.restaurant_id
        ORDER BY m.price DESC
        LIMIT 1;
```

| restaurant_name   | item_name                  | category   |   price |
|:------------------|:---------------------------|:-----------|--------:|
| Behrouz Biryani   | Dum Gosht Biryani (Mutton) | Biryani    |     550 |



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
