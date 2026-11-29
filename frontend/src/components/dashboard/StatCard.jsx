import React from 'react';
import { TrendingUp, TrendingDown, Minus } from 'lucide-react';

const StatCard = ({ label, value, icon: Icon, trend, trendValue, color = 'blue', prefix = '', suffix = '' }) => {
  const colorMap = {
    blue: {
      bg: 'from-blue-50 to-blue-100/50',
      icon: 'bg-blue-100 text-blue-600',
      trend: 'text-blue-600',
    },
    purple: {
      bg: 'from-purple-50 to-purple-100/50',
      icon: 'bg-purple-100 text-purple-600',
      trend: 'text-purple-600',
    },
    green: {
      bg: 'from-emerald-50 to-emerald-100/50',
      icon: 'bg-emerald-100 text-emerald-600',
      trend: 'text-emerald-600',
    },
    orange: {
      bg: 'from-orange-50 to-orange-100/50',
      icon: 'bg-orange-100 text-orange-600',
      trend: 'text-orange-600',
    },
    red: {
      bg: 'from-red-50 to-red-100/50',
      icon: 'bg-red-100 text-red-600',
      trend: 'text-red-600',
    },
    indigo: {
      bg: 'from-indigo-50 to-indigo-100/50',
      icon: 'bg-indigo-100 text-indigo-600',
      trend: 'text-indigo-600',
    },
  };

  const c = colorMap[color] || colorMap.blue;

  const TrendIcon = trend === 'up' ? TrendingUp : trend === 'down' ? TrendingDown : Minus;
  const trendColor = trend === 'up' ? 'text-emerald-600' : trend === 'down' ? 'text-red-500' : 'text-slate-400';
  const trendBg = trend === 'up' ? 'bg-emerald-50' : trend === 'down' ? 'bg-red-50' : 'bg-slate-100';

  return (
    <div className={`bg-white rounded-2xl border border-slate-200/80 p-5 hover:shadow-lg hover:shadow-slate-200/60 hover:-translate-y-0.5 transition-all duration-300 cursor-default`}>
      <div className="flex items-start justify-between">
        <div className={`w-11 h-11 rounded-xl ${c.icon} flex items-center justify-center flex-shrink-0`}>
          <Icon className="w-5 h-5" />
        </div>
        {trendValue !== undefined && (
          <div className={`flex items-center gap-1 px-2 py-1 rounded-lg ${trendBg}`}>
            <TrendIcon className={`w-3.5 h-3.5 ${trendColor}`} />
            <span className={`text-xs font-semibold ${trendColor}`}>{trendValue}%</span>
          </div>
        )}
      </div>
      <div className="mt-4">
        <p className="text-2xl font-bold text-slate-800 tracking-tight">
          {prefix}{typeof value === 'number' ? value.toLocaleString() : value}{suffix}
        </p>
        <p className="text-sm text-slate-500 font-medium mt-0.5">{label}</p>
      </div>
    </div>
  );
};

export default StatCard;
