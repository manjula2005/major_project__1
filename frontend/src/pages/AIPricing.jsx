import React, { useState } from 'react';
import { Sparkles, TrendingUp, TrendingDown, DollarSign, ShoppingCart, AlertCircle, BarChart3 } from 'lucide-react';
import api from '../config/api';

const CATEGORIES = ['Electronics', 'Clothing', 'Home', 'Sports', 'Books', 'Toys', 'Food', 'Other'];

const initialForm = {
  category: 'Electronics',
  current_price: '',
  cost_price: '',
  competitor_price: '',
  demand: '',
  inventory: '',
  seasonal_index: '1.0',
  discount_pct: '0',
};

const InputField = ({ label, name, value, onChange, type = 'number', hint }) => (
  <div>
    <label className="block text-xs font-semibold text-slate-500 uppercase tracking-wider mb-1.5">{label}</label>
    <input
      type={type}
      name={name}
      value={value}
      onChange={onChange}
      step="any"
      min="0"
      className="w-full px-3.5 py-2.5 border border-slate-200 rounded-xl text-sm focus:outline-none focus:ring-2 focus:ring-blue-500/30 focus:border-blue-400 transition-all bg-white"
      placeholder={hint || '0'}
    />
  </div>
);

const AIPricing = () => {
  const [form, setForm] = useState(initialForm);
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const handleChange = (e) => {
    setForm((f) => ({ ...f, [e.target.name]: e.target.value }));
    setError('');
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!form.current_price || !form.cost_price) {
      setError('Current price and cost price are required.');
      return;
    }
    setLoading(true);
    setError('');
    setResult(null);
    try {
      const payload = {
        category: form.category,
        current_price: parseFloat(form.current_price),
        cost_price: parseFloat(form.cost_price),
        competitor_price: parseFloat(form.competitor_price) || parseFloat(form.current_price),
        demand: parseFloat(form.demand) || 100,
        inventory: parseFloat(form.inventory) || 100,
        seasonal_index: parseFloat(form.seasonal_index) || 1.0,
        discount_pct: parseFloat(form.discount_pct) || 0,
      };
      const { data } = await api.post('/pricing/predict', payload);
      setResult(data);
    } catch (err) {
      setError(err.response?.data?.message || 'Prediction failed. Please check your inputs.');
    } finally {
      setLoading(false);
    }
  };

  const adjustment = result ? ((result.recommended_price - parseFloat(form.current_price)) / parseFloat(form.current_price) * 100).toFixed(1) : null;
  const isIncrease = adjustment > 0;

  return (
    <div className="space-y-6">
      <div className="grid grid-cols-1 xl:grid-cols-2 gap-6">
        {/* Input Form */}
        <div className="bg-white rounded-2xl border border-slate-200/80 p-6">
          <div className="flex items-center gap-3 mb-6">
            <div className="w-10 h-10 bg-gradient-to-br from-blue-500 to-purple-600 rounded-xl flex items-center justify-center">
              <Sparkles className="w-5 h-5 text-white" />
            </div>
            <div>
              <h2 className="text-base font-bold text-slate-800">AI Price Predictor</h2>
              <p className="text-xs text-slate-400">Enter product features for optimal pricing</p>
            </div>
          </div>

          {error && (
            <div className="flex items-start gap-2 p-3.5 bg-red-50 border border-red-200 rounded-xl mb-5">
              <AlertCircle className="w-4 h-4 text-red-500 flex-shrink-0 mt-0.5" />
              <p className="text-sm text-red-600">{error}</p>
            </div>
          )}

          <form onSubmit={handleSubmit} className="space-y-4">
            <div>
              <label className="block text-xs font-semibold text-slate-500 uppercase tracking-wider mb-1.5">Category</label>
              <select name="category" value={form.category} onChange={handleChange}
                className="w-full px-3.5 py-2.5 border border-slate-200 rounded-xl text-sm focus:outline-none focus:ring-2 focus:ring-blue-500/30 focus:border-blue-400 bg-white">
                {CATEGORIES.map((c) => <option key={c}>{c}</option>)}
              </select>
            </div>

            <div className="grid grid-cols-2 gap-4">
              <InputField label="Current Price ($) *" name="current_price" value={form.current_price} onChange={handleChange} hint="79.99" />
              <InputField label="Cost Price ($) *" name="cost_price" value={form.cost_price} onChange={handleChange} hint="42.00" />
              <InputField label="Competitor Price ($)" name="competitor_price" value={form.competitor_price} onChange={handleChange} hint="84.99" />
              <InputField label="Historical Demand" name="demand" value={form.demand} onChange={handleChange} hint="250" />
              <InputField label="Available Inventory" name="inventory" value={form.inventory} onChange={handleChange} hint="150" />
              <InputField label="Seasonal Index" name="seasonal_index" value={form.seasonal_index} onChange={handleChange} hint="1.0" />
              <InputField label="Discount %" name="discount_pct" value={form.discount_pct} onChange={handleChange} hint="0" />
            </div>

            <button
              type="submit"
              disabled={loading}
              className="w-full py-3 bg-gradient-to-r from-blue-600 to-purple-600 text-white font-semibold rounded-xl hover:shadow-lg hover:shadow-blue-500/20 transition-all duration-200 disabled:opacity-60 mt-2 flex items-center justify-center gap-2"
            >
              {loading ? (
                <>
                  <svg className="animate-spin h-4 w-4" viewBox="0 0 24 24" fill="none">
                    <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" />
                    <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z" />
                  </svg>
                  Running AI Model...
                </>
              ) : (
                <><Sparkles className="w-4 h-4" /> Get AI Recommendation</>
              )}
            </button>
          </form>
        </div>

        {/* Result Panel */}
        <div className="bg-white rounded-2xl border border-slate-200/80 p-6">
          {!result ? (
            <div className="h-full flex flex-col items-center justify-center text-center py-16">
              <div className="w-16 h-16 bg-slate-100 rounded-2xl flex items-center justify-center mb-4">
                <BarChart3 className="w-8 h-8 text-slate-300" />
              </div>
              <h3 className="text-base font-semibold text-slate-700 mb-2">No Prediction Yet</h3>
              <p className="text-sm text-slate-400 max-w-xs">Fill in the product features and click "Get AI Recommendation" to see the optimal price.</p>
            </div>
          ) : (
            <div className="space-y-5">
              <div className="flex items-center gap-3 mb-2">
                <div className="w-10 h-10 bg-gradient-to-br from-emerald-400 to-blue-500 rounded-xl flex items-center justify-center">
                  <Sparkles className="w-5 h-5 text-white" />
                </div>
                <div>
                  <h2 className="text-base font-bold text-slate-800">AI Recommendation</h2>
                  <p className="text-xs text-slate-400">Confidence: {result.confidence || '—'}%</p>
                </div>
              </div>

              {/* Price comparison */}
              <div className="bg-gradient-to-br from-slate-50 to-blue-50/30 rounded-2xl p-5 border border-slate-200/80">
                <div className="flex items-center justify-between mb-4">
                  <div className="text-center flex-1">
                    <p className="text-xs text-slate-400 font-medium uppercase tracking-wider mb-1">Current Price</p>
                    <p className="text-2xl font-bold text-slate-600">${parseFloat(form.current_price).toFixed(2)}</p>
                  </div>
                  <div className="flex flex-col items-center px-4">
                    <div className={`flex items-center gap-1 px-3 py-1.5 rounded-xl text-sm font-bold ${
                      isIncrease ? 'bg-emerald-100 text-emerald-700' : 'bg-red-100 text-red-700'
                    }`}>
                      {isIncrease ? <TrendingUp className="w-4 h-4" /> : <TrendingDown className="w-4 h-4" />}
                      {isIncrease ? '+' : ''}{adjustment}%
                    </div>
                    <div className="text-xs text-slate-400 mt-1">adjustment</div>
                  </div>
                  <div className="text-center flex-1">
                    <p className="text-xs text-blue-600 font-semibold uppercase tracking-wider mb-1">Recommended</p>
                    <p className="text-2xl font-bold text-blue-600">${Number(result.recommended_price).toFixed(2)}</p>
                  </div>
                </div>

                {/* Visual bar */}
                <div className="relative h-3 bg-slate-200 rounded-full overflow-hidden">
                  <div className="absolute left-0 top-0 h-full bg-slate-400 rounded-full" style={{ width: '50%' }} />
                  <div className={`absolute top-0 h-full rounded-full ${isIncrease ? 'bg-gradient-to-r from-blue-500 to-emerald-500' : 'bg-gradient-to-r from-red-400 to-orange-400'}`}
                    style={{ left: isIncrease ? '50%' : `${50 - Math.abs(adjustment)}%`, width: `${Math.min(Math.abs(adjustment), 30)}%` }}
                  />
                </div>
              </div>

              {/* KPIs */}
              <div className="grid grid-cols-2 gap-3">
                {[
                  { label: 'Expected Demand', value: result.expected_demand?.toFixed(0), icon: ShoppingCart, suffix: ' units', color: 'text-blue-600 bg-blue-50' },
                  { label: 'Expected Revenue', value: `$${Number(result.expected_revenue).toFixed(2)}`, icon: DollarSign, color: 'text-emerald-600 bg-emerald-50' },
                  { label: 'Est. Profit', value: `$${Number(result.estimated_profit).toFixed(2)}`, icon: TrendingUp, color: 'text-purple-600 bg-purple-50' },
                  { label: 'Price Adjustment', value: `${result.price_adjustment_pct?.toFixed(1)}%`, icon: BarChart3, color: 'text-orange-600 bg-orange-50' },
                ].map(({ label, value, icon: Icon, suffix = '', color }) => (
                  <div key={label} className="bg-slate-50 rounded-xl p-3.5">
                    <div className={`w-8 h-8 rounded-lg flex items-center justify-center mb-2 ${color}`}>
                      <Icon className="w-4 h-4" />
                    </div>
                    <p className="text-sm font-bold text-slate-800">{value}{suffix}</p>
                    <p className="text-xs text-slate-400 mt-0.5">{label}</p>
                  </div>
                ))}
              </div>

              {/* Explanation */}
              {result.explanation && (
                <div className="bg-blue-50 border border-blue-200/60 rounded-xl p-4">
                  <p className="text-xs font-semibold text-blue-700 uppercase tracking-wider mb-1.5">AI Explanation</p>
                  <p className="text-sm text-blue-800 leading-relaxed">{result.explanation}</p>
                </div>
              )}
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

export default AIPricing;
