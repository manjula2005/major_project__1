"""
Synthetic e-commerce pricing dataset generator.
Run this script once to regenerate ecommerce_pricing.csv.
"""

import numpy as np
import pandas as pd

np.random.seed(42)

N = 2200  # 2200 rows

CATEGORIES = ["Electronics", "Clothing", "Home & Garden", "Sports", "Books", "Toys", "Beauty", "Food & Grocery"]

PRODUCTS = {
    "Electronics":    [("Wireless Headphones", 80, 250), ("Smart Watch", 120, 400), ("Bluetooth Speaker", 40, 120),
                       ("USB-C Hub", 15, 60), ("Laptop Stand", 20, 80), ("Mechanical Keyboard", 60, 180),
                       ("Webcam HD", 30, 100), ("Power Bank 20000mAh", 25, 90)],
    "Clothing":       [("Running Shoes", 35, 120), ("Denim Jacket", 25, 95), ("Sports T-Shirt", 8, 35),
                       ("Yoga Pants", 12, 55), ("Winter Coat", 60, 200), ("Casual Sneakers", 30, 110),
                       ("Cotton Hoodie", 18, 65), ("Formal Shirt", 15, 60)],
    "Home & Garden":  [("Air Purifier", 80, 250), ("Robot Vacuum", 150, 500), ("Coffee Maker", 40, 130),
                       ("Blender Pro", 35, 100), ("LED Desk Lamp", 15, 50), ("Throw Pillow Set", 10, 40),
                       ("Plant Pot Set", 8, 30), ("Garden Hose 50ft", 20, 75)],
    "Sports":         [("Yoga Mat", 10, 40), ("Dumbbell Set 20kg", 50, 150), ("Resistance Bands", 8, 30),
                       ("Cycling Helmet", 30, 90), ("Gym Gloves", 10, 35), ("Jump Rope", 5, 20),
                       ("Foam Roller", 12, 45), ("Water Bottle 1L", 8, 28)],
    "Books":          [("Python Programming", 15, 55), ("Data Science Handbook", 20, 70), ("Business Strategy", 12, 45),
                       ("Self-Help Classic", 10, 38), ("Sci-Fi Novel", 8, 28), ("History of Computing", 14, 50),
                       ("Cook Book Deluxe", 18, 60), ("Children's Encyclopedia", 25, 80)],
    "Toys":           [("LEGO City Set", 40, 130), ("Remote Control Car", 25, 85), ("Board Game Classic", 20, 70),
                       ("Puzzle 1000pc", 10, 35), ("Action Figure Set", 15, 50), ("Educational Tablet", 60, 180),
                       ("Stuffed Animal", 10, 35), ("Arts & Crafts Kit", 12, 42)],
    "Beauty":         [("Vitamin C Serum", 12, 45), ("Hair Dryer Pro", 30, 95), ("Electric Toothbrush", 25, 85),
                       ("Perfume Eau de Parfum", 40, 140), ("Makeup Brush Set", 15, 55), ("Moisturizer SPF50", 10, 38),
                       ("Nail Polish Collection", 8, 28), ("Face Mask Pack", 6, 22)],
    "Food & Grocery": [("Organic Coffee 1kg", 12, 40), ("Protein Powder 2kg", 30, 95), ("Olive Oil 1L", 8, 28),
                       ("Almond Butter 500g", 6, 22), ("Green Tea 100bags", 5, 18), ("Dark Chocolate 70%", 4, 15),
                       ("Mixed Nuts 500g", 8, 28), ("Honey Raw 500g", 7, 24)],
}

records = []
pid = 1

rows_per_product = N // sum(len(v) for v in PRODUCTS.values()) + 1

for category, items in PRODUCTS.items():
    for name, cost_base, price_base in items:
        for _ in range(rows_per_product):
            # Cost varies ±5% around base
            cost_price = round(cost_base * np.random.uniform(0.95, 1.05), 2)

            # Seasonal index: 0.6–1.4
            seasonal_index = round(np.random.uniform(0.6, 1.4), 3)

            # Current price: cost * markup * seasonal effect + noise
            markup = np.random.uniform(1.4, 3.5)
            current_price = round(cost_price * markup * (0.85 + 0.3 * seasonal_index), 2)
            current_price = max(current_price, cost_price * 1.05)

            # Competitor price: 80–120% of current price
            competitor_price = round(current_price * np.random.uniform(0.80, 1.20), 2)

            # Discount percentage
            discount_pct = round(np.random.uniform(0, 0.35), 3)

            # Effective price after discount
            effective_price = current_price * (1 - discount_pct)

            # Historical demand (base units): higher when price is low vs competitor
            price_ratio = effective_price / (competitor_price + 1e-6)
            base_demand = np.random.randint(20, 300)
            historical_demand = int(base_demand * (1 / price_ratio) * seasonal_index * np.random.uniform(0.8, 1.2))
            historical_demand = max(1, historical_demand)

            # Inventory: 0–500
            available_inventory = np.random.randint(0, 500)

            # Units sold: limited by inventory and demand
            units_sold = min(historical_demand, available_inventory, np.random.randint(1, historical_demand + 1))
            units_sold = max(1, units_sold)

            revenue = round(units_sold * effective_price, 2)
            profit = round(units_sold * (effective_price - cost_price), 2)

            # Optimal price: maximise expected revenue subject to ≥10% margin
            # Simple rule: if competitor is cheaper, undercut by 5%; else raise by 5%
            # Always keep within ±30% of current and ≥ cost*1.10
            min_price = cost_price * 1.10
            if competitor_price < effective_price:
                optimal_price = max(min_price, competitor_price * 0.95)
            else:
                optimal_price = effective_price * 1.05
            # Clamp to ±30% of current_price
            optimal_price = max(current_price * 0.70, min(current_price * 1.30, optimal_price))
            optimal_price = max(min_price, optimal_price)
            optimal_price = round(optimal_price, 2)

            records.append({
                "product_id": f"P{pid:05d}",
                "product_name": name,
                "category": category,
                "current_price": round(current_price, 2),
                "cost_price": round(cost_price, 2),
                "competitor_price": round(competitor_price, 2),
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

df = pd.DataFrame(records)

# Shuffle
df = df.sample(frac=1, random_state=42).reset_index(drop=True)

# Keep first 2200
df = df.iloc[:2200]

out_path = "ecommerce_pricing.csv"
df.to_csv(out_path, index=False)
print(f"Dataset saved: {out_path}  shape={df.shape}")
print(df.head(3))
