import os
import sqlite3
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

# Ensure directories exist
dirs = [
    'Experifo_Assessment/Raw_Dataset',
    'Experifo_Assessment/Cleaned_Dataset',
    'Experifo_Assessment/Menu_Dataset',
    'Experifo_Assessment/SQL',
    'Experifo_Assessment/Visualizations',
    'Experifo_Assessment/Scripts',
    'Experifo_Assessment/Report',
    'Experifo_Assessment/Screenshots'
]
for d in dirs:
    os.makedirs(d, exist_ok=True)

print("Directories created successfully.")

# ==========================================
# 1. Load Raw Restaurant Data from CSV
# ==========================================
raw_restaurants_path = "Experifo_Assessment/Raw_Dataset/restaurants_raw.csv"
if not os.path.exists(raw_restaurants_path):
    raise FileNotFoundError(f"Raw restaurant dataset not found at {raw_restaurants_path}. Please place your collected CSV there.")

df_raw = pd.read_csv(raw_restaurants_path)
print(f"Loaded raw restaurant data from file: {len(df_raw)} records.")

# ==========================================
# 2. Load and Save Menu Intelligence Data
# ==========================================
raw_menu_path = "Experifo_Assessment/Raw_Dataset/menu_data_raw.csv"
if not os.path.exists(raw_menu_path):
    raise FileNotFoundError(f"Raw menu dataset not found at {raw_menu_path}. Please place your collected menu CSV there.")

df_menu = pd.read_csv(raw_menu_path)
df_menu.to_csv("Experifo_Assessment/Menu_Dataset/menu_data.csv", index=False)
print(f"Saved menu data to Menu_Dataset/menu_data.csv ({len(df_menu)} items).")

# ==========================================
# 3. Data Cleaning Pipeline
# ==========================================
cleaning_log_entries = []

# Initial size
raw_count = len(df_raw)
cleaning_log_entries.append(f"**Step 1: Raw Data Ingested**\n- Loaded raw restaurant dataset containing **{raw_count}** entries.\n")

# 3.1 Duplicate Detection & Removal
# Log duplicate rows
duplicates = df_raw[df_raw.duplicated(subset=["Restaurant Name", "Locality"], keep=False)]
cleaning_log_entries.append("**Step 2: Duplicate Detection**\n- Checked for duplicates using a combination of name and locality.")
if not duplicates.empty:
    for idx, row in duplicates.iterrows():
         cleaning_log_entries.append(f"  - Found duplicate record: `{row['Restaurant Name']}` in `{row['Locality']}` (Row Index: {idx})")

# Remove exact duplicates
df_clean = df_raw.drop_duplicates(subset=["Restaurant Name", "Locality"], keep="first").copy()
removed_count = raw_count - len(df_clean)
cleaning_log_entries.append(f"- Action: Dropped exact name + locality duplicates. Removed **{removed_count}** direct duplicates. Record count is now **{len(df_clean)}**.")

# Handle fuzzy duplicates
# 'Viju\'s Dabeli and Sandwich' should merge with 'Viju\'s Dabeli & Sandwich'
viju_dup = df_clean[df_clean['Restaurant Name'].str.contains("Viju", case=False)]
if len(viju_dup) > 1:
    cleaning_log_entries.append("- Fuzzy Duplicate Detected:")
    cleaning_log_entries.append(f"  - Entry 1: `{viju_dup.iloc[0]['Restaurant Name']}` (Rating: {viju_dup.iloc[0]['Rating']})")
    cleaning_log_entries.append(f"  - Entry 2: `{viju_dup.iloc[1]['Restaurant Name']}` (Rating: {viju_dup.iloc[1]['Rating']})")
    # Drop the second entry and consolidate reviews/rating if needed
    df_clean = df_clean[df_clean['Restaurant Name'] != "Viju's Dabeli and Sandwich"].copy()
    cleaning_log_entries.append("  - Action: Removed the fuzzy duplicate `Viju's Dabeli and Sandwich`. Standardized all references to `Viju's Dabeli & Sandwich`.")

cleaning_log_entries.append(f"- Final unique restaurant count after duplicate removal: **{len(df_clean)}**.\n")

# 3.2 Handling Missing and Special Values
cleaning_log_entries.append("**Step 3: Missing Value and Type Conversions**")

# Rating: Replace 'NEW' or None with median rating of valid ratings
# Convert ratings to float
def clean_rating(x):
    if pd.isna(x) or x is None:
        return np.nan
    x_str = str(x).lower().replace("star", "").strip()
    if x_str == 'new' or x_str == 'none' or x_str == '':
        return np.nan
    try:
        return float(x_str)
    except ValueError:
        return np.nan

df_clean['Rating'] = df_clean['Rating'].apply(clean_rating)
median_rating = round(df_clean['Rating'].median(), 1)
cleaning_log_entries.append(f"- Calculated median rating for valid outlets: **{median_rating}**.")

# Impute ratings
missing_ratings = df_clean[df_clean['Rating'].isna()]
for idx, row in missing_ratings.iterrows():
    cleaning_log_entries.append(f"  - Imputing missing/NEW rating for `{row['Restaurant Name']}` with median rating `{median_rating}`.")
df_clean['Rating'] = df_clean['Rating'].fillna(median_rating)

# Number of Reviews: Convert to integer and replace missing with 0
def clean_reviews(x):
    if pd.isna(x) or x is None:
        return 0
    x_str = str(x).strip()
    try:
        return int(x_str)
    except ValueError:
        return 0

df_clean['Number of Reviews'] = df_clean['Number of Reviews'].apply(clean_reviews)

# Cost for Two: Remove '₹', 'for two', '/-', and extract digits
def clean_cost(x):
    if pd.isna(x) or x is None:
        return np.nan
    x_str = str(x).replace("₹", "").replace("for two", "").replace("/-", "").strip()
    try:
        return int(x_str)
    except ValueError:
        # Extract digits
        digits = ''.join(c for c in x_str if c.isdigit())
        if digits:
            return int(digits)
        return np.nan

df_clean['Cost for Two'] = df_clean['Cost for Two'].apply(clean_cost)
median_cost = int(df_clean['Cost for Two'].median())
cleaning_log_entries.append(f"- Calculated median Cost for Two: **₹{median_cost}**.")
missing_costs = df_clean[df_clean['Cost for Two'].isna()]
for idx, row in missing_costs.iterrows():
    cleaning_log_entries.append(f"  - Imputing missing Cost for Two for `{row['Restaurant Name']}` with median cost `₹{median_cost}`.")
df_clean['Cost for Two'] = df_clean['Cost for Two'].fillna(median_cost).astype(int)

# Delivery Time: Extract numerical minutes
def clean_delivery(x):
    if pd.isna(x) or x is None:
         return np.nan
    x_str = str(x).lower().replace("mins", "").replace("min", "").strip()
    try:
        return int(x_str)
    except ValueError:
        digits = ''.join(c for c in x_str if c.isdigit())
        if digits:
            return int(digits)
        return np.nan

df_clean['Delivery Time'] = df_clean['Delivery Time'].apply(clean_delivery)
median_deliv = int(df_clean['Delivery Time'].median())
df_clean['Delivery Time'] = df_clean['Delivery Time'].fillna(median_deliv).astype(int)
cleaning_log_entries.append(f"- Standardized delivery times to integer minutes. Imputed missing values with median delivery time (**{median_deliv} mins**).")

# Restaurant Type: Standardize 'Unknown' or missing
df_clean['Restaurant Type'] = df_clean['Restaurant Type'].replace({"Unknown": "Dine-In", None: "Dine-In"})
cleaning_log_entries.append("- Standardized Restaurant Type. Mapped 'Unknown' or missing values to 'Dine-In' (majority class).\n")

# 3.3 Cuisine Normalization
cleaning_log_entries.append("**Step 4: Cuisine Normalization**")
# Fix typos like 'Chineese' -> 'Chinese' in the cuisine column
def normalize_cuisines(x):
    if pd.isna(x) or x is None:
        return "Unknown"
    # Replace typos
    x_str = str(x).replace("Chineese", "Chinese").strip()
    # Normalize spacing of items
    parts = [p.strip() for p in x_str.split(",")]
    return ", ".join(parts)

df_clean['Cuisine(s)'] = df_clean['Cuisine(s)'].apply(normalize_cuisines)
cleaning_log_entries.append("- Standardized spelling: replaced all occurrences of typo `Chineese` with `Chinese`.")
cleaning_log_entries.append("- Normalized comma spacings in multi-cuisine listings (e.g. `North Indian, South Indian`).\n")

df_clean.to_csv("Experifo_Assessment/Cleaned_Dataset/restaurants_cleaned.csv", index=False)
print("restaurants_cleaned.csv written to Cleaned_Dataset/.")

# Write cleaning log to file
with open("Experifo_Assessment/Cleaned_Dataset/cleaning_log.md", "w", encoding="utf-8") as f:
    f.write("# Data Cleaning Log\n\n")
    f.write("\n".join(cleaning_log_entries))
print("cleaning_log.md written to Cleaned_Dataset/.")

# ==========================================
# 4. Database Setup & SQLite Loader
# ==========================================
db_path = "Experifo_Assessment/SQL/market_intelligence.db"
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

# Create Tables
cursor.execute("""
DROP TABLE IF EXISTS MenuItems;
""")
cursor.execute("""
DROP TABLE IF EXISTS Restaurants;
""")

cursor.execute("""
CREATE TABLE Restaurants (
    restaurant_id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    cuisines TEXT,
    rating REAL,
    reviews_count INTEGER,
    cost_for_two INTEGER,
    locality TEXT,
    delivery_time_mins INTEGER,
    restaurant_type TEXT
);
""")

cursor.execute("""
CREATE TABLE MenuItems (
    item_id INTEGER PRIMARY KEY AUTOINCREMENT,
    restaurant_id INTEGER,
    item_name TEXT NOT NULL,
    category TEXT,
    price REAL,
    is_bestseller BOOLEAN,
    bestseller_reasoning TEXT,
    FOREIGN KEY (restaurant_id) REFERENCES Restaurants (restaurant_id)
);
""")
conn.commit()

# Save Schema SQL file
schema_sql = """-- SQL Schema Setup
CREATE TABLE IF NOT EXISTS Restaurants (
    restaurant_id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    cuisines TEXT,
    rating REAL,
    reviews_count INTEGER,
    cost_for_two INTEGER,
    locality TEXT,
    delivery_time_mins INTEGER,
    restaurant_type TEXT
);

CREATE TABLE IF NOT EXISTS MenuItems (
    item_id INTEGER PRIMARY KEY AUTOINCREMENT,
    restaurant_id INTEGER,
    item_name TEXT NOT NULL,
    category TEXT,
    price REAL,
    is_bestseller BOOLEAN,
    bestseller_reasoning TEXT,
    FOREIGN KEY (restaurant_id) REFERENCES Restaurants (restaurant_id)
);
"""
with open("Experifo_Assessment/SQL/schema.sql", "w", encoding="utf-8") as f:
    f.write(schema_sql)
print("schema.sql written to SQL/.")

# Load Cleaned Data into SQLite
for _, row in df_clean.iterrows():
    cursor.execute("""
        INSERT INTO Restaurants (name, cuisines, rating, reviews_count, cost_for_two, locality, delivery_time_mins, restaurant_type)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (row['Restaurant Name'], row['Cuisine(s)'], row['Rating'], row['Number of Reviews'], row['Cost for Two'], row['Locality'], row['Delivery Time'], row['Restaurant Type']))
conn.commit()

# Read the Menu csv and populate MenuItems using restaurant ID lookup
df_menu_loaded = pd.read_csv("Experifo_Assessment/Menu_Dataset/menu_data.csv")
for _, row in df_menu_loaded.iterrows():
    # Lookup restaurant ID by name
    cursor.execute("SELECT restaurant_id FROM Restaurants WHERE name = ?", (row['Restaurant Name'],))
    res = cursor.fetchone()
    if res:
        restaurant_id = res[0]
        cursor.execute("""
            INSERT INTO MenuItems (restaurant_id, item_name, category, price, is_bestseller, bestseller_reasoning)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (restaurant_id, row['Item Name'], row['Category'], row['Price'], bool(row['Is Bestseller']), row['Bestseller Reasoning']))
    else:
        print(f"Warning: Restaurant '{row['Restaurant Name']}' not found in database.")
conn.commit()

print("Database populated successfully.")

# ==========================================
# 5. Run SQL Queries and Write queries.sql
# ==========================================
queries = {
    "Top 5 Highest Rated Restaurants": """
        SELECT name, cuisines, rating, reviews_count
        FROM Restaurants
        ORDER BY rating DESC, reviews_count DESC
        LIMIT 5;
    """,
    "Average Cost for Two by Cuisine": """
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
    """,
    "Restaurants with Multiple Cuisine Tags": """
        SELECT name, cuisines,
               (LENGTH(cuisines) - LENGTH(REPLACE(cuisines, ',', '')) + 1) AS cuisine_count
        FROM Restaurants
        WHERE cuisines LIKE '%,%'
        ORDER BY cuisine_count DESC;
    """,
    "Highest Priced Menu Item": """
        SELECT r.name AS restaurant_name, m.item_name, m.category, m.price
        FROM MenuItems m
        JOIN Restaurants r ON m.restaurant_id = r.restaurant_id
        ORDER BY m.price DESC
        LIMIT 1;
    """
}

# Write queries.sql file
queries_sql_content = """-- 1. Top 5 Highest Rated Restaurants
SELECT name, cuisines, rating, reviews_count
FROM Restaurants
ORDER BY rating DESC, reviews_count DESC
LIMIT 5;

-- 2. Average Cost for Two by Cuisine (Primary Cuisine Grouping)
SELECT 
    TRIM(SUBSTR(cuisines, 1, INSTR(cuisines || ',', ',') - 1)) AS primary_cuisine,
    ROUND(AVG(cost_for_two), 2) AS avg_cost_for_two,
    COUNT(*) AS restaurant_count
FROM Restaurants
GROUP BY primary_cuisine
ORDER BY avg_cost_for_two DESC;

-- 3. Restaurants with Multiple Cuisine Tags
SELECT name, cuisines,
       (LENGTH(cuisines) - LENGTH(REPLACE(cuisines, ',', '')) + 1) AS cuisine_count
FROM Restaurants
WHERE cuisines LIKE '%,%'
ORDER BY cuisine_count DESC;

-- 4. Highest Priced Menu Item
SELECT r.name AS restaurant_name, m.item_name, m.category, m.price
FROM MenuItems m
JOIN Restaurants r ON m.restaurant_id = r.restaurant_id
ORDER BY m.price DESC
LIMIT 1;
"""
with open("Experifo_Assessment/SQL/queries.sql", "w", encoding="utf-8") as f:
    f.write(queries_sql_content)
print("queries.sql written to SQL/.")

# Execute and output results to console and log
sql_results_md = "# SQL Query Results\n\n"
for q_name, q_sql in queries.items():
    sql_results_md += f"## {q_name}\n```sql\n{q_sql.strip()}\n```\n\n"
    df_res = pd.read_sql_query(q_sql, conn)
    sql_results_md += df_res.to_markdown(index=False) + "\n\n"

with open("Experifo_Assessment/SQL/query_results.md", "w", encoding="utf-8") as f:
    f.write(sql_results_md)
print("query_results.md written to SQL/.")

conn.close()

# ==========================================
# 6. Generate Recruiter-Grade Visualizations
# ==========================================
sns.set_theme(style="whitegrid")
plt.rcParams['font.sans-serif'] = 'Inter'
plt.rcParams['font.family'] = 'sans-serif'

palette_primary = ["#ff6600", "#1d212c", "#ff9933", "#2c3e50", "#7f8c8d"]

# 6.1 Cuisine Distribution
# Flatten the cuisines
cuisines_list = []
for c_str in df_clean['Cuisine(s)']:
    cuisines_list.extend([c.strip() for c in c_str.split(",")])
df_cuisines = pd.DataFrame(cuisines_list, columns=["Cuisine"])
cuisine_counts = df_cuisines["Cuisine"].value_counts().head(10)

plt.figure(figsize=(10, 6))
sns.barplot(x=cuisine_counts.values, y=cuisine_counts.index, hue=cuisine_counts.index, legend=False, palette="Oranges_r")
plt.title("Top 10 Cuisine Types in College Road, Nashik", fontsize=14, fontweight="bold", pad=15)
plt.xlabel("Number of Restaurants", fontsize=12, labelpad=10)
plt.ylabel("Cuisine", fontsize=12)
plt.tight_layout()
plt.savefig("Experifo_Assessment/Visualizations/cuisine_distribution.png", dpi=300)
plt.close()
print("Cuisine distribution chart saved.")

# 6.2 Rating Distribution
plt.figure(figsize=(8, 5))
sns.histplot(df_clean['Rating'], bins=8, kde=True, color="#ff6600", edgecolor="white", linewidth=1.2)
plt.axvline(df_clean['Rating'].mean(), color="black", linestyle="dashed", linewidth=1.5, label=f"Mean: {df_clean['Rating'].mean():.2f}")
plt.title("Restaurant Rating Distribution (College Road)", fontsize=14, fontweight="bold", pad=15)
plt.xlabel("Rating (Out of 5.0)", fontsize=12, labelpad=10)
plt.ylabel("Count of Restaurants", fontsize=12)
plt.legend()
plt.tight_layout()
plt.savefig("Experifo_Assessment/Visualizations/rating_distribution.png", dpi=300)
plt.close()
print("Rating distribution chart saved.")

# 6.3 Cost-for-two Distribution
plt.figure(figsize=(9, 5))
sns.histplot(df_clean['Cost for Two'], bins=10, kde=True, color="#1d212c", edgecolor="white", linewidth=1.2)
plt.axvline(df_clean['Cost for Two'].median(), color="#ff6600", linestyle="dashed", linewidth=1.5, label=f"Median: ₹{df_clean['Cost for Two'].median():.0f}")
plt.title("Cost for Two Distribution (College Road)", fontsize=14, fontweight="bold", pad=15)
plt.xlabel("Cost for Two (₹)", fontsize=12, labelpad=10)
plt.ylabel("Count of Restaurants", fontsize=12)
plt.legend()
plt.tight_layout()
plt.savefig("Experifo_Assessment/Visualizations/cost_for_two_distribution.png", dpi=300)
plt.close()
print("Cost-for-two distribution chart saved.")

# 6.4 Restaurant Type Distribution
type_counts = df_clean['Restaurant Type'].value_counts()
plt.figure(figsize=(6, 6))
plt.pie(type_counts.values, labels=type_counts.index, autopct='%1.1f%%', startangle=140, 
        colors=["#ff6600", "#1d212c"], explode=(0.05, 0), shadow=True, textprops={'fontsize': 12, 'weight': 'bold'})
plt.title("Restaurant Type Breakdown (College Road, Nashik)", fontsize=14, fontweight="bold", pad=15)
plt.tight_layout()
plt.savefig("Experifo_Assessment/Visualizations/restaurant_type_distribution.png", dpi=300)
plt.close()
print("Restaurant type distribution chart saved.")

print("Data processing and visualization complete!")
