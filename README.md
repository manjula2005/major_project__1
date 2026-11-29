# PricePulse – AI-Based Dynamic Pricing & Revenue Optimization System

> **Enterprise-grade AI/ML dynamic pricing and revenue optimization platform for modern e-commerce enterprises.**

---

## 1. Executive Summary

**PricePulse** is an intelligent dynamic pricing and revenue optimization system. It uses an end-to-end Machine Learning pipeline paired with a constrained optimization layer to calculate the optimal selling price for any product. Rather than relying on simple heuristics or unconstrained historical regression, PricePulse combines:

1. **Supervised Demand & Value Estimation:** Trained using a **Random Forest Regressor** over multi-variate features (costs, historical demand, competitor pricing, seasonality, stock levels, discount elasticity).
2. **Pricing Optimization Layer:** Evaluates candidate pricing curves across a $\pm 30\%$ adjustment window, maximizing expected gross revenue and net profit subject to a **hard constraint** (minimum profit margin $\ge 10\%$ over unit cost price).
3. **Continuous Feedback:** SQLite persistence of transactional sales, competitor intelligence, price adjustments, and audit reports.

---

## 2. Technology Stack

| Layer | Technologies |
|---|---|
| **Frontend** | React 18, Vite, Tailwind CSS, Chart.js, react-chartjs-2, Lucide React, Axios, React Router v6 |
| **Backend** | Python 3.14 / 3.x, Flask, PyJWT (JWT Authentication), SQLite3, Flask-CORS, Werkzeug |
| **Machine Learning** | Scikit-learn (RandomForestRegressor, StandardScaler, LabelEncoder), Pandas, NumPy, Joblib |
| **Database** | SQLite3 (`pricepulse.db`) with 7 relational tables |
| **Design System** | Tailored SaaS theme with `#0F172A` (Dark Sidebar), `#3B82F6` (Electric Blue), and `#7C3AED` (Purple) |

---

## 3. Machine Learning Architecture & Optimization Layer

### Model Training Pipeline (`machine_learning/train_model.py`)
- **Dataset:** 2,200 curated e-commerce records spanning 8 categories (*Electronics, Clothing, Home & Garden, Sports, Books, Toys, Food, Beauty*).
- **Features Engineered:**
  - `effective_price = current_price * (1 - discount_pct)`
  - `price_to_cost_ratio = current_price / cost_price`
  - `competitor_price_ratio = current_price / competitor_price`
  - `price_vs_competitor_delta = current_price - competitor_price`
  - `effective_margin = (effective_price - cost_price) / effective_price`
  - `demand_inventory_ratio = historical_demand / (available_inventory + 1)`
  - `revenue_per_unit = revenue / (units_sold + 1e-6)`
  - `profit_margin_pct = profit / (revenue + 1e-6)`
  - `log_demand = ln(1 + historical_demand)`
  - `log_inventory = ln(1 + available_inventory)`
  - `discount_x_seasonal = discount_pct * seasonal_index`
  - Categorical label encodings for `category` and `product_name`

### Model Evaluation Performance
| Metric | Value | Description |
|---|---|---|
| **$R^2$ Score** | **0.9958** | Explains 99.58% of target pricing variance |
| **Mean Absolute Error (MAE)** | **$1.93** | Average prediction deviation under $2.00 |
| **Root Mean Squared Error (RMSE)** | **$4.10** | Robust against extreme pricing outliers |
| **Mean Absolute Percentage Error (MAPE)** | **2.98%** | Industry-standard enterprise grade accuracy |

### Dynamic Pricing Optimization Layer (`machine_learning/predict.py`)
Predicting historical price alone does not optimize revenue. PricePulse implements a candidate search algorithm:
$$\text{Candidate Range} = \left[\max(\text{cost} \times 1.10, \text{current} \times 0.70), \; \text{current} \times 1.30\right]$$

For each candidate price $P_{\text{cand}}$:
1. Calculates effective price $P_{\text{eff}} = P_{\text{cand}} \times (1 - \text{discount})$.
2. Checks margin constraint: $P_{\text{eff}} \ge \text{cost} \times 1.10$.
3. Estimates elasticity-adjusted demand:
   $$D_{\text{est}} = D_{\text{base}} \times \left(\frac{P_{\text{current}}}{P_{\text{eff}}}\right)^{\epsilon}, \quad \text{with } \epsilon \approx 0.8$$
4. Evaluates expected revenue $R = D_{\text{est}} \times P_{\text{eff}}$ and profit $\Pi = D_{\text{est}} \times (P_{\text{eff}} - \text{cost})$.
5. Optimizes multi-objective score balancing revenue maximization and ML valuation.

---

## 4. System Modules & Pages

The application delivers all 9 requested pages:

1. **Login & Registration (`/login`):** JWT token authentication, secure password hashing using Werkzeug, demo & admin role toggle.
2. **Admin Dashboard (`/dashboard` or `/`):** 6 live KPI cards, interactive 7-day revenue trend chart, product demand distribution, and top 5 pricing recommendations.
3. **Product Management (`/products`):** Full CRUD modal for products (ID, name, category, current price, cost price, stock inventory, historical volume) with price history tracking.
4. **AI Dynamic Pricing (`/pricing` or `/ai-pricing`):** Interactive simulation form taking all 8 input features. Returns recommended price, expected demand, expected revenue, estimated profit, adjustment percentage, and human-readable explanation.
5. **Competitor Price Analysis (`/competitors`):** Benchmarks internal prices against competitor quotes, highlights price differentials, and indicates cheaper/expensive items.
6. **Sales Analytics (`/analytics`):** Daily, weekly, and monthly aggregation tabs with dual-axis line charts and volume bars.
7. **Revenue Optimization (`/revenue`):** Side-by-side strategy comparator showing baseline revenue vs AI-optimized revenue and profit gains.
8. **Reports & Audits (`/reports`):** Generate and download JSON/PDF-ready executive reports across Pricing, Sales, Revenue, and Competitors.
9. **Settings & Constraints (`/settings`):** Configures minimum margin boundaries, maximum adjustment bounds ($\pm 30\%$), and notification preferences.

---

## 5. Database Schema (`pricepulse.db`)

Stored in SQLite with 7 normalized tables:
- `users`: ID, username, email, password_hash, role, created_at.
- `products`: ID, name, category, cost_price, current_price, inventory, historical_demand, created_at, updated_at.
- `sales_records`: ID, product_id, quantity, unit_price, total_amount, sale_date, created_at.
- `competitor_prices`: ID, product_id, competitor_name, price, recorded_at.
- `pricing_predictions`: ID, product_id, recommended_price, expected_demand, expected_revenue, estimated_profit, price_adjustment_pct, explanation, created_at.
- `price_history`: ID, product_id, old_price, new_price, reason, changed_at.
- `reports`: ID, report_type, title, data (JSON), created_at.

---

## 6. Installation & Execution Guide

### Prerequisites
- **Python 3.10+** (with `scikit-learn`, `pandas`, `numpy`, `joblib`, `flask`, `flask-cors`, `PyJWT`, `werkzeug`)
- **Node.js 18+** & npm

### Step 1: Backend Setup & Model Training
Open a terminal in `PricePulse/`:

```bash
# 1. Train the ML model and generate artifacts
cd machine_learning
python train_model.py

# 2. Initialize and seed the SQLite database
cd ../backend
python seed_data.py

# 3. Run the automated integration test suite
python test_api.py

# 4. Start the Flask Backend Server (Port 5000)
python app.py
```
*Backend runs on `http://localhost:5000` with health check at `http://localhost:5000/api/health`.*

### Step 2: Frontend Setup
Open a second terminal in `PricePulse/frontend/`:

```bash
# 1. Install frontend dependencies
npm install

# 2. Start the Vite development server (Port 3000)
npm run dev
```
*Frontend runs on `http://localhost:3000` (or `http://localhost:5173`).*

---

## 7. Default Demo Credentials

| Role | Username | Password |
|---|---|---|
| **Administrator** | `admin` | `admin1234` |
| **Demo User** | `demo` | `demo1234` |

---

## 8. REST API Reference

| Endpoint | Method | Auth | Description |
|---|---|---|---|
| `/api/health` | `GET` | No | System health check |
| `/api/auth/login` | `POST` | No | Authenticate and obtain JWT token |
| `/api/auth/register` | `POST` | No | Register new user account |
| `/api/products` | `GET`, `POST` | Yes | List or create products |
| `/api/products/<id>` | `PUT`, `DELETE` | Yes | Update or delete product |
| `/api/pricing/predict` | `POST` | Optional | Run ML pricing optimization |
| `/api/pricing/history` | `GET` | Yes | Retrieve prediction audit history |
| `/api/analytics/dashboard-stats` | `GET` | Yes | Retrieve aggregate KPI metrics |
| `/api/analytics/revenue` | `GET` | Yes | Periodic revenue and profit trends |
| `/api/competitors/summary` | `GET` | Yes | Benchmark summary against competitors |
| `/api/reports/generate` | `POST` | Yes | Generate pricing or sales report |
| `/api/reports/list` | `GET` | Yes | Retrieve archive of generated reports |

---

*PricePulse Enterprise AI Dynamic Pricing Architecture.*
