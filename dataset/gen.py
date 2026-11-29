"""
Inline dataset generator — produces ecommerce_pricing.csv
in the same folder as this script.
"""
import os, sys
import numpy as np
import pandas as pd

np.random.seed(42)

CATEGORIES_PRODUCTS = {
    "Electronics":    [("Wireless Headphones",80,250),("Smart Watch",120,400),("Bluetooth Speaker",40,120),
                       ("USB-C Hub",15,60),("Laptop Stand",20,80),("Mechanical Keyboard",60,180),
                       ("Webcam HD",30,100),("Power Bank 20000mAh",25,90)],
    "Clothing":       [("Running Shoes",35,120),("Denim Jacket",25,95),("Sports T-Shirt",8,35),
                       ("Yoga Pants",12,55),("Winter Coat",60,200),("Casual Sneakers",30,110),
                       ("Cotton Hoodie",18,65),("Formal Shirt",15,60)],
    "Home & Garden":  [("Air Purifier",80,250),("Robot Vacuum",150,500),("Coffee Maker",40,130),
                       ("Blender Pro",35,100),("LED Desk Lamp",15,50),("Throw Pillow Set",10,40),
                       ("Plant Pot Set",8,30),("Garden Hose 50ft",20,75)],
    "Sports":         [("Yoga Mat",10,40),("Dumbbell Set 20kg",50,150),("Resistance Bands",8,30),
                       ("Cycling Helmet",30,90),("Gym Gloves",10,35),("Jump Rope",5,20),
                       ("Foam Roller",12,45),("Water Bottle 1L",8,28)],
    "Books":          [("Python Programming",15,55),("Data Science Handbook",20,70),("Business Strategy",12,45),
                       ("Self-Help Classic",10,38),("Sci-Fi Novel",8,28),("History of Computing",14,50),
                       ("Cook Book Deluxe",18,60),("Children's Encyclopedia",25,80)],
    "Toys":           [("LEGO City Set",40,130),("Remote Control Car",25,85),("Board Game Classic",20,70),
                       ("Puzzle 1000pc",10,35),("Action Figure Set",15,50),("Educational Tablet",60,180),
                       ("Stuffed Animal",10,35),("Arts & Crafts Kit",12,42)],
    "Beauty":         [("Vitamin C Serum",12,45),("Hair Dryer Pro",30,95),("Electric Toothbrush",25,85),
                       ("Perfume Eau de Parfum",40,140),("Makeup Brush Set",15,55),("Moisturizer SPF50",10,38),
                       ("Nail Polish Collection",8,28),("Face Mask Pack",6,22)],
    "Food & Grocery": [("Organic Coffee 1kg",12,40),("Protein Powder 2kg",30,95),("Olive Oil 1L",8,28),
                       ("Almond Butter 500g",6,22),("Green Tea 100bags",5,18),("Dark Chocolate 70%",4,15),
                       ("Mixed Nuts 500g",8,28),("Honey Raw 500g",7,24)],
}

records = []
pid = 1
ROWS_PER = 5  # 8 cats x 8 products x 5 = 320 base; we'll multiply

target = 2200
rng = np.random.default_rng(42)

all_items = [(cat, name, cost, price) for cat, items in CATEGORIES_PRODUCTS.items() for name, cost, price in items]
n_items = len(all_items)

per_item = (target // n_items) + 1

for cat, name, cost_base, price_base in all_items:
    for _ in range(per_item):
        cost_price = round(float(cost_base) * rng.uniform(0.92, 1.08), 2)
        seasonal_index = round(float(rng.uniform(0.6, 1.4)), 3)
        markup = rng.uniform(1.4, 3.5)
        current_price = round(cost_price * markup * (0.85 + 0.3 * seasonal_index), 2)
        current_price = max(current_price, cost_price * 1.05)
        competitor_price = round(current_price * rng.uniform(0.78, 1.22), 2)
        discount_pct = round(float(rng.uniform(0.0, 0.35)), 3)
        effective_price = current_price * (1 - discount_pct)
        price_ratio = effective_price / (competitor_price + 1e-6)
        base_demand = int(rng.integers(20, 300))
        historical_demand = int(base_demand * (1.0 / price_ratio) * seasonal_index * rng.uniform(0.8, 1.2))
        historical_demand = max(1, historical_demand)
        available_inventory = int(rng.integers(0, 500))
        units_sold = min(historical_demand, available_inventory, int(rng.integers(1, historical_demand + 1)))
        units_sold = max(1, units_sold)
        revenue = round(units_sold * effective_price, 2)
        profit = round(units_sold * (effective_price - cost_price), 2)
        min_price = cost_price * 1.10
        if competitor_price < effective_price:
            optimal_price = max(min_price, competitor_price * 0.95)
        else:
            optimal_price = effective_price * 1.05
        optimal_price = max(current_price * 0.70, min(current_price * 1.30, optimal_price))
        optimal_price = max(min_price, optimal_price)
        optimal_price = round(float(optimal_price), 2)
        records.append({
            "product_id": f"P{pid:05d}",
            "product_name": name,
            "category": cat,
            "current_price": round(float(current_price), 2),
            "cost_price": round(float(cost_price), 2),
            "competitor_price": round(float(competitor_price), 2),
            "historical_demand": historical_demand,
            "available_inventory": available_inventory,
            "seasonal_index": seasonal_index,
            "discount_pct": discount_pct,
            "units_sold": units_sold,
            "revenue": revenue,
            "profit": profit,
            "optimal_price": optimal_price,
        })
        pid += 1

df = pd.DataFrame(records).sample(frac=1, random_state=42).reset_index(drop=True).iloc[:2200]
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ecommerce_pricing.csv")
df.to_csv(out, index=False)
print(f"Saved {out}  shape={df.shape}")
print(df.dtypes)
print(df.describe())
