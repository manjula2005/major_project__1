import React from 'react';
import { TrendingUp, TrendingDown } from 'lucide-react';

const PricingRecommendationsTable = ({ recommendations }) => {
  const data = recommendations || [
    { product: 'Wireless Earbuds Pro', category: 'Electronics', current: 79.99, recommended: 89.99, adjustment: 12.5, confidence: 94 },
    { product: 'Running Shoes X3', category: 'Sports', current: 129.99, recommended: 119.99, adjustment: -7.7, confidence: 88 },
    { product: 'Smart Watch Series 5', category: 'Electronics', current: 249.99, recommended: 279.99, adjustment: 12.0, confidence: 91 },
    { product: 'Yoga Mat Premium', category: 'Sports', current: 49.99, recommended: 54.99, adjustment: 10.0, confidence: 86 },
    { product: 'Coffee Maker Deluxe', category: 'Home', current: 89.99, recommended: 94.99, adjustment: 5.6, confidence: 82 },
  ];

  return (
    <div className="bg-white rounded-2xl border border-slate-200/80 p-5 hover:shadow-lg hover:shadow-slate-200/60 transition-all duration-300">
      <div className="flex items-center justify-between mb-4">
        <div>
          <h3 className="text-base font-bold text-slate-800">AI Price Recommendations</h3>
          <p className="text-xs text-slate-400 mt-0.5">Top optimization opportunities</p>
        </div>
        <span className="px-2.5 py-1 bg-gradient-to-r from-blue-500 to-purple-600 text-white text-xs font-semibold rounded-lg">
          AI Powered
        </span>
      </div>
      <div className="overflow-x-auto">
        <table className="w-full text-sm">
          <thead>
            <tr className="border-b border-slate-100">
              <th className="text-left pb-3 text-xs font-semibold text-slate-400 uppercase tracking-wider">Product</th>
              <th className="text-left pb-3 text-xs font-semibold text-slate-400 uppercase tracking-wider">Category</th>
              <th className="text-right pb-3 text-xs font-semibold text-slate-400 uppercase tracking-wider">Current</th>
              <th className="text-right pb-3 text-xs font-semibold text-slate-400 uppercase tracking-wider">Recommended</th>
              <th className="text-right pb-3 text-xs font-semibold text-slate-400 uppercase tracking-wider">Change</th>
              <th className="text-right pb-3 text-xs font-semibold text-slate-400 uppercase tracking-wider">Confidence</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-50">
            {data.map((row, idx) => (
              <tr key={idx} className="hover:bg-slate-50/60 transition-colors">
                <td className="py-3 font-medium text-slate-800 max-w-[150px] truncate">{row.product}</td>
                <td className="py-3">
                  <span className="px-2 py-0.5 bg-slate-100 text-slate-600 rounded-md text-xs font-medium">
                    {row.category}
                  </span>
                </td>
                <td className="py-3 text-right text-slate-600">${row.current.toFixed(2)}</td>
                <td className="py-3 text-right font-semibold text-slate-800">${row.recommended.toFixed(2)}</td>
                <td className="py-3 text-right">
                  <div className={`inline-flex items-center gap-1 px-2 py-0.5 rounded-lg text-xs font-semibold ${
                    row.adjustment >= 0
                      ? 'bg-emerald-50 text-emerald-700'
                      : 'bg-red-50 text-red-600'
                  }`}>
                    {row.adjustment >= 0
                      ? <TrendingUp className="w-3 h-3" />
                      : <TrendingDown className="w-3 h-3" />}
                    {Math.abs(row.adjustment)}%
                  </div>
                </td>
                <td className="py-3 text-right">
                  <div className="flex items-center justify-end gap-2">
                    <div className="w-16 bg-slate-100 rounded-full h-1.5">
                      <div
                        className="bg-gradient-to-r from-blue-500 to-purple-500 h-1.5 rounded-full"
                        style={{ width: `${row.confidence}%` }}
                      />
                    </div>
                    <span className="text-xs font-semibold text-slate-700">{row.confidence}%</span>
                  </div>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
};

export default PricingRecommendationsTable;
