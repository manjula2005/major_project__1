import React, { useState, useEffect } from 'react';
import { FileText, Download, Plus, CheckCircle, AlertCircle, Clock, Trash2 } from 'lucide-react';
import api from '../config/api';

const Reports = () => {
  const [reports, setReports] = useState([]);
  const [reportType, setReportType] = useState('pricing');
  const [generating, setGenerating] = useState(false);
  const [loading, setLoading] = useState(true);
  const [message, setMessage] = useState(null);

  useEffect(() => {
    fetchReports();
  }, []);

  const fetchReports = async () => {
    setLoading(true);
    try {
      const res = await api.get('/reports/list');
      setReports(res.data.reports || []);
    } catch (err) {
      console.error('Failed to load reports:', err);
    } finally {
      setLoading(false);
    }
  };

  const handleGenerate = async () => {
    setGenerating(true);
    setMessage(null);
    try {
      const res = await api.post('/reports/generate', { type: reportType });
      setMessage({ type: 'success', text: `Report successfully generated: ${res.data.report?.title || reportType.toUpperCase()}` });
      fetchReports();
    } catch (err) {
      setMessage({ type: 'error', text: 'Failed to generate report. Please try again.' });
    } finally {
      setGenerating(false);
    }
  };

  const handleDelete = async (id) => {
    try {
      await api.delete(`/reports/${id}`);
      setReports(reports.filter(r => r.id !== id));
    } catch (err) {
      console.error('Failed to delete report:', err);
    }
  };

  const handleDownload = (rep) => {
    const jsonStr = JSON.stringify(rep, null, 2);
    const blob = new Blob([jsonStr], { type: 'application/json' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `PricePulse_Report_${rep.report_type}_${rep.id}.json`;
    a.click();
    URL.revokeObjectURL(url);
  };

  const reportTypes = [
    { id: 'pricing', label: 'Dynamic Pricing Audit', desc: 'Current vs. AI recommended prices with expected margins' },
    { id: 'sales', label: 'Sales & Volume Velocity', desc: 'Historical transactions, category volumes, order averages' },
    { id: 'revenue', label: 'Revenue Optimization Review', desc: 'Projected revenue lift and elasticity simulation results' },
    { id: 'competitor', label: 'Competitor Price Index', desc: 'Market benchmarking, lower/higher variance ratios' },
  ];

  return (
    <div className="space-y-6">
      {/* Title */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-slate-800 tracking-tight">Executive Reports & Audits</h1>
          <p className="text-slate-500 text-sm mt-1">
            Generate and export compliance audits, pricing recommendations, and revenue projections
          </p>
        </div>
      </div>

      {message && (
        <div className={`p-4 rounded-xl flex items-center gap-3 text-sm ${
          message.type === 'success' ? 'bg-emerald-50 text-emerald-800 border border-emerald-200' : 'bg-rose-50 text-rose-800 border border-rose-200'
        }`}>
          {message.type === 'success' ? <CheckCircle className="w-5 h-5 flex-shrink-0" /> : <AlertCircle className="w-5 h-5 flex-shrink-0" />}
          <span>{message.text}</span>
        </div>
      )}

      {/* Generator Card */}
      <div className="bg-white p-6 rounded-2xl border border-slate-200 shadow-sm">
        <h3 className="text-base font-bold text-slate-800 mb-4">Generate New Report</h3>
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4 mb-6">
          {reportTypes.map((t) => (
            <div
              key={t.id}
              onClick={() => setReportType(t.id)}
              className={`cursor-pointer p-4 rounded-xl border transition-all ${
                reportType === t.id
                  ? 'border-blue-600 bg-blue-50/50 shadow-sm ring-2 ring-blue-500/20'
                  : 'border-slate-200 hover:border-slate-300 bg-white'
              }`}
            >
              <div className="flex items-center gap-2 mb-1.5">
                <FileText className={`w-4 h-4 ${reportType === t.id ? 'text-blue-600' : 'text-slate-400'}`} />
                <h4 className="text-sm font-semibold text-slate-800">{t.label}</h4>
              </div>
              <p className="text-xs text-slate-500 leading-relaxed">{t.desc}</p>
            </div>
          ))}
        </div>

        <button
          onClick={handleGenerate}
          disabled={generating}
          className="px-6 py-2.5 bg-gradient-to-r from-blue-600 to-indigo-600 text-white font-semibold text-sm rounded-xl shadow hover:from-blue-700 hover:to-indigo-700 transition flex items-center gap-2 disabled:opacity-50"
        >
          <Plus className="w-4 h-4" />
          {generating ? 'Compiling Report...' : `Generate ${reportType.toUpperCase()} Report`}
        </button>
      </div>

      {/* Reports List */}
      <div className="bg-white rounded-2xl border border-slate-200 shadow-sm overflow-hidden">
        <div className="p-5 border-b border-slate-100 flex items-center justify-between">
          <div>
            <h3 className="text-base font-bold text-slate-800">Generated Reports Archive</h3>
            <p className="text-xs text-slate-400 mt-0.5">Historical logs and executive exports</p>
          </div>
          <span className="text-xs font-semibold text-slate-500 bg-slate-100 px-3 py-1 rounded-lg">
            {reports.length} reports
          </span>
        </div>

        <div className="overflow-x-auto">
          <table className="w-full text-left text-sm text-slate-600">
            <thead className="bg-slate-50 text-slate-400 text-xs uppercase font-semibold">
              <tr>
                <th className="px-6 py-3">Report ID</th>
                <th className="px-6 py-3">Type</th>
                <th className="px-6 py-3">Generated Date</th>
                <th className="px-6 py-3">Format</th>
                <th className="px-6 py-3 text-right">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {reports.length === 0 ? (
                <tr>
                  <td colSpan="5" className="px-6 py-8 text-center text-slate-400">
                    No reports generated yet. Click "Generate" above to create your first report.
                  </td>
                </tr>
              ) : (
                reports.map((rep) => (
                  <tr key={rep.id} className="hover:bg-slate-50/70 transition-colors">
                    <td className="px-6 py-3.5 font-mono text-xs font-semibold text-slate-700">REP-00{rep.id}</td>
                    <td className="px-6 py-3.5">
                      <span className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-blue-100 text-blue-800 capitalize">
                        {rep.report_type || 'General'}
                      </span>
                    </td>
                    <td className="px-6 py-3.5 text-xs text-slate-500">
                      <div className="flex items-center gap-1.5">
                        <Clock className="w-3.5 h-3.5 text-slate-400" />
                        <span>{rep.created_at || 'Just now'}</span>
                      </div>
                    </td>
                    <td className="px-6 py-3.5 text-xs font-mono text-slate-500">JSON / PDF Ready</td>
                    <td className="px-6 py-3.5 text-right space-x-2">
                      <button
                        onClick={() => handleDownload(rep)}
                        className="inline-flex items-center gap-1 text-xs font-semibold text-blue-600 hover:text-blue-800 px-2.5 py-1 rounded-lg hover:bg-blue-50 transition"
                      >
                        <Download className="w-3.5 h-3.5" /> Export
                      </button>
                      <button
                        onClick={() => handleDelete(rep.id)}
                        className="inline-flex items-center text-xs font-semibold text-rose-500 hover:text-rose-700 px-2 py-1 rounded-lg hover:bg-rose-50 transition"
                      >
                        <Trash2 className="w-3.5 h-3.5" />
                      </button>
                    </td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
};

export default Reports;
