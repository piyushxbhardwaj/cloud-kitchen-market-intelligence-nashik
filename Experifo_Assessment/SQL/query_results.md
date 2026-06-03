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

