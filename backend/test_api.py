"""
Test PricePulse Backend & ML Integration
"""
import sys
import os
import json

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import create_app

app = create_app()
client = app.test_client()

print("--- 1. Testing Health Endpoint ---")
res = client.get("/api/health")
print(f"Health response: {res.status_code}, {res.get_json()}")
assert res.status_code == 200

print("\n--- 2. Testing Login Endpoint ---")
res = client.post("/api/auth/login", json={"username": "admin", "password": "admin1234"})
print(f"Login status: {res.status_code}")
data = res.get_json()
token = data.get("token")
print(f"Token obtained: {token[:20]}...")
assert res.status_code == 200
headers = {"Authorization": f"Bearer {token}"}

print("\n--- 3. Testing Products Endpoint ---")
res = client.get("/api/products", headers=headers)
products = res.get_json().get("products", [])
print(f"Products count: {len(products)}")
assert len(products) > 0
first_prod = products[0]
print(f"Sample product: {first_prod['name']} (${first_prod['current_price']})")

print("\n--- 4. Testing AI Price Prediction via ML Model ---")
res = client.post("/api/pricing/predict", headers=headers, json={
    "product_id": first_prod["id"],
    "historical_demand": 120,
    "seasonal_index": 1.15,
    "discount_pct": 5.0
})
print(f"Prediction status: {res.status_code}")
pred_data = res.get_json()
pred = pred_data.get("prediction", {})
print(f"Current Price:     ${first_prod['current_price']}")
print(f"Recommended Price: ${pred.get('recommended_price')}")
print(f"Expected Demand:   {pred.get('expected_demand')}")
print(f"Expected Revenue:  ${pred.get('expected_revenue')}")
print(f"Estimated Profit:  ${pred.get('estimated_profit')}")
print(f"Adjustment %:      {pred.get('price_adjustment_pct')}%")
print(f"Explanation:       {pred.get('explanation')}")
assert res.status_code == 200
assert pred.get("recommended_price") is not None

print("\n--- 5. Testing Dashboard Stats Endpoint ---")
res = client.get("/api/analytics/dashboard-stats", headers=headers)
print(f"Dashboard stats status: {res.status_code}")
stats = res.get_json()
print("Stats summary:", json.dumps(stats.get("stats", {}), indent=2))
assert res.status_code == 200

print("\n--- 6. Testing Competitor Pricing Analysis Endpoint ---")
res = client.get("/api/competitors/summary", headers=headers)
print(f"Competitors status: {res.status_code}")
comp_summary = res.get_json()
print(f"Competitor items tracked: {len(comp_summary.get('comparison', []))}")
assert res.status_code == 200

print("\n--- 7. Testing Report Generation Endpoint ---")
res = client.post("/api/reports/generate", headers=headers, json={"type": "pricing"})
print(f"Report status: {res.status_code}")
report = res.get_json()
print(f"Report generated: ID {report.get('report', {}).get('id')}, title: {report.get('report', {}).get('title')}")
assert res.status_code == 201

print("\n==========================================")
print("ALL BACKEND & ML INTEGRATION TESTS PASSED!")
print("==========================================")
