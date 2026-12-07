import React, { useState, useEffect } from 'react';
import api from '../api';
import LoadingSpinner from '../components/LoadingSpinner';
import StatusBadge from '../components/StatusBadge';
import StatCard from '../components/StatCard';
import { Users, Briefcase, Shield, Search, Trash2, Database } from 'lucide-react';

const AdminDashboard: React.FC = () => {
  const [stats, setStats] = useState<any>(null);
  const [users, setUsers] = useState<any[]>([]);
  const [userTotal, setUserTotal] = useState(0);
  const [campaigns, setCampaigns] = useState<any[]>([]);
  const [sponsorships, setSponsorships] = useState<any[]>([]);
  const [mlInfo, setMlInfo] = useState<any>(null);
  const [loading, setLoading] = useState(true);
  const [userSearch, setUserSearch] = useState('');
  const [userPage, setUserPage] = useState(1);
  const [roleFilter, setRoleFilter] = useState('');
  const [tab, setTab] = useState<'users' | 'campaigns' | 'sponsorships' | 'ml'>('users');

  const fetchUsers = async (page = 1, search = '', role = '') => {
    try {
      const params: any = { page, limit: 15 };
      if (search) params.search = search;
      if (role) params.role = role;
      const res = await api.get('/api/admin/users', { params });
      setUsers(res.data.users || []);
      setUserTotal(res.data.total || 0);
    } catch (err) { console.error(err); }
  };

  useEffect(() => {
    const fetchData = async () => {
      try {
        const [statsRes, mlRes, campRes, sponsRes] = await Promise.all([
          api.get('/api/admin/stats'),
          api.get('/api/ml/model-info'),
          api.get('/api/admin/campaigns', { params: { limit: 10 } }),
          api.get('/api/admin/sponsorships', { params: { limit: 10 } }),
        ]);
        setStats(statsRes.data);
        setMlInfo(mlRes.data);
        setCampaigns(campRes.data.campaigns || []);
        setSponsorships(sponsRes.data.sponsorships || []);
        await fetchUsers();
      } catch (err) { console.error(err); }
      finally { setLoading(false); }
    };
    fetchData();
  }, []);

  useEffect(() => { fetchUsers(userPage, userSearch, roleFilter); }, [userPage, roleFilter]);

  const handleUserSearch = (e: React.FormEvent) => {
    e.preventDefault();
    setUserPage(1);
    fetchUsers(1, userSearch, roleFilter);
  };

  const handleDeleteUser = async (userId: number) => {
    if (!confirm('Are you sure you want to delete this user?')) return;
    try {
      await api.delete(`/api/admin/users/${userId}`);
      fetchUsers(userPage, userSearch, roleFilter);
    } catch (err: any) { alert(err.response?.data?.detail || 'Failed to delete'); }
  };

  const handleRoleChange = async (userId: number, newRole: string) => {
    try {
      await api.put(`/api/admin/users/${userId}`, { role: newRole });
      fetchUsers(userPage, userSearch, roleFilter);
    } catch (err: any) { alert(err.response?.data?.detail || 'Failed to update'); }
  };

  if (loading) return <LoadingSpinner />;

  return (
    <div className="max-w-7xl mx-auto px-4 py-8">
      <div className="flex items-center gap-3 mb-8">
        <div className="w-10 h-10 bg-gradient-to-br from-purple-600 to-purple-700 rounded-lg flex items-center justify-center">
          <Shield className="w-6 h-6 text-white" />
        </div>
        <div>
          <h1 className="text-2xl font-bold text-slate-900">Admin Dashboard</h1>
          <p className="text-slate-500 text-sm">Platform management and monitoring</p>
        </div>
      </div>

      {/* Stats */}
      <div className="grid grid-cols-2 md:grid-cols-5 gap-4 mb-8">
        <StatCard icon={Users} label="Total Users" value={stats?.total_users || 0} />
        <StatCard icon={Users} label="Influencers" value={stats?.total_influencers || 0} iconColor="text-pink-500" iconBgColor="bg-pink-100" />
        <StatCard icon={Users} label="Companies" value={stats?.total_companies || 0} iconColor="text-teal-500" iconBgColor="bg-teal-100" />
        <StatCard icon={Briefcase} label="Campaigns" value={stats?.total_campaigns || 0} iconColor="text-blue-500" iconBgColor="bg-blue-100" />
        <StatCard icon={Database} label="Dataset Records" value={(stats?.dataset_influencers || 0).toLocaleString()} iconColor="text-amber-500" iconBgColor="bg-amber-100" />
      </div>

      {/* Tabs */}
      <div className="flex bg-slate-100 rounded-lg p-1 mb-6 w-fit">
        {(['users', 'campaigns', 'sponsorships', 'ml'] as const).map(t => (
          <button key={t} onClick={() => setTab(t)}
            className={`px-5 py-2 text-sm font-medium rounded-md transition-all ${tab === t ? 'bg-white shadow text-slate-900' : 'text-slate-500 hover:text-slate-700'}`}>
            {t === 'ml' ? 'ML Models' : t.charAt(0).toUpperCase() + t.slice(1)}
          </button>
        ))}
      </div>

      {/* Users Tab */}
      {tab === 'users' && (
        <div className="bg-white rounded-xl border border-slate-200 p-6">
          <div className="flex flex-col md:flex-row gap-3 mb-4">
            <form onSubmit={handleUserSearch} className="flex-1 relative">
              <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-slate-400" />
              <input type="text" value={userSearch} onChange={e => setUserSearch(e.target.value)}
                className="w-full pl-10 pr-4 py-2 border border-slate-200 rounded-lg text-sm" placeholder="Search users..." />
            </form>
            <select value={roleFilter} onChange={e => { setRoleFilter(e.target.value); setUserPage(1); }}
              className="px-3 py-2 border border-slate-200 rounded-lg text-sm bg-white">
              <option value="">All Roles</option>
              <option value="influencer">Influencer</option>
              <option value="company">Company</option>
              <option value="admin">Admin</option>
            </select>
          </div>
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead>
                <tr className="border-b border-slate-100">
                  <th className="text-left py-3 px-3 font-medium text-slate-500">ID</th>
                  <th className="text-left py-3 px-3 font-medium text-slate-500">Name</th>
                  <th className="text-left py-3 px-3 font-medium text-slate-500">Email</th>
                  <th className="text-left py-3 px-3 font-medium text-slate-500">Role</th>
                  <th className="text-left py-3 px-3 font-medium text-slate-500">Joined</th>
                  <th className="text-left py-3 px-3 font-medium text-slate-500">Actions</th>
                </tr>
              </thead>
              <tbody>
                {users.map(u => (
                  <tr key={u.id} className="border-b border-slate-50 hover:bg-slate-50">
                    <td className="py-3 px-3 text-slate-400">{u.id}</td>
                    <td className="py-3 px-3 font-medium text-slate-900">{u.name}</td>
                    <td className="py-3 px-3 text-slate-600">{u.email}</td>
                    <td className="py-3 px-3">
                      <select value={u.role} onChange={e => handleRoleChange(u.id, e.target.value)}
                        className="text-xs px-2 py-1 border border-slate-200 rounded bg-white">
                        <option value="influencer">Influencer</option>
                        <option value="company">Company</option>
                        <option value="admin">Admin</option>
                      </select>
                    </td>
                    <td className="py-3 px-3 text-slate-400 text-xs">{u.created_at ? new Date(u.created_at).toLocaleDateString() : ''}</td>
                    <td className="py-3 px-3">
                      <button onClick={() => handleDeleteUser(u.id)} className="text-red-500 hover:text-red-700 p-1">
                        <Trash2 className="w-4 h-4" />
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          {userTotal > 15 && (
            <div className="flex justify-center gap-2 mt-4">
              <button onClick={() => setUserPage(p => Math.max(1, p - 1))} disabled={userPage === 1}
                className="px-3 py-1 border border-slate-200 rounded text-sm disabled:opacity-50">Prev</button>
              <span className="px-3 py-1 text-sm text-slate-500">Page {userPage} of {Math.ceil(userTotal / 15)}</span>
              <button onClick={() => setUserPage(p => p + 1)} disabled={userPage >= Math.ceil(userTotal / 15)}
                className="px-3 py-1 border border-slate-200 rounded text-sm disabled:opacity-50">Next</button>
            </div>
          )}
        </div>
      )}

      {/* Campaigns Tab */}
      {tab === 'campaigns' && (
        <div className="bg-white rounded-xl border border-slate-200 p-6">
          <h3 className="text-lg font-semibold text-slate-900 mb-4">All Campaigns ({stats?.total_campaigns || 0})</h3>
          {campaigns.length === 0 ? <p className="text-slate-400 py-8 text-center">No campaigns</p> : (
            <div className="space-y-3">
              {campaigns.map(c => (
                <div key={c.id} className="flex items-center justify-between p-4 rounded-lg border border-slate-100">
                  <div>
                    <p className="font-medium text-slate-900">{c.title}</p>
                    <p className="text-xs text-slate-400">{c.company_name} · {c.preferred_niche || 'Any'} · ${c.budget?.toLocaleString() || 'N/A'}</p>
                  </div>
                  <StatusBadge status={c.status} />
                </div>
              ))}
            </div>
          )}
        </div>
      )}

      {/* Sponsorships Tab */}
      {tab === 'sponsorships' && (
        <div className="bg-white rounded-xl border border-slate-200 p-6">
          <h3 className="text-lg font-semibold text-slate-900 mb-4">All Sponsorships ({stats?.total_sponsorships || 0})</h3>
          <div className="grid grid-cols-4 gap-3 mb-4">
            <div className="p-3 bg-amber-50 rounded-lg text-center">
              <p className="text-2xl font-bold text-amber-600">{stats?.pending_sponsorships || 0}</p><p className="text-xs text-amber-500">Pending</p>
            </div>
            <div className="p-3 bg-green-50 rounded-lg text-center">
              <p className="text-2xl font-bold text-green-600">{stats?.accepted_sponsorships || 0}</p><p className="text-xs text-green-500">Accepted</p>
            </div>
            <div className="p-3 bg-blue-50 rounded-lg text-center">
              <p className="text-2xl font-bold text-blue-600">{stats?.total_sponsorships ? stats.total_sponsorships - (stats.pending_sponsorships || 0) - (stats.accepted_sponsorships || 0) : 0}</p><p className="text-xs text-blue-500">Other</p>
            </div>
            <div className="p-3 bg-purple-50 rounded-lg text-center">
              <p className="text-2xl font-bold text-purple-600">{stats?.total_sponsorships || 0}</p><p className="text-xs text-purple-500">Total</p>
            </div>
          </div>
          {sponsorships.length === 0 ? <p className="text-slate-400 py-8 text-center">No sponsorships</p> : (
            <div className="space-y-3">
              {sponsorships.map(s => (
                <div key={s.id} className="flex items-center justify-between p-4 rounded-lg border border-slate-100">
                  <div>
                    <p className="font-medium text-slate-900">{s.campaign_title}</p>
                    <p className="text-xs text-slate-400">{s.company_name} → {s.influencer_name}</p>
                  </div>
                  <StatusBadge status={s.status} />
                </div>
              ))}
            </div>
          )}
        </div>
      )}

      {/* ML Tab */}
      {tab === 'ml' && (
        <div className="bg-white rounded-xl border border-slate-200 p-6">
          <h3 className="text-lg font-semibold text-slate-900 mb-4">ML Pipeline Status</h3>
          <div className="space-y-4">
            <div className="grid md:grid-cols-2 gap-4">
              {Object.entries(mlInfo?.models_available || {}).map(([name, available]) => (
                <div key={name} className="flex items-center gap-3 p-4 rounded-lg border border-slate-100">
                  <div className={`w-4 h-4 rounded-full ${available ? 'bg-green-500' : 'bg-red-400'}`}></div>
                  <div className="flex-1">
                    <p className="text-sm font-medium text-slate-900">{name.replace(/_/g, ' ').replace(/\b\w/g, l => l.toUpperCase())}</p>
                    <p className="text-xs text-slate-400">{available ? 'Loaded and ready' : 'Not available'}</p>
                  </div>
                </div>
              ))}
            </div>
            {mlInfo?.stage1 && (
              <div className="p-4 bg-slate-50 rounded-lg">
                <h4 className="font-medium text-slate-900 mb-2">Stage 1: Sentiment Classification</h4>
                <p className="text-xs text-slate-500">{mlInfo.stage1.stage}</p>
                {mlInfo.stage1.models?.text_model && (
                  <div className="mt-2 text-xs text-slate-600">
                    <p>Architecture: {mlInfo.stage1.models.text_model.architecture}</p>
                    <p>Accuracy: {mlInfo.stage1.models.text_model.accuracy ? (mlInfo.stage1.models.text_model.accuracy * 100).toFixed(1) + '%' : 'N/A'}</p>
                    <p>Macro F1: {mlInfo.stage1.models.text_model.macro_f1 ? (mlInfo.stage1.models.text_model.macro_f1 * 100).toFixed(1) + '%' : 'N/A'}</p>
                  </div>
                )}
              </div>
            )}
            {mlInfo?.stage2 && (
              <div className="p-4 bg-slate-50 rounded-lg">
                <h4 className="font-medium text-slate-900 mb-2">Stage 2: Engagement Prediction</h4>
                <p className="text-xs text-slate-500">{mlInfo.stage2.stage}</p>
                <p className="text-xs text-slate-500">Best model: {mlInfo.stage2.best_model}</p>
                {mlInfo.stage2.results?.full_model_mlp && (
                  <div className="mt-2 text-xs text-slate-600">
                    <p>Accuracy: {(mlInfo.stage2.results.full_model_mlp.accuracy * 100).toFixed(1)}%</p>
                    <p>Macro F1: {(mlInfo.stage2.results.full_model_mlp.macro_f1 * 100).toFixed(1)}%</p>
                    <p>Macro ROC-AUC: {mlInfo.stage2.results.full_model_mlp.macro_roc_auc ? (mlInfo.stage2.results.full_model_mlp.macro_roc_auc * 100).toFixed(1) + '%' : 'N/A'}</p>
                  </div>
                )}
                {mlInfo.stage2.ablation && (
                  <div className="mt-2 p-2 bg-white rounded border border-slate-200">
                    <p className="text-xs font-medium text-slate-700">Ablation: Sentiment Contribution</p>
                    <p className="text-xs text-slate-500">F1 gain from adding sentiment: {(mlInfo.stage2.ablation.sentiment_gain_f1 * 100).toFixed(2)}%</p>
                    <p className="text-xs text-slate-500">Sentiment contributes: {mlInfo.stage2.ablation.sentiment_contributes ? 'Yes ✅' : 'No ❌'}</p>
                  </div>
                )}
              </div>
            )}
            {mlInfo?.pipeline?.training_date && (
              <p className="text-xs text-slate-400">Pipeline trained: {new Date(mlInfo.pipeline.training_date).toLocaleString()}</p>
            )}
          </div>
        </div>
      )}
    </div>
  );
};

export default AdminDashboard;
