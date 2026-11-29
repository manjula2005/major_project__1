import React, { useState } from 'react';
import { Settings as SettingsIcon, User, Sliders, Bell, Shield, Save, CheckCircle } from 'lucide-react';
import { useAuth } from '../context/AuthContext';

const Settings = () => {
  const { user } = useAuth();
  const [activeTab, setActiveTab] = useState('profile');
  const [savedMessage, setSavedMessage] = useState(false);

  // Form states
  const [profile, setProfile] = useState({
    username: user?.username || 'admin',
    email: user?.email || 'admin@pricepulse.ai',
    role: user?.role || 'Administrator',
  });

  const [pricingConstraints, setPricingConstraints] = useState({
    minMargin: 10,
    maxAdjustment: 30,
    elasticityFactor: 0.8,
    currency: 'USD ($)',
    autoApplyThreshold: 5,
  });

  const [notifications, setNotifications] = useState({
    priceAlerts: true,
    competitorUnderCut: true,
    weeklyReport: false,
    inventoryLow: true,
  });

  const handleSave = (e) => {
    e.preventDefault();
    setSavedMessage(true);
    setTimeout(() => setSavedMessage(false), 3000);
  };

  return (
    <div className="space-y-6 max-w-5xl">
      {/* Title */}
      <div>
        <h1 className="text-2xl font-bold text-slate-800 tracking-tight">System & Account Settings</h1>
        <p className="text-slate-500 text-sm mt-1">
          Configure AI pricing boundaries, security thresholds, and account preferences
        </p>
      </div>

      {savedMessage && (
        <div className="p-4 rounded-xl bg-emerald-50 text-emerald-800 border border-emerald-200 flex items-center gap-3 text-sm">
          <CheckCircle className="w-5 h-5 flex-shrink-0" />
          <span>Configuration saved successfully. AI optimization engine updated.</span>
        </div>
      )}

      {/* Tabs */}
      <div className="flex items-center gap-2 border-b border-slate-200 pb-2">
        <button
          onClick={() => setActiveTab('profile')}
          className={`flex items-center gap-2 px-4 py-2 text-sm font-semibold rounded-lg transition-all ${
            activeTab === 'profile'
              ? 'bg-blue-50 text-blue-600'
              : 'text-slate-600 hover:text-slate-900'
          }`}
        >
          <User className="w-4 h-4" /> Profile & Security
        </button>
        <button
          onClick={() => setActiveTab('constraints')}
          className={`flex items-center gap-2 px-4 py-2 text-sm font-semibold rounded-lg transition-all ${
            activeTab === 'constraints'
              ? 'bg-blue-50 text-blue-600'
              : 'text-slate-600 hover:text-slate-900'
          }`}
        >
          <Sliders className="w-4 h-4" /> AI Pricing Constraints
        </button>
        <button
          onClick={() => setActiveTab('notifications')}
          className={`flex items-center gap-2 px-4 py-2 text-sm font-semibold rounded-lg transition-all ${
            activeTab === 'notifications'
              ? 'bg-blue-50 text-blue-600'
              : 'text-slate-600 hover:text-slate-900'
          }`}
        >
          <Bell className="w-4 h-4" /> Alerts & Notifications
        </button>
      </div>

      {/* Profile Form */}
      {activeTab === 'profile' && (
        <form onSubmit={handleSave} className="bg-white p-6 rounded-2xl border border-slate-200 shadow-sm space-y-4">
          <h3 className="text-base font-bold text-slate-800 border-b border-slate-100 pb-3">User Profile</h3>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div>
              <label className="block text-xs font-semibold text-slate-600 uppercase mb-1">Username</label>
              <input
                type="text"
                value={profile.username}
                onChange={(e) => setProfile({ ...profile, username: e.target.value })}
                className="w-full px-3.5 py-2 text-sm border border-slate-300 rounded-xl focus:ring-2 focus:ring-blue-500 focus:outline-none"
              />
            </div>
            <div>
              <label className="block text-xs font-semibold text-slate-600 uppercase mb-1">Email Address</label>
              <input
                type="email"
                value={profile.email}
                onChange={(e) => setProfile({ ...profile, email: e.target.value })}
                className="w-full px-3.5 py-2 text-sm border border-slate-300 rounded-xl focus:ring-2 focus:ring-blue-500 focus:outline-none"
              />
            </div>
            <div>
              <label className="block text-xs font-semibold text-slate-600 uppercase mb-1">Assigned Role</label>
              <input
                type="text"
                value={profile.role}
                disabled
                className="w-full px-3.5 py-2 text-sm border border-slate-200 bg-slate-50 text-slate-500 rounded-xl cursor-not-allowed"
              />
            </div>
            <div>
              <label className="block text-xs font-semibold text-slate-600 uppercase mb-1">New Password (optional)</label>
              <input
                type="password"
                placeholder="••••••••"
                className="w-full px-3.5 py-2 text-sm border border-slate-300 rounded-xl focus:ring-2 focus:ring-blue-500 focus:outline-none"
              />
            </div>
          </div>

          <div className="pt-4 flex justify-end">
            <button
              type="submit"
              className="px-6 py-2.5 bg-gradient-to-r from-blue-600 to-indigo-600 text-white font-semibold text-sm rounded-xl shadow hover:from-blue-700 hover:to-indigo-700 transition flex items-center gap-2"
            >
              <Save className="w-4 h-4" /> Save Profile
            </button>
          </div>
        </form>
      )}

      {/* Constraints Form */}
      {activeTab === 'constraints' && (
        <form onSubmit={handleSave} className="bg-white p-6 rounded-2xl border border-slate-200 shadow-sm space-y-4">
          <h3 className="text-base font-bold text-slate-800 border-b border-slate-100 pb-3">
            Machine Learning Business Constraints
          </h3>
          <p className="text-xs text-slate-500">
            These rules act as strict bounds on the Random Forest candidate price optimization layer.
          </p>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-6 pt-2">
            <div>
              <label className="block text-xs font-semibold text-slate-700 uppercase mb-1">
                Minimum Profit Margin (%)
              </label>
              <input
                type="number"
                min="0"
                max="100"
                value={pricingConstraints.minMargin}
                onChange={(e) => setPricingConstraints({ ...pricingConstraints, minMargin: parseFloat(e.target.value) })}
                className="w-full px-3.5 py-2 text-sm border border-slate-300 rounded-xl focus:ring-2 focus:ring-blue-500 focus:outline-none"
              />
              <span className="text-[11px] text-slate-400 mt-1 block">
                Recommended candidate price will never fall below cost × (1 + margin).
              </span>
            </div>

            <div>
              <label className="block text-xs font-semibold text-slate-700 uppercase mb-1">
                Maximum Price Adjustment Limit (±%)
              </label>
              <input
                type="number"
                min="5"
                max="100"
                value={pricingConstraints.maxAdjustment}
                onChange={(e) => setPricingConstraints({ ...pricingConstraints, maxAdjustment: parseFloat(e.target.value) })}
                className="w-full px-3.5 py-2 text-sm border border-slate-300 rounded-xl focus:ring-2 focus:ring-blue-500 focus:outline-none"
              />
              <span className="text-[11px] text-slate-400 mt-1 block">
                Prevents sudden volatile price changes beyond this boundary percentage.
              </span>
            </div>

            <div>
              <label className="block text-xs font-semibold text-slate-700 uppercase mb-1">
                Price Elasticity Coefficient
              </label>
              <input
                type="number"
                step="0.1"
                min="0.1"
                max="3.0"
                value={pricingConstraints.elasticityFactor}
                onChange={(e) => setPricingConstraints({ ...pricingConstraints, elasticityFactor: parseFloat(e.target.value) })}
                className="w-full px-3.5 py-2 text-sm border border-slate-300 rounded-xl focus:ring-2 focus:ring-blue-500 focus:outline-none"
              />
              <span className="text-[11px] text-slate-400 mt-1 block">
                Simulated market demand elasticity sensitivity (default: 0.8).
              </span>
            </div>

            <div>
              <label className="block text-xs font-semibold text-slate-700 uppercase mb-1">
                Base Currency Symbol
              </label>
              <input
                type="text"
                value={pricingConstraints.currency}
                onChange={(e) => setPricingConstraints({ ...pricingConstraints, currency: e.target.value })}
                className="w-full px-3.5 py-2 text-sm border border-slate-300 rounded-xl focus:ring-2 focus:ring-blue-500 focus:outline-none"
              />
            </div>
          </div>

          <div className="pt-4 flex justify-end">
            <button
              type="submit"
              className="px-6 py-2.5 bg-gradient-to-r from-blue-600 to-indigo-600 text-white font-semibold text-sm rounded-xl shadow hover:from-blue-700 hover:to-indigo-700 transition flex items-center gap-2"
            >
              <Save className="w-4 h-4" /> Update Business Constraints
            </button>
          </div>
        </form>
      )}

      {/* Notifications Form */}
      {activeTab === 'notifications' && (
        <form onSubmit={handleSave} className="bg-white p-6 rounded-2xl border border-slate-200 shadow-sm space-y-4">
          <h3 className="text-base font-bold text-slate-800 border-b border-slate-100 pb-3">Notification Triggers</h3>
          <div className="space-y-3">
            {[
              { key: 'priceAlerts', title: 'Price Adjustment Opportunity Alerts', desc: 'Notify when model detects > 15% revenue gain opportunity' },
              { key: 'competitorUnderCut', title: 'Competitor Undercut Notification', desc: 'Trigger alert when competitor price drops below our cost threshold' },
              { key: 'inventoryLow', title: 'Inventory Stock Depletion Warning', desc: 'Alert when available stock drops below historical 7-day demand run rate' },
              { key: 'weeklyReport', title: 'Automated Weekly Revenue Digest', desc: 'Send weekly PDF performance audit to administrator email' },
            ].map((n) => (
              <label key={n.key} className="flex items-start gap-3 p-3 rounded-xl hover:bg-slate-50 cursor-pointer">
                <input
                  type="checkbox"
                  checked={notifications[n.key]}
                  onChange={(e) => setNotifications({ ...notifications, [n.key]: e.target.checked })}
                  className="mt-1 h-4 w-4 rounded text-blue-600 focus:ring-blue-500"
                />
                <div>
                  <p className="text-sm font-semibold text-slate-800">{n.title}</p>
                  <p className="text-xs text-slate-500">{n.desc}</p>
                </div>
              </label>
            ))}
          </div>

          <div className="pt-4 flex justify-end">
            <button
              type="submit"
              className="px-6 py-2.5 bg-gradient-to-r from-blue-600 to-indigo-600 text-white font-semibold text-sm rounded-xl shadow hover:from-blue-700 hover:to-indigo-700 transition flex items-center gap-2"
            >
              <Save className="w-4 h-4" /> Save Preferences
            </button>
          </div>
        </form>
      )}
    </div>
  );
};

export default Settings;
