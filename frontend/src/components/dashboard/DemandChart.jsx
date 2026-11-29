import React from 'react';
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  BarElement,
  Title,
  Tooltip,
  Legend,
} from 'chart.js';
import { Bar } from 'react-chartjs-2';

ChartJS.register(CategoryScale, LinearScale, BarElement, Title, Tooltip, Legend);

const DemandChart = ({ data }) => {
  const labels = data?.labels || ['Electronics', 'Clothing', 'Home', 'Sports', 'Books', 'Toys'];
  const values = data?.values || [420, 310, 280, 390, 190, 240];

  const chartData = {
    labels,
    datasets: [
      {
        label: 'Units Demanded',
        data: values,
        backgroundColor: [
          'rgba(59,130,246,0.85)',
          'rgba(124,58,237,0.85)',
          'rgba(16,185,129,0.85)',
          'rgba(245,158,11,0.85)',
          'rgba(239,68,68,0.85)',
          'rgba(99,102,241,0.85)',
        ],
        borderRadius: 8,
        borderSkipped: false,
      },
    ],
  };

  const options = {
    responsive: true,
    maintainAspectRatio: false,
    plugins: {
      legend: { display: false },
      tooltip: {
        backgroundColor: '#0F172A',
        titleColor: '#94A3B8',
        bodyColor: '#fff',
        padding: 12,
        cornerRadius: 10,
        callbacks: {
          label: (ctx) => ` ${ctx.parsed.y.toLocaleString()} units`,
        },
      },
    },
    scales: {
      x: {
        grid: { display: false },
        border: { display: false },
        ticks: { color: '#94A3B8', font: { size: 11 } },
      },
      y: {
        grid: { color: '#F1F5F9' },
        border: { display: false },
        ticks: { color: '#94A3B8', font: { size: 12 } },
      },
    },
  };

  return (
    <div className="bg-white rounded-2xl border border-slate-200/80 p-5 hover:shadow-lg hover:shadow-slate-200/60 transition-all duration-300">
      <div className="flex items-center justify-between mb-4">
        <div>
          <h3 className="text-base font-bold text-slate-800">Product Demand</h3>
          <p className="text-xs text-slate-400 mt-0.5">Units demanded by category</p>
        </div>
        <div className="flex items-center gap-1.5 px-3 py-1.5 bg-purple-50 rounded-lg">
          <div className="w-2 h-2 rounded-full bg-purple-500" />
          <span className="text-xs font-medium text-purple-700">This week</span>
        </div>
      </div>
      <div className="h-56">
        <Bar data={chartData} options={options} />
      </div>
    </div>
  );
};

export default DemandChart;
