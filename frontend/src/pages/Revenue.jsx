import React, { useState, useEffect } from 'react';
import { Sparkles, TrendingUp, DollarSign, ArrowUpRight, ArrowDownRight, CheckCircle2, AlertTriangle, ShieldCheck } from 'lucide-react';
import { Bar, Doughnut } from 'react-chartjs-2';
import api from '../config/api';

const Revenue = () => {
  const [products, setProducts] = useState([]);
  const [predictions, setPredictions] = useState([]);
  const [selectedProduct, setSelectedProduct] = useState(null);
  const [simulating, setSimulating] = useState(false);
  const [optimizationResult, setOptimizationResult] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadData();
  }, []);

  const loadData = async () => {
    setLoading(true);
    try {
      const [prodRes, predRes] = await Promise.all([
        api.get('/products'),
        api.get('/pricing/history?limit=10')
      ]);
      const prods = prodRes.data.products || [];
      setProducts(prods);
      setPredictions(predRes.data.predictions || []);

      if (prods.length > 0) {
        setSelectedProduct(prods[0]);
        runQuickOptimization(prods[0]);
      }
    } catch (err) {
      console.error('Failed to load revenue data:', err);
    } finally {
      setLoading(false);
    }
  };

  const runQuickOptimization = async (prod) => {
    if (!prod) return;
    setSimulating(true);
    try {
      const { data } = await api.post('/pricing/predict', {
        product_id: prod.id,
        historical_demand: 100,
        seasonal_index: 1.05,
        discount_pct: 0.0,
      });
      setOptimizationResult(data.prediction);
    } catch (err) {
      console.error('Simulation error:', err);
    } finally {
      setSimulating(false);
    }
  };

  const handleProductChange = (prodId) => {
    const prod = products.find(p => p.id === parseInt(prodId));
    setSelectedProduct(prod);
    if (prod) {
      runQuickOptimization(prod);
    }
  };

  // Compute revenue comparison chart
  const currentPrice = selectedProduct?.current_price || 50;
  const recommendedPrice = optimizationResult?.recommended_price || (currentPrice * 1.15);
  const expectedDemand = optimizationResult?.expected_demand || 85;
  const costPrice = selectedProduct?.cost_price || 20;

  const currentRevenue = currentPrice * expectedDemand;
  const optimizedRevenue = optimizationResult?.expected_revenue || (recommendedPrice * expectedDemand);
  const revenueLift = optimizedRevenue - currentRevenue;
  const liftPct = ((revenueLift / (currentRevenue || 1)) * 100).toFixed(1);

  const currentProfit = (currentPrice - costPrice) * expectedDemand;
  const optimizedProfit = optimizationResult?.estimated_profit || ((recommendedPrice - costPrice) * expectedDemand);

  const comparisonChartData = {
    labels: ['Current Strategy', 'AI Optimized Strategy'],
    datasets: [
      {
        label: 'Gross Revenue ($)',
        data: [currentRevenue, optimizedRevenue],
        backgroundColor: ['rgba(148, 163, 184, 0.7)', 'rgba(59, 130, 246, 0.85)'],
        borderRadius: 8,
      },
      {
        label: 'Net Profit ($)',
        data: [currentProfit, optimizedProfit],
        backgroundColor: ['rgba(203, 213, 225, 0.7)', 'rgba(139, 92, 246, 0.85)'],
        borderRadius: 8,
      }
    ],
  };

  return (
    <div className="space-y-6">
      {/* Title */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <div className="flex items-center gap-2">
            <h1 className="text-2xl font-bold text-slate-800 tracking-tight">Revenue Optimization Engine</h1>
            <span className="inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-xs font-semibold bg-purple-100 text-purple-700">
              <Sparkles className="w-3 h-3" /> AI Simulation
            </span>
          </div>
          <p className="text-slate-500 text-sm mt-1">
            Evaluate candidate price curves, simulate profit margins, and maximize revenue capture
          </p>
        </div>

        {/* Product selector */}
        <div className="flex items-center gap-2">
          <label className="text-xs font-semibold text-slate-500">Select Product:</label>
          <select
            value={selectedProduct?.id || ''}
            onChange={(e) => handleProductChange(e.target.value)}
            className="px-3 py-1.5 bg-white border border-slate-300 rounded-lg text-sm font-medium text-slate-700 shadow-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
          >
            {products.map((p) => (
              <option key={p.id} value={p.id}>
                {p.name} (${p.current_price})
              </option>
            ))}
          </select>
        </div>
      </div>

      {/* Distinction Banner: Predicted vs Actual */}
      <div className="bg-gradient-to-r from-blue-50 via-indigo-50 to-purple-50 p-4 rounded-xl border border-indigo-100 flex items-start gap-3">
        <ShieldCheck className="w-5 h-5 text-indigo-600 mt-0.5 flex-shrink-0" />
        <div className="text-xs text-indigo-900 leading-relaxed">
          <strong className="font-semibold">Model Transparency Note: </strong>
          Predicted outcomes are derived from price elasticity modeling and Random Forest demand curves subject to business margin boundaries (minimum 10% above cost price, maximum ±30% price change limit). Historical values reflect verified transactional ledger data.
        </div>
      </div>

      {/* Comparison Scorecards */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <div className="bg-white p-5 rounded-2xl border border-slate-200 shadow-sm">
          <p className="text-xs font-semibold text-slate-400 uppercase">Current Baseline Price</p>
          <p className="text-2xl font-bold text-slate-800 mt-1 font-mono">${currentPrice.toFixed(2)}</p>
          <p className="text-xs text-slate-500 mt-1">Cost Price: ${costPrice.toFixed(2)}</p>
        </div>

        <div className="bg-white p-5 rounded-2xl border border-blue-200 shadow-sm bg-gradient-to-b from-blue-50/40 to-white">
          <p className="text-xs font-semibold text-blue-600 uppercase">AI Recommended Price</p>
          <p className="text-2xl font-bold text-blue-700 mt-1 font-mono">${recommendedPrice.toFixed(2)}</p>
          <div className="flex items-center gap-1 mt-1 text-xs font-semibold text-emerald-600">
            {recommendedPrice >= currentPrice ? (
              <ArrowUpRight className="w-3.5 h-3.5" />
            ) : (
              <ArrowDownRight className="w-3.5 h-3.5" />
            )}
            <span>
              {(((recommendedPrice - currentPrice) / currentPrice) * 100).toFixed(1)}% adjustment
            </span>
          </div>
        </div>

        <div className="bg-white p-5 rounded-2xl border border-slate-200 shadow-sm">
          <p className="text-xs font-semibold text-slate-400 uppercase">Projected Revenue Lift</p>
          <p className="text-2xl font-bold text-emerald-600 mt-1 font-mono">
            +${Math.max(0, revenueLift).toFixed(2)}
          </p>
          <p className="text-xs text-emerald-700 font-semibold mt-1">
            +{Math.max(0, parseFloat(liftPct))}% uplift
          </p>
        </div>

        <div className="bg-white p-5 rounded-2xl border border-slate-200 shadow-sm">
          <p className="text-xs font-semibold text-slate-400 uppercase">Expected Profit Increase</p>
          <p className="text-2xl font-bold text-purple-700 mt-1 font-mono">
            +${Math.max(0, optimizedProfit - currentProfit).toFixed(2)}
          </p>
          <p className="text-xs text-purple-600 font-semibold mt-1">
            Enhanced unit contribution
          </p>
        </div>
      </div>

      {/* Main Comparison Chart & Explanation */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="lg:col-span-2 bg-white p-6 rounded-2xl border border-slate-200 shadow-sm">
          <div className="flex items-center justify-between mb-4">
            <div>
              <h3 className="text-base font-bold text-slate-800">Strategy Comparison</h3>
              <p className="text-xs text-slate-400 mt-0.5">Current price performance vs. AI-recommended price curve</p>
            </div>
            <div className="flex items-center gap-2">
              <span className="w-3 h-3 rounded-full bg-slate-400"></span>
              <span className="text-xs text-slate-500">Current</span>
              <span className="w-3 h-3 rounded-full bg-blue-600 ml-2"></span>
              <span className="text-xs text-slate-500">AI Optimized</span>
            </div>
          </div>
          <div className="h-72">
            <Bar
              data={comparisonChartData}
              options={{
                responsive: true,
                maintainAspectRatio: false,
                plugins: { legend: { position: 'top' } },
                scales: {
                  y: {
                    grid: { color: '#f1f5f9' },
                    ticks: { callback: (val) => `$${val}` }
                  },
                  x: { grid: { display: false } }
                }
              }}
            />
          </div>
        </div>

        <div className="bg-white p-6 rounded-2xl border border-slate-200 shadow-sm flex flex-col justify-between">
          <div>
            <h3 className="text-base font-bold text-slate-800">Optimization Rationale</h3>
            <p className="text-xs text-slate-400 mt-0.5">Machine learning pricing explanation</p>

            <div className="mt-4 p-4 rounded-xl bg-slate-50 border border-slate-200">
              <p className="text-xs text-slate-700 leading-relaxed font-medium">
                {optimizationResult?.explanation || 
                 `Algorithm recommends an optimized price point of $${recommendedPrice.toFixed(2)} to capture higher surplus while maintaining a solid demand response.`}
              </p>
            </div>

            <div className="mt-4 space-y-2.5">
              <div className="flex items-center justify-between text-xs py-1.5 border-b border-slate-100">
                <span className="text-slate-500">Expected Demand:</span>
                <span className="font-semibold text-slate-800">{expectedDemand} units</span>
              </div>
              <div className="flex items-center justify-between text-xs py-1.5 border-b border-slate-100">
                <span className="text-slate-500">Min. Margin Boundary:</span>
                <span className="font-semibold text-emerald-600">≥ ${(costPrice * 1.10).toFixed(2)} (10%)</span>
              </div>
              <div className="flex items-center justify-between text-xs py-1.5">
                <span className="text-slate-500">Max Adjustment Boundary:</span>
                <span className="font-semibold text-slate-800">±30%</span>
              </div>
            </div>
          </div>

          <button
            onClick={() => runQuickOptimization(selectedProduct)}
            disabled={simulating}
            className="w-full mt-6 py-2.5 bg-gradient-to-r from-blue-600 to-indigo-600 text-white font-semibold text-xs rounded-xl shadow hover:from-blue-700 hover:to-indigo-700 transition flex items-center justify-center gap-2"
          >
            <Sparkles className="w-4 h-4" />
            {simulating ? 'Simulating Elasticity...' : 'Re-Run Optimization Model'}
          </button>
        </div>
      </div>
    </div>
  );
};

export default Revenue;
