import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import api from '../api';
import { useAuth } from '../contexts/AuthContext';
import StatusBadge from '../components/StatusBadge';
import LoadingSpinner from '../components/LoadingSpinner';
import { Plus, Briefcase } from 'lucide-react';

const CampaignList: React.FC = () => {
  const { user } = useAuth();
  const [campaigns, setCampaigns] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [statusFilter, setStatusFilter] = useState('');

  useEffect(() => {
    const fetchCampaigns = async () => {
      try {
        const params: any = {};
        if (statusFilter) params.status = statusFilter;
        const res = await api.get('/api/campaigns', { params });
        setCampaigns(res.data.campaigns || []);
      } catch (err) { console.error(err); }
      finally { setLoading(false); }
    };
    fetchCampaigns();
  }, [statusFilter]);

  if (loading) return <LoadingSpinner />;

  return (
    <div className="max-w-6xl mx-auto px-4 py-8">
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 mb-6">
        <h1 className="text-2xl font-bold text-slate-900">
          {user?.role === 'company' ? 'My Campaigns' : 'Available Campaigns'}
        </h1>
        <div className="flex gap-3">
          <div className="flex bg-slate-100 rounded-lg p-1">
            {['', 'active', 'paused', 'completed'].map(s => (
              <button key={s} onClick={() => setStatusFilter(s)}
                className={`px-3 py-1.5 text-xs font-medium rounded-md transition-all ${statusFilter === s ? 'bg-white shadow text-slate-900' : 'text-slate-500 hover:text-slate-700'}`}>
                {s ? s.charAt(0).toUpperCase() + s.slice(1) : 'All'}
              </button>
            ))}
          </div>
          {user?.role === 'company' && (
            <Link to="/campaigns/create" className="flex items-center gap-2 px-4 py-2 bg-[#6C2BD9] text-white rounded-lg text-sm font-medium hover:bg-purple-700">
              <Plus className="w-4 h-4" /> New Campaign
            </Link>
          )}
        </div>
      </div>

      {campaigns.length === 0 ? (
        <div className="text-center py-20 bg-white rounded-xl border border-slate-200">
          <Briefcase className="w-12 h-12 mx-auto mb-3 text-slate-300" />
          <p className="text-slate-500 mb-2">No campaigns found</p>
          {user?.role === 'company' && (
            <Link to="/campaigns/create" className="text-[#6C2BD9] text-sm hover:underline">Create your first campaign</Link>
          )}
        </div>
      ) : (
        <div className="space-y-4">
          {campaigns.map(c => (
            <Link key={c.id} to={`/campaigns/${c.id}`}
              className="block bg-white rounded-xl border border-slate-200 p-6 hover:shadow-md transition-all hover:-translate-y-0.5">
              <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
                <div className="flex-1">
                  <div className="flex items-center gap-3 mb-2">
                    <h3 className="text-lg font-semibold text-slate-900">{c.title}</h3>
                    <StatusBadge status={c.status} />
                  </div>
                  <p className="text-sm text-slate-500 mb-3 line-clamp-2">{c.description || 'No description'}</p>
                  <div className="flex flex-wrap gap-4 text-xs text-slate-400">
                    {c.budget && <span>💰 ${c.budget.toLocaleString()}</span>}
                    {c.preferred_niche && <span>🎯 {c.preferred_niche}</span>}
                    {c.preferred_platform && <span>📱 {c.preferred_platform}</span>}
                    {c.min_followers > 0 && <span>👥 Min {c.min_followers.toLocaleString()} followers</span>}
                    {c.company_name && <span>🏢 {c.company_name}</span>}
                  </div>
                </div>
                {user?.role === 'company' && (
                  <Link to={`/campaigns/${c.id}/edit`} onClick={e => e.stopPropagation()}
                    className="px-4 py-2 border border-slate-200 rounded-lg text-sm text-slate-600 hover:bg-slate-50 shrink-0">Edit</Link>
                )}
              </div>
            </Link>
          ))}
        </div>
      )}
    </div>
  );
};

export default CampaignList;
