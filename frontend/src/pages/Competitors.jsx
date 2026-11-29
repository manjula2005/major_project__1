import React, { useEffect, useState } from 'react';
import { Plus, Pencil, Trash2, X, AlertCircle, TrendingUp, TrendingDown } from 'lucide-react';
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  BarElement,
  Tooltip,
  Legend,
} from 'chart.js';
import { Bar } from 'react-chartjs-2';
import api from '../config/api';

ChartJS.register(CategoryScale, LinearScale, BarElement, Tooltip, Legend);

const emptyForm = { product_name: '', competitor_name: '', competitor_price: '', our_price: '', category: 'Electronics' };
const CATEGORIES = ['Electronics', 'Clothing', 'Home', 'Sports', 'Books', 'Toys', 'Food', 'Other'];

const Competitors = () => {
  const [competitors, setCompetitors] = useState([]);
  const [loading, setLoading] = useState(true);
  const [modal, setModal] = useState(null);
  const [selected, setSelected] = useState(null);
  const [form, setForm] = useState(emptyForm);
  const [saving, setSaving] = useState(false);
  const [formError, setFormError] = useState('');

  const fetchCompetitors = async () => {
    try {
      const { data } = await api.get('/competitors');
      setCompetitors(data.competitors || data || []);
    } catch {
      setCompetitors([
        { id: 1, product_name: 'Wireless Earbuds Pro', competitor_name: 'TechMart', competitor_price: 84.99, our_price: 79.99, category: 'Electronics' },
        { id: 2, product_name: 'Running Shoes X3', competitor_name: 'SportZone', competitor_price: 119.99, our_price: 129.99, category: 'Sports' },
        { id: 3, product_name: 'Smart Watch Series 5', competitor_name: 'GadgetHub', competitor_price: 259.99, our_price: 249.99, category: 'Electronics' },
        { id: 4, product_name: 'Yoga Mat Premium', competitor_name: 'FitWorld', competitor_price: 44.99, our_price: 49.99, category: 'Sports' },
        { id: 5, product_name: 'Coffee Maker Deluxe', competitor_name: 'HomeMart', competitor_price: 94.99, our_price: 89.99, category: 'Home' },
      ]);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => { fetchCompetitors(); }, []);

  const openAdd = () => { setForm(emptyForm); setFormError(''); setModal('add'); };
  const openEdit = (c) => { setSelected(c); setForm({ ...c }); setFormError(''); setModal('edit'); };
  const openDelete = (c) => { setSelected(c); setModal('delete'); };
  const closeModal = () => { setModal(null); setSelected(null); setFormError(''); };
  const handleChange = (e) => setForm((f) => ({ ...f, [e.target.name]: e.target.value }));

  const handleSave = async () => {
    if (!form.product_name || !form.competitor_price || !form.our_price) { setFormError('Fill all required fields.'); return; }
    setSaving(true);
    try {
      if (modal === 'add') {
        const { data } = await api.post('/competitors', form);
        setCompetitors((p) => [...p, data.competitor || data]);
      } else {
        const { data } = await api.put(`/competitors/${selected.id}`, form);
        setCompetitors((p) => p.map((x) => x.id === selected.id ? (data.competitor || data) : x));
      }
      closeModal();
    } catch (err) {
      setFormError(err.response?.data?.message || 'Failed to save.');
    } finally { setSaving(false); }
  };

  const handleDelete = async () => {
    setSaving(true);
    try {
      await api.delete(`/competitors/${selected.id}`);
      setCompetitors((p) => p.filter((x) => x.id !== selected.id));
      closeModal();
    } catch (err) {
      setFormError(err.response?.data?.message || 'Failed to delete.');
    } finally { setSaving(false); }
  };

  // Chart data
  const chartData = {
    labels: competitors.slice(0, 6).map((c) => c.product_name?.slice(0, 12) + '...'),
    datasets: [
      {
        label: 'Our Price',
        data: competitors.slice(0, 6).map((c) => c.our_price),
        backgroundColor: 'rgba(59,130,246,0.85)',
        borderRadius: 6,
      },
      {
        label: 'Competitor Price',
        data: competitors.slice(0, 6).map((c) => c.competitor_price),
        backgroundColor: 'rgba(124,58,237,0.75)',
        borderRadius: 6,
      },
    ],
  };

  const chartOptions = {
    responsive: true, maintainAspectRatio: false,
    plugins: {
      legend: { position: 'top', labels: { font: { size: 12 }, color: '#64748B', usePointStyle: true } },
      tooltip: { backgroundColor: '#0F172A', padding: 12, cornerRadius: 10 },
    },
    scales: {
      x: { grid: { display: false }, border: { display: false }, ticks: { color: '#94A3B8', font: { size: 10 } } },
      y: { grid: { color: '#F1F5F9' }, border: { display: false }, ticks: { color: '#94A3B8', callback: (v) => `$${v}` } },
    },
  };

  return (
    <div className="space-y-5">
      {/* Price comparison chart */}
      <div className="bg-white rounded-2xl border border-slate-200/80 p-5">
        <h3 className="text-base font-bold text-slate-800 mb-1">Price Comparison</h3>
        <p className="text-xs text-slate-400 mb-4">Our prices vs competitor prices</p>
        <div className="h-56">
          <Bar data={chartData} options={chartOptions} />
        </div>
      </div>

      {/* Table */}
      <div className="bg-white rounded-2xl border border-slate-200/80 overflow-hidden">
        <div className="flex items-center justify-between px-5 py-4 border-b border-slate-100">
          <h3 className="text-base font-bold text-slate-800">Competitor Data</h3>
          <button onClick={openAdd} className="flex items-center gap-2 px-4 py-2 bg-gradient-to-r from-blue-600 to-purple-600 text-white text-sm font-semibold rounded-xl hover:shadow-lg hover:shadow-blue-500/20 transition-all">
            <Plus className="w-4 h-4" /> Add Competitor
          </button>
        </div>
        <div className="overflow-x-auto">
          <table className="w-full text-sm">
            <thead className="border-b border-slate-100 bg-slate-50/60">
              <tr>
                {['Product', 'Category', 'Competitor', 'Their Price', 'Our Price', 'Diff', 'Actions'].map((h) => (
                  <th key={h} className="text-left px-5 py-3 text-xs font-semibold text-slate-400 uppercase tracking-wider">{h}</th>
                ))}
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-50">
              {loading ? (
                <tr><td colSpan={7} className="py-16 text-center text-slate-400">Loading...</td></tr>
              ) : competitors.map((c) => {
                const diff = ((c.our_price - c.competitor_price) / c.competitor_price * 100).toFixed(1);
                const cheaper = parseFloat(diff) < 0;
                return (
                  <tr key={c.id} className="hover:bg-slate-50/60 transition-colors">
                    <td className="px-5 py-3.5 font-medium text-slate-800">{c.product_name}</td>
                    <td className="px-5 py-3.5"><span className="px-2 py-0.5 bg-blue-50 text-blue-700 text-xs font-medium rounded-lg">{c.category}</span></td>
                    <td className="px-5 py-3.5 text-slate-600">{c.competitor_name}</td>
                    <td className="px-5 py-3.5 text-slate-600">${Number(c.competitor_price).toFixed(2)}</td>
                    <td className="px-5 py-3.5 font-semibold text-slate-800">${Number(c.our_price).toFixed(2)}</td>
                    <td className="px-5 py-3.5">
                      <div className={`inline-flex items-center gap-1 px-2 py-0.5 rounded-lg text-xs font-semibold ${cheaper ? 'bg-emerald-50 text-emerald-700' : 'bg-red-50 text-red-600'}`}>
                        {cheaper ? <TrendingDown className="w-3 h-3" /> : <TrendingUp className="w-3 h-3" />}
                        {cheaper ? '' : '+'}{diff}%
                      </div>
                    </td>
                    <td className="px-5 py-3.5">
                      <div className="flex gap-2">
                        <button onClick={() => openEdit(c)} className="p-1.5 text-slate-400 hover:text-blue-600 hover:bg-blue-50 rounded-lg transition-colors"><Pencil className="w-4 h-4" /></button>
                        <button onClick={() => openDelete(c)} className="p-1.5 text-slate-400 hover:text-red-600 hover:bg-red-50 rounded-lg transition-colors"><Trash2 className="w-4 h-4" /></button>
                      </div>
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      </div>

      {/* Add/Edit Modal */}
      {(modal === 'add' || modal === 'edit') && (
        <div className="fixed inset-0 bg-black/50 backdrop-blur-sm flex items-center justify-center z-50 p-4">
          <div className="bg-white rounded-2xl shadow-2xl w-full max-w-md p-6">
            <div className="flex items-center justify-between mb-5">
              <h2 className="text-lg font-bold text-slate-800">{modal === 'add' ? 'Add Competitor' : 'Edit Competitor'}</h2>
              <button onClick={closeModal} className="p-1.5 text-slate-400 hover:text-slate-600 hover:bg-slate-100 rounded-lg"><X className="w-5 h-5" /></button>
            </div>
            {formError && <div className="flex items-start gap-2 p-3 bg-red-50 border border-red-200 rounded-xl mb-4"><AlertCircle className="w-4 h-4 text-red-500 mt-0.5" /><p className="text-sm text-red-600">{formError}</p></div>}
            <div className="space-y-3">
              {[
                { name: 'product_name', label: 'Product Name *', type: 'text' },
                { name: 'competitor_name', label: 'Competitor Name', type: 'text' },
                { name: 'category', label: 'Category', type: 'select' },
                { name: 'their_price', label: 'Their Price ($) *', key: 'competitor_price', type: 'number' },
                { name: 'our_price', label: 'Our Price ($) *', type: 'number' },
              ].map(({ name, label, type, key }) => {
                const fieldName = key || name;
                return (
                  <div key={name}>
                    <label className="block text-xs font-semibold text-slate-500 uppercase tracking-wider mb-1.5">{label}</label>
                    {type === 'select' ? (
                      <select name={fieldName} value={form[fieldName]} onChange={handleChange} className="w-full px-3.5 py-2.5 border border-slate-200 rounded-xl text-sm focus:outline-none focus:ring-2 focus:ring-blue-500/30 bg-white">
                        {CATEGORIES.map((c) => <option key={c}>{c}</option>)}
                      </select>
                    ) : (
                      <input type={type} name={fieldName} value={form[fieldName]} onChange={handleChange} className="w-full px-3.5 py-2.5 border border-slate-200 rounded-xl text-sm focus:outline-none focus:ring-2 focus:ring-blue-500/30" />
                    )}
                  </div>
                );
              })}
            </div>
            <div className="flex gap-3 mt-5">
              <button onClick={closeModal} className="flex-1 py-2.5 border border-slate-200 text-slate-700 text-sm font-semibold rounded-xl hover:bg-slate-50 transition-colors">Cancel</button>
              <button onClick={handleSave} disabled={saving} className="flex-1 py-2.5 bg-gradient-to-r from-blue-600 to-purple-600 text-white text-sm font-semibold rounded-xl hover:shadow-lg transition-all disabled:opacity-50">{saving ? 'Saving...' : 'Save'}</button>
            </div>
          </div>
        </div>
      )}

      {modal === 'delete' && (
        <div className="fixed inset-0 bg-black/50 backdrop-blur-sm flex items-center justify-center z-50 p-4">
          <div className="bg-white rounded-2xl shadow-2xl w-full max-w-sm p-6 text-center">
            <div className="w-12 h-12 bg-red-100 rounded-full flex items-center justify-center mx-auto mb-4"><Trash2 className="w-6 h-6 text-red-600" /></div>
            <h2 className="text-lg font-bold text-slate-800 mb-2">Remove Competitor</h2>
            <p className="text-sm text-slate-500">Remove <strong>{selected?.product_name}</strong> competitor data?</p>
            <div className="flex gap-3 mt-6">
              <button onClick={closeModal} className="flex-1 py-2.5 border border-slate-200 text-slate-700 text-sm font-semibold rounded-xl hover:bg-slate-50">Cancel</button>
              <button onClick={handleDelete} disabled={saving} className="flex-1 py-2.5 bg-red-600 text-white text-sm font-semibold rounded-xl transition-colors disabled:opacity-50">{saving ? 'Removing...' : 'Remove'}</button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default Competitors;
