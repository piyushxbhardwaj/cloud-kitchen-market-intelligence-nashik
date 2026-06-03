-- SQL Schema Setup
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
