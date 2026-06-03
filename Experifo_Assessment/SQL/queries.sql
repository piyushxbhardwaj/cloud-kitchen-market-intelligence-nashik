-- 1. Top 5 Highest Rated Restaurants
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
